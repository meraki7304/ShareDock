"""ShareDock - 局域网文件共享服务器

启动后局域网内任何人用浏览器打开提示的地址即可上传/下载文件。
接收区（默认 ~/.sharedock/files，可在设置中更换）可读写；
主机可把本机任意文件夹或单个文件零拷贝挂载共享，访客只能浏览和下载。
"""

import argparse
import asyncio
from collections import OrderedDict, deque
from contextlib import asynccontextmanager
import hashlib
import hmac
import http.client
import json
import mimetypes
import os
from pathlib import Path
import queue
import re
import secrets
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
import time
import urllib.parse
import webbrowser
import zipfile

from fastapi import FastAPI, File, Form, HTTPException, Query, Request, UploadFile
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse, RedirectResponse, Response
from starlette.requests import ClientDisconnect
from starlette.responses import StreamingResponse
from zipstream import ZipStream

from ui import HTML_PAGE

# 数据放用户目录（支持通过 SHAREDOCK_DATA_DIR 环境变量隔离测试数据）
DATA_DIR = Path(os.environ.get("SHAREDOCK_DATA_DIR") or (Path.home() / ".sharedock")).expanduser().resolve()
DEFAULT_SHARE_DIR = (DATA_DIR / "files").resolve()
DATA_DIR.mkdir(parents=True, exist_ok=True)
DEFAULT_SHARE_DIR.mkdir(parents=True, exist_ok=True)

SHARES_KEY = "shares"  # 共享文件夹/文件的虚拟路径前缀（零拷贝挂载）
MOUNTS_PATH = DATA_DIR / "mounts.json"  # 共享名 → 本机绝对路径
CONFIG_PATH = DATA_DIR / "config.json"  # 主机配置
NOTES_PATH = DATA_DIR / "notes.json"  # 局域网文字便签
TRASH_DIR = DATA_DIR / ".trash"  # 兼容旧回收站
TRASH_ROOTS_PATH = DATA_DIR / "trash-roots.json"
THUMBS_DIR = DATA_DIR / ".thumbs"  # 图片缩略图缓存

_mounts_lock = threading.Lock()
_config_lock = threading.Lock()
_notes_lock = threading.Lock()
_trash_lock = threading.RLock()
_upload_move_lock = threading.Lock()
_share_links_lock = threading.Lock()
_zip_tickets_lock = threading.Lock()
_pin_fail_lock = threading.Lock()

try:
    PORT = int(os.environ.get("SHAREDOCK_PORT", "8080"))
except ValueError:
    PORT = 8080

# 进程级 CSRF 令牌（32 位十六进制随机串）与 Cookie 签名密钥
CSRF_TOKEN = secrets.token_hex(16)
_AUTH_HMAC_KEY = secrets.token_bytes(32)

# 补全 Windows 上 mimetypes 可能缺失的常见媒体类型
for _mime, _ext in (
    ("image/webp", ".webp"),
    ("image/avif", ".avif"),
    ("audio/flac", ".flac"),
    ("audio/mp4", ".m4a"),
    ("audio/aac", ".aac"),
    ("video/mp4", ".m4v"),
    ("video/webm", ".webm"),
    ("video/x-matroska", ".mkv"),
):
    mimetypes.add_type(_mime, _ext)

TEXT_EXTS = {
    ".txt", ".md", ".csv", ".log", ".json", ".xml", ".py", ".js", ".ts", ".jsx", ".tsx",
    ".css", ".scss", ".html", ".htm", ".ini", ".cfg", ".conf", ".toml", ".bat", ".cmd",
    ".ps1", ".sh", ".yaml", ".yml", ".c", ".h", ".cpp", ".hpp", ".java", ".go", ".rs",
    ".sql", ".vue", ".properties",
}
THUMB_EXTS = {".jpg", ".jpeg", ".png", ".gif", ".webp", ".bmp"}
TEXT_PREVIEW_LIMIT = 2 * 1024 * 1024
_INTERNAL_PREFIXES = (".sdpart_", ".sharedock_")
_INTERNAL_NAMES = {".sharedock_trash", ".trash", ".thumbs"}
_WIN_ILLEGAL_RE = re.compile(r'[<>:"/\\|?*\x00-\x1f]')
_WIN_RESERVED = {
    "CON", "PRN", "AUX", "NUL",
    *(f"COM{i}" for i in range(1, 10)),
    *(f"LPT{i}" for i in range(1, 10)),
}
_LOCAL_CLIENT_HOSTS = {"127.0.0.1", "::1", "::ffff:127.0.0.1"}
_LOCAL_HOSTNAMES = {"127.0.0.1", "localhost", "::1", "[::1]"}
_PIN_RE = re.compile(r"^[A-Za-z0-9]{4,8}$")
_TRASH_ID_RE = re.compile(r"^[A-Za-z0-9_-]{8,64}$")
_SHORT_CODE_ALPHABET = "23456789abcdefghjkmnpqrstuvwxyzABCDEFGHJKMNPQRSTUVWXYZ"
_GUEST_MODES = ("full", "upload_download", "readonly")
_TRASH_TTL_SEC = 24 * 3600
_SHARE_LINK_TTL_SEC = 86400.0
_ZIP_TICKET_TTL_SEC = 300.0
_ZIP_TICKET_MAX = 200
_ZIP_MAX_ENTRIES = 200000
_ZIP_READ_CHUNK = 512 * 1024
_UPLOAD_BUF_SIZE = 1024 * 1024
_UPLOAD_DISK_MARGIN = 32 * 1024 * 1024
_SHARE_LINKS_MAX = 500
_DIRS_MAX = 500
_NOTES_MAX = 50
_NOTES_MAX_LEN = 65536
_SEARCH_MAX_RESULTS = 200
_SEARCH_BUDGET_SEC = 1.5
_LIST_BUDGET_SEC = 0.10
_THUMBS_MAX_FILES = 1000
_STAT_CACHE_TTL = 1.0


def _is_internal_name(name: str) -> bool:
    """判断是否为程序内部保留临时/系统文件或目录名。"""
    if not name or name[0] != ".":
        return False
    low = name.lower()
    return low in _INTERNAL_NAMES or low.startswith(_INTERNAL_PREFIXES)


def _is_entry_link(e: os.DirEntry) -> bool:
    return e.is_symlink() or (hasattr(e, "is_junction") and e.is_junction())

_uvicorn_server = None  # 主进程持有的 uvicorn 实例，/api/shutdown 与 SSE 靠它优雅退出


# ---------- 原子文件写入与持久化配置 ----------

def _atomic_write_json(path: Path, data):
    """原子写入 JSON 文件，避免异常中断造成配置损坏。"""
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(prefix=f".{path.stem}_", suffix=".tmp", dir=str(path.parent))
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        os.replace(tmp_name, path)
    except Exception:
        try:
            os.unlink(tmp_name)
        except OSError:
            pass
        raise


_config_cache_lock = threading.Lock()
_config_cache_data: dict | None = None
_config_cache_mtime_ns: int | None = None
_config_cache_checked_at: float = 0.0

_mounts_cache_lock = threading.Lock()
_mounts_cache_data: dict[str, str] | None = None
_mounts_cache_mtime_ns: int | None = None
_mounts_cache_checked_at: float = 0.0


def _default_config() -> dict:
    return {
        "guest_mode": "full",
        "guest_readonly": False,
        "access_pin": "",
        "share_dir": "",
    }


def _parse_config_raw(raw) -> dict:
    cfg = _default_config()
    if isinstance(raw, dict):
        raw_mode = raw.get("guest_mode")
        if isinstance(raw_mode, str) and raw_mode in _GUEST_MODES:
            cfg["guest_mode"] = raw_mode
            cfg["guest_readonly"] = raw_mode == "readonly"
        elif isinstance(raw.get("guest_readonly"), bool):
            cfg["guest_readonly"] = raw["guest_readonly"]
            cfg["guest_mode"] = "readonly" if cfg["guest_readonly"] else "full"
        if isinstance(raw.get("access_pin"), str):
            pin = raw["access_pin"].strip()
            cfg["access_pin"] = pin if (pin == "" or _PIN_RE.match(pin)) else ""
        if isinstance(raw.get("share_dir"), str):
            cfg["share_dir"] = raw["share_dir"].strip()
    return cfg


def _get_config_cached(*, force_stat: bool = False) -> dict:
    """读取内存缓存配置（每秒最多 stat 一次，_save_config 时即时更新）。"""
    global _config_cache_data, _config_cache_mtime_ns, _config_cache_checked_at
    now = time.monotonic()
    cached = _config_cache_data
    if not force_stat and cached is not None and (now - _config_cache_checked_at) < _STAT_CACHE_TTL:
        return cached
    with _config_cache_lock:
        now = time.monotonic()
        if not force_stat and _config_cache_data is not None and (now - _config_cache_checked_at) < _STAT_CACHE_TTL:
            return _config_cache_data
        try:
            mtime_ns = CONFIG_PATH.stat().st_mtime_ns
        except OSError:
            mtime_ns = -1
        if _config_cache_data is not None and mtime_ns == _config_cache_mtime_ns:
            _config_cache_checked_at = now
            return _config_cache_data
        if mtime_ns == -1:
            cfg = _default_config()
        else:
            try:
                cfg = _parse_config_raw(json.loads(CONFIG_PATH.read_text("utf-8")))
            except Exception:
                cfg = _default_config()
        _config_cache_data = cfg
        _config_cache_mtime_ns = mtime_ns
        _config_cache_checked_at = now
        return cfg


def _load_config(*, force_stat: bool = False) -> dict:
    return dict(_get_config_cached(force_stat=force_stat))


def _save_config(cfg: dict):
    global _config_cache_data, _config_cache_mtime_ns, _config_cache_checked_at
    raw_mode = cfg.get("guest_mode")
    if isinstance(raw_mode, str) and raw_mode in _GUEST_MODES:
        mode = raw_mode
    else:
        mode = "readonly" if bool(cfg.get("guest_readonly", False)) else "full"
    data = {
        "guest_mode": mode,
        "guest_readonly": mode == "readonly",
        "access_pin": str(cfg.get("access_pin", "")).strip(),
        "share_dir": str(cfg.get("share_dir", "")).strip(),
    }
    _atomic_write_json(CONFIG_PATH, data)
    with _config_cache_lock:
        try:
            _config_cache_mtime_ns = CONFIG_PATH.stat().st_mtime_ns
        except OSError:
            _config_cache_mtime_ns = None
        _config_cache_data = dict(data)
        _config_cache_checked_at = time.monotonic()


def get_share_dir() -> Path:
    """获取当前生效的接收目录（支持在设置中动态更换）。"""
    cfg = _get_config_cached()
    custom = cfg.get("share_dir", "")
    if custom:
        try:
            p = Path(custom).expanduser().resolve()
            if p.is_dir():
                return p
        except OSError:
            pass
    if not DEFAULT_SHARE_DIR.is_dir():
        DEFAULT_SHARE_DIR.mkdir(parents=True, exist_ok=True)
    return DEFAULT_SHARE_DIR


def get_trash_dir() -> Path:
    """返回与当前接收目录同分区的回收站目录，避免跨盘移动拷贝。"""
    return get_share_dir() / ".sharedock_trash"


SHARE_DIR = get_share_dir()


def _load_mounts(*, force_stat: bool = False) -> dict[str, str]:
    """挂载表：共享名 → 本机绝对路径（带内存缓存与 1s stat 节流）。"""
    global _mounts_cache_data, _mounts_cache_mtime_ns, _mounts_cache_checked_at
    now = time.monotonic()
    cached = _mounts_cache_data
    if not force_stat and cached is not None and (now - _mounts_cache_checked_at) < _STAT_CACHE_TTL:
        return dict(cached)
    with _mounts_cache_lock:
        now = time.monotonic()
        if not force_stat and _mounts_cache_data is not None and (now - _mounts_cache_checked_at) < _STAT_CACHE_TTL:
            return dict(_mounts_cache_data)
        try:
            mtime_ns = MOUNTS_PATH.stat().st_mtime_ns
        except OSError:
            mtime_ns = -1
        if _mounts_cache_data is not None and mtime_ns == _mounts_cache_mtime_ns:
            _mounts_cache_checked_at = now
            return dict(_mounts_cache_data)
        parsed: dict[str, str] = {}
        if mtime_ns != -1:
            try:
                data = json.loads(MOUNTS_PATH.read_text("utf-8"))
                if isinstance(data, dict):
                    parsed = {str(k): str(v) for k, v in data.items() if isinstance(k, str) and isinstance(v, str)}
            except Exception:
                parsed = {}
        _mounts_cache_data = parsed
        _mounts_cache_mtime_ns = mtime_ns
        _mounts_cache_checked_at = now
        return dict(parsed)


def _save_mounts(m: dict[str, str]):
    global _mounts_cache_data, _mounts_cache_mtime_ns, _mounts_cache_checked_at
    clean = {str(k): str(v) for k, v in m.items() if isinstance(k, str) and isinstance(v, str)}
    _atomic_write_json(MOUNTS_PATH, clean)
    with _mounts_cache_lock:
        try:
            _mounts_cache_mtime_ns = MOUNTS_PATH.stat().st_mtime_ns
        except OSError:
            _mounts_cache_mtime_ns = None
        _mounts_cache_data = dict(clean)
        _mounts_cache_checked_at = time.monotonic()


def _load_notes() -> list[dict]:
    try:
        data = json.loads(NOTES_PATH.read_text("utf-8"))
        if isinstance(data, list):
            out = []
            for item in data:
                if isinstance(item, dict) and isinstance(item.get("id"), str) and isinstance(item.get("text"), str):
                    out.append({
                        "id": item["id"],
                        "text": item["text"],
                        "created_at": int(item.get("created_at", 0)),
                        "is_host": bool(item.get("is_host", False)),
                    })
            return out[:_NOTES_MAX]
    except Exception:
        pass
    return []


def _save_notes(notes: list[dict]):
    _atomic_write_json(NOTES_PATH, notes[:_NOTES_MAX])


# ---------- SSE 实时变更通知 ----------

_event_lock = threading.Lock()
_event_ver = 0
_sse_subscribers: set[tuple[asyncio.AbstractEventLoop, asyncio.Queue]] = set()
_SSE_MAX_SUBSCRIBERS = 128


def _notify_change(kind: str = "files"):
    """线程安全地推送变更事件到所有 SSE 订阅连接。"""
    global _event_ver
    with _event_lock:
        _event_ver += 1
        ver = _event_ver
        subs = list(_sse_subscribers)
    for loop, q in subs:
        if loop.is_closed():
            continue
        try:
            def _push(target_q=q, payload=(ver, kind)):
                if target_q.full():
                    try:
                        target_q.get_nowait()
                    except asyncio.QueueEmpty:
                        pass
                try:
                    target_q.put_nowait(payload)
                except asyncio.QueueFull:
                    pass
            loop.call_soon_threadsafe(_push)
        except RuntimeError:
            pass


def _close_all_sse():
    """服务关闭时立刻唤醒所有 SSE 订阅者退出，防止进程退出卡住。"""
    with _event_lock:
        subs = list(_sse_subscribers)
    for loop, q in subs:
        if loop.is_closed():
            continue
        try:
            def _wake(target_q=q):
                while target_q.full():
                    try:
                        target_q.get_nowait()
                    except asyncio.QueueEmpty:
                        break
                try:
                    target_q.put_nowait(None)
                except asyncio.QueueFull:
                    pass
            loop.call_soon_threadsafe(_wake)
        except RuntimeError:
            pass


# ---------- 回收站清理、残留临时文件清理与目录文件监听 ----------

def _read_trash_roots() -> list[Path]:
    try:
        values = json.loads(TRASH_ROOTS_PATH.read_text("utf-8"))
    except FileNotFoundError:
        return []
    if not isinstance(values, list):
        raise ValueError("回收站目录索引损坏")
    return [Path(value) for value in values if isinstance(value, str) and Path(value).is_absolute()]


def _remember_trash_root(root: Path):
    with _trash_lock:
        roots = _read_trash_roots()
        if root not in roots:
            _atomic_write_json(TRASH_ROOTS_PATH, [str(path) for path in [*roots, root]])


def _trash_locations() -> list[tuple[Path, Path | None]]:
    active = get_share_dir()
    try:
        roots = _read_trash_roots()
    except (OSError, ValueError):
        # Current and legacy trash still remain accessible when the index is unreadable.
        roots = []
    paths = {root / ".sharedock_trash": root for root in [active, *roots]}
    paths[TRASH_DIR] = None
    # Do not follow a replacement of a known trash directory with a link/junction.
    found = []
    for location, root in paths.items():
        try:
            if location.is_dir() and location.resolve() == location:
                found.append((location, root))
        except (OSError, RuntimeError):
            continue
    return found


def _trash_record(entry: Path, root: Path | None) -> dict | None:
    try:
        if (not _TRASH_ID_RE.fullmatch(entry.name) or not entry.is_dir()
                or entry.resolve() != entry or not (entry / "item").exists()):
            return None
        meta = json.loads((entry / "meta.json").read_text("utf-8"))
        orig_rel = meta["orig_rel"]
        deleted_at = int(meta["deleted_at"])
        recorded_root = meta.get("share_dir")
        if root is None:
            # Old records without the field belong to the original default receiving directory.
            root = Path(recorded_root) if recorded_root else DEFAULT_SHARE_DIR
        elif recorded_root and Path(recorded_root) != root:
            return None
        if not root.is_absolute() or not isinstance(orig_rel, str) or not orig_rel:
            return None
        return {"trash_id": entry.name, "orig_rel": orig_rel,
                "name": str(meta.get("name", Path(orig_rel).name)),
                "deleted_at": deleted_at, "root": root, "entry": entry}
    except (OSError, ValueError, TypeError, AttributeError, KeyError, OverflowError, RuntimeError):
        # Unknown payloads are never eligible for automatic cleanup.
        return None


def _cleanup_old_trash(max_age_sec: int = _TRASH_TTL_SEC):
    now = time.time()
    with _trash_lock:
        for tdir, root in _trash_locations():
            try:
                entries = list(tdir.iterdir())
            except OSError:
                continue
            for entry in entries:
                record = _trash_record(entry, root)
                if record and now - record["deleted_at"] > max_age_sec:
                    shutil.rmtree(entry, ignore_errors=True)


def _cleanup_stale_sdparts(max_age_sec: int = _TRASH_TTL_SEC, budget_sec: float = 2.0):
    """启动时快速清理接收目录内超过 24 小时的中断上传临时文件 .sdpart_*。"""
    share_dir = get_share_dir()
    if not share_dir.is_dir():
        return
    now = time.time()
    deadline = time.monotonic() + budget_sec
    stack = [str(share_dir)]
    while stack and time.monotonic() < deadline:
        cur = stack.pop()
        try:
            with os.scandir(cur) as it:
                for e in it:
                    if time.monotonic() > deadline:
                        break
                    try:
                        if _is_entry_link(e):
                            continue
                        low = e.name.lower()
                        if low in _INTERNAL_NAMES or low.startswith(".sharedock_"):
                            continue
                        if low.startswith(".sdpart_"):
                            if e.is_file(follow_symlinks=False):
                                if now - e.stat(follow_symlinks=False).st_mtime > max_age_sec:
                                    os.unlink(e.path)
                            continue
                        if e.is_dir(follow_symlinks=False):
                            stack.append(e.path)
                    except OSError:
                        continue
        except OSError:
            continue


_watch_stop_hooks: list[tuple[asyncio.AbstractEventLoop, asyncio.Event]] = []
_watch_hooks_lock = threading.Lock()


def _trigger_watch_reload():
    with _watch_hooks_lock:
        hooks = list(_watch_stop_hooks)
    for loop, ev in hooks:
        if not loop.is_closed():
            try:
                loop.call_soon_threadsafe(ev.set)
            except RuntimeError:
                pass


async def _watch_share_dir_loop(shutdown_ev: asyncio.Event):
    """监听接收目录本机外部文件变更，自动失效大小缓存并推送 SSE 刷新。"""
    try:
        from watchfiles import awatch
    except Exception:
        return

    def _wf(_change, raw_path: str) -> bool:
        norm = raw_path.replace("\\", "/")
        for seg in norm.split("/"):
            if seg and _is_internal_name(seg):
                return False
        return True

    loop = asyncio.get_running_loop()
    while not shutdown_ev.is_set():
        watched_dir = get_share_dir()
        if not watched_dir.is_dir():
            try:
                await asyncio.wait_for(shutdown_ev.wait(), timeout=2.0)
                break
            except asyncio.TimeoutError:
                continue

        iter_stop = asyncio.Event()
        hook = (loop, iter_stop)
        with _watch_hooks_lock:
            _watch_stop_hooks.append(hook)
        try:
            async for changes in awatch(
                watched_dir,
                watch_filter=_wf,
                debounce=400,
                step=100,
                stop_event=iter_stop,
                rust_timeout=1000,
                yield_on_timeout=True,
                ignore_permission_denied=True,
            ):
                if shutdown_ev.is_set() or get_share_dir() != watched_dir:
                    break
                if not changes:
                    continue
                for _chg, changed_path in changes:
                    try:
                        _invalidate_size_cache(Path(changed_path).parent)
                    except Exception:
                        _clear_size_cache()
                        break
                _notify_change("files")
        except asyncio.CancelledError:
            iter_stop.set()
            break
        except Exception:
            try:
                await asyncio.wait_for(shutdown_ev.wait(), timeout=2.0)
                break
            except asyncio.TimeoutError:
                pass
        finally:
            iter_stop.set()
            with _watch_hooks_lock:
                try:
                    _watch_stop_hooks.remove(hook)
                except ValueError:
                    pass


@asynccontextmanager
async def _lifespan(_app: FastAPI):
    def _startup_gc():
        _cleanup_old_trash()
        _cleanup_stale_sdparts()

    threading.Thread(target=_startup_gc, daemon=True, name="trash-gc").start()
    shutdown_ev = asyncio.Event()
    watch_task = asyncio.create_task(_watch_share_dir_loop(shutdown_ev))
    try:
        yield
    finally:
        shutdown_ev.set()
        _trigger_watch_reload()
        _close_all_sse()
        watch_task.cancel()
        try:
            await asyncio.wait_for(watch_task, timeout=2.0)
        except BaseException:
            pass


app = FastAPI(title="ShareDock", docs_url=None, redoc_url=None, lifespan=_lifespan)


# ---------- 安全校验：Host、Origin、CSRF、访问码与权限模式 ----------

def _parse_host_port(host_header: str, scheme: str = "http") -> tuple[str | None, int | None]:
    if not host_header:
        return None, None
    raw = host_header.strip()
    if any(ch in raw for ch in ("/", "\\", "@", " ", "\t", "\r", "\n")):
        return None, None
    try:
        u = urllib.parse.urlsplit(f"{scheme}://{raw}")
        if not u.hostname:
            return None, None
        port = u.port or (443 if scheme == "https" else 80)
        return u.hostname.lower(), port
    except ValueError:
        return None, None


def _parse_url_host_port(url: str) -> tuple[str | None, int | None, str | None]:
    try:
        u = urllib.parse.urlsplit(url.strip())
        if u.scheme not in ("http", "https") or not u.hostname:
            return None, None, None
        port = u.port or (443 if u.scheme == "https" else 80)
        return u.hostname.lower(), port, u.scheme
    except ValueError:
        return None, None, None


def _is_local(request: Request) -> bool:
    """同时要求来源 IP 为回环地址且 Host 头为本机地址，防止 DNS Rebinding。"""
    client_host = request.client.host if request.client else ""
    if client_host not in _LOCAL_CLIENT_HOSTS:
        return False
    host_hdr = request.headers.get("host", "")
    hn, _ = _parse_host_port(host_hdr)
    if not hn:
        return False
    return hn in _LOCAL_HOSTNAMES


def _make_auth_cookie(pin: str) -> str:
    return hmac.new(_AUTH_HMAC_KEY, pin.encode("utf-8"), hashlib.sha256).hexdigest()


def _check_auth_cookie(request: Request, pin: str) -> bool:
    if not pin:
        return True
    cookie = request.cookies.get("sd_auth", "")
    if not cookie:
        return False
    expected = _make_auth_cookie(pin)
    return secrets.compare_digest(cookie, expected)


# 非本机开启访问码时的免鉴权接口
_AUTH_EXEMPT_API_PATHS = {
    "/api/health",
    "/api/lan",
    "/api/auth-status",
    "/api/auth",
}

# 防误删模式（upload_download）对访客禁止的删改/移动操作
_GUEST_NO_DELETE_BLOCKED = {
    ("POST", "/api/rename"),
    ("POST", "/api/delete"),
    ("POST", "/api/trash/restore"),
    ("POST", "/api/move"),
    ("POST", "/api/notes/delete"),
}

# 仅下载模式（readonly）对访客禁止的全部写操作
_GUEST_READONLY_BLOCKED = _GUEST_NO_DELETE_BLOCKED | {
    ("POST", "/api/upload"),
    ("POST", "/api/upload-raw"),
    ("PUT", "/api/upload-raw"),
    ("POST", "/api/mkdir"),
    ("POST", "/api/notes"),
}

# 防止访问码暴力尝试（每 IP 60 秒内超过 20 次失败后短暂限流）
_pin_fails: dict[str, list[float]] = {}


def _check_pin_rate_limit(client_ip: str) -> bool:
    now = time.monotonic()
    with _pin_fail_lock:
        hist = [t for t in _pin_fails.get(client_ip, []) if now - t < 60.0]
        _pin_fails[client_ip] = hist
        return len(hist) < 20


def _record_pin_failure(client_ip: str):
    now = time.monotonic()
    with _pin_fail_lock:
        hist = [t for t in _pin_fails.get(client_ip, []) if now - t < 60.0]
        hist.append(now)
        _pin_fails[client_ip] = hist


def _clear_pin_failure(client_ip: str):
    with _pin_fail_lock:
        _pin_fails.pop(client_ip, None)


async def _early_json_error(request: Request, detail: str, status_code: int, extra: dict | None = None) -> JSONResponse:
    """返回中间件拦截响应前排空小体积请求体，避免 Windows TCP 栈因未读缓冲触发 RST 断连。"""
    cl = request.headers.get("content-length")
    if cl:
        try:
            n = int(cl)
            if 0 < n <= 65536:
                await request.body()
        except Exception:
            pass
    body = {"detail": detail}
    if extra:
        body.update(extra)
    return JSONResponse(body, status_code=status_code)


class _SecurityMiddleware:
    """纯 ASGI 安全中间件：零流式包装开销地完成 CSRF/Origin、访问码与三级访客权限校验。"""

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        path: str = scope.get("path", "")
        if path.startswith("/api/"):
            request = Request(scope, receive)
            method = request.method.upper()
            host_hdr = request.headers.get("host", "")
            host_hn, _ = _parse_host_port(host_hdr)

            # 1. CSRF & Origin 校验
            if method in ("POST", "PUT", "DELETE"):
                origin = request.headers.get("origin")
                token = request.headers.get("x-sharedock-token", "")
                token_ok = bool(token) and secrets.compare_digest(token, CSRF_TOKEN)

                if path == "/api/zip" and method == "POST":
                    if token_ok:
                        if origin:
                            o_hn, _, _ = _parse_url_host_port(origin)
                            if not o_hn or not host_hn or o_hn != host_hn:
                                resp = await _early_json_error(request, "禁止跨站请求", 403)
                                await resp(scope, receive, send)
                                return
                    else:
                        src = origin or request.headers.get("referer")
                        if not src:
                            resp = await _early_json_error(request, "缺少同源校验头", 403)
                            await resp(scope, receive, send)
                            return
                        s_hn, s_port, s_scheme = _parse_url_host_port(src)
                        h_hn, h_port = _parse_host_port(host_hdr, scheme=s_scheme or "http")
                        if not s_hn or not h_hn or s_hn != h_hn or s_port != h_port:
                            resp = await _early_json_error(request, "禁止跨站请求", 403)
                            await resp(scope, receive, send)
                            return
                else:
                    if origin is not None and origin != "":
                        o_hn, _, _ = _parse_url_host_port(origin)
                        if not o_hn or not host_hn or o_hn != host_hn:
                            resp = await _early_json_error(request, "禁止跨站请求", 403)
                            await resp(scope, receive, send)
                            return
                    if not token_ok:
                        resp = await _early_json_error(request, "无效的请求令牌，请刷新页面重试", 403)
                        await resp(scope, receive, send)
                        return

            # 2. 访客访问码（PIN）鉴权与三级权限拦截（直接读取内存配置缓存）
            if not _is_local(request):
                cfg = _get_config_cached()
                pin = cfg["access_pin"]
                if pin and path not in _AUTH_EXEMPT_API_PATHS:
                    if not _check_auth_cookie(request, pin):
                        resp = await _early_json_error(
                            request, "请输入访问码", 401, {"auth_required": True}
                        )
                        await resp(scope, receive, send)
                        return
                guest_mode = cfg.get("guest_mode", "readonly" if cfg.get("guest_readonly") else "full")
                if guest_mode == "readonly" and (method, path) in _GUEST_READONLY_BLOCKED:
                    resp = await _early_json_error(request, "主机已开启仅下载模式", 403)
                    await resp(scope, receive, send)
                    return
                if guest_mode == "upload_download" and (method, path) in _GUEST_NO_DELETE_BLOCKED:
                    resp = await _early_json_error(
                        request, "主机已开启防误删模式，禁止访客删除、移动或重命名", 403
                    )
                    await resp(scope, receive, send)
                    return

        await self.app(scope, receive, send)


app.add_middleware(_SecurityMiddleware)


async def _read_body_dict(request: Request) -> dict:
    """同时兼容 JSON 与 Form 请求体，简化接口调用。"""
    ctype = (request.headers.get("content-type") or "").split(";", 1)[0].strip().lower()
    if ctype == "application/json":
        try:
            data = await request.json()
            return data if isinstance(data, dict) else {}
        except Exception:
            raise HTTPException(400, "无效的 JSON 请求体")
    if ctype in ("application/x-www-form-urlencoded", "multipart/form-data"):
        form = await request.form()
        return {k: v for k, v in form.items()}
    raw = await request.body()
    if not raw or not raw.strip():
        return {}
    try:
        data = json.loads(raw)
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


async def _read_paths_list(request: Request) -> list[str]:
    """从 JSON {"paths": [...]} 或 Form paths=... 解析路径列表。"""
    ctype = (request.headers.get("content-type") or "").split(";", 1)[0].strip().lower()
    if ctype == "application/json":
        try:
            data = await request.json()
        except Exception:
            raise HTTPException(400, "无效的 JSON 请求体")
        if isinstance(data, dict) and isinstance(data.get("paths"), list):
            return [str(x) for x in data["paths"] if isinstance(x, str)]
        raise HTTPException(400, "缺少有效的 paths 参数")
    if ctype in ("application/x-www-form-urlencoded", "multipart/form-data"):
        form = await request.form()
        return [str(x) for x in form.getlist("paths") if isinstance(x, str)]
    raw = await request.body()
    if raw and raw.strip():
        try:
            data = json.loads(raw)
            if isinstance(data, dict) and isinstance(data.get("paths"), list):
                return [str(x) for x in data["paths"] if isinstance(x, str)]
        except Exception:
            pass
    raise HTTPException(400, "缺少有效的 paths 参数")


# ---------- 目录统计、遍历与符号链接越界防护 ----------

# 目录大小缓存：(目录真实路径, 根目录约束) -> (统计时刻, 字节数, 是否截断)
_size_cache: dict[tuple[str, str], tuple[float, int, bool]] = {}
_size_cache_lock = threading.Lock()
_SIZE_CACHE_TTL = 60.0
_SIZE_CACHE_PARTIAL_TTL = 15.0
_SIZE_CACHE_MAX = 2048


def _is_within_root(target: str | Path, root: Path) -> bool:
    """校验目标的真实路径是否位于允许的根目录内，防符号链接/Junction 越界。"""
    try:
        return Path(os.path.realpath(target)).is_relative_to(root)
    except (OSError, ValueError):
        return False


def _invalidate_size_cache(p: Path):
    """写操作后失效目标及其祖先目录的大小缓存，保证列表大小即时准确。"""
    share_dir = get_share_dir()
    resolved = Path(os.path.realpath(p))
    keys = set()
    cur = resolved
    while True:
        keys.add(str(cur))
        if cur == share_dir or cur.parent == cur:
            break
        cur = cur.parent
    prefix = str(resolved) + os.sep
    with _size_cache_lock:
        for k in [k for k in _size_cache if k[0] in keys or k[0].startswith(prefix)]:
            _size_cache.pop(k, None)


def _clear_size_cache():
    with _size_cache_lock:
        _size_cache.clear()


def _get_cached_dir_size(p: Path, root: Path) -> tuple[int, bool] | None:
    p_real = os.path.realpath(p)
    r_real = os.path.realpath(root)
    key = (p_real, r_real)
    now = time.time()
    with _size_cache_lock:
        hit = _size_cache.get(key)
        if hit:
            ttl = _SIZE_CACHE_PARTIAL_TTL if hit[2] else _SIZE_CACHE_TTL
            if now - hit[0] < ttl:
                return hit[1], hit[2]
    return None


def dir_size(
    p: Path,
    root: Path | None = None,
    budget_sec: float = 0.08,
    max_files: int = 100000,
    deadline: float | None = None,
) -> tuple[int, bool]:
    """用 os.scandir 递归统计目录大小（带时间预算、缓存与越界防护）。

    返回 (bytes, partial)，partial=True 表示达到文件数或时间上限提前结束。
    """
    p_real = Path(os.path.realpath(p))
    root_real = Path(os.path.realpath(root)) if root is not None else p_real
    if not p_real.is_relative_to(root_real):
        return 0, False

    key = (str(p_real), str(root_real))
    now = time.time()
    with _size_cache_lock:
        hit = _size_cache.get(key)
        if hit:
            ttl = _SIZE_CACHE_PARTIAL_TTL if hit[2] else _SIZE_CACHE_TTL
            if now - hit[0] < ttl:
                return hit[1], hit[2]

    if deadline is None:
        deadline = time.monotonic() + budget_sec
    total = 0
    count = 0
    partial = False
    seen = {os.path.normcase(str(p_real))}
    stack: list[tuple[str, str]] = [(str(p), str(p_real))]

    while stack:
        cur_dir, cur_real = stack.pop()
        if time.monotonic() > deadline:
            partial = True
            break
        try:
            with os.scandir(cur_dir) as it:
                for e in it:
                    if _is_internal_name(e.name):
                        continue
                    if (count & 63) == 63 and time.monotonic() > deadline:
                        partial = True
                        break
                    try:
                        if _is_entry_link(e):
                            rp = os.path.realpath(e.path)
                            if not Path(rp).is_relative_to(root_real):
                                continue
                        else:
                            rp = os.path.join(cur_real, e.name)
                        if e.is_dir(follow_symlinks=True):
                            rp_key = os.path.normcase(rp)
                            if rp_key not in seen:
                                seen.add(rp_key)
                                stack.append((e.path, rp))
                        else:
                            count += 1
                            total += e.stat(follow_symlinks=True).st_size
                            if count >= max_files:
                                partial = True
                                break
                    except OSError:
                        continue
        except OSError:
            continue
        if partial:
            break

    with _size_cache_lock:
        if len(_size_cache) >= _SIZE_CACHE_MAX:
            oldest = sorted(_size_cache.items(), key=lambda kv: kv[1][0])[: _SIZE_CACHE_MAX // 4]
            for old_k, _ in oldest:
                _size_cache.pop(old_k, None)
        _size_cache[key] = (time.time(), total, partial)
    return total, partial


def _count_direct_items(
    p: Path,
    root: Path,
    cap: int = 50000,
    deadline: float | None = None,
) -> int | None:
    """快速 1 级 os.scandir 统计子目录直接子项数（跳过内部项与越界符号链接，受时间预算保护）。"""
    cnt = 0
    try:
        with os.scandir(p) as it:
            for e in it:
                if _is_internal_name(e.name):
                    continue
                if deadline is not None and (cnt & 127) == 127 and time.monotonic() > deadline:
                    return None
                try:
                    if _is_entry_link(e) and not _is_within_root(e.path, root):
                        continue
                except OSError:
                    continue
                cnt += 1
                if cnt >= cap:
                    break
        return cnt
    except OSError:
        return None


def walk_entries(p: Path, root: Path | None = None):
    """遍历目录下的可见文件与空子目录，直接复用 os.scandir 的 stat 缓存。

    产出 (entry_path: Path, is_dir: bool, size: int, mtime: float)。
    仅当子目录无任何可见子文件/子目录时产出 (subdir_path, True, 0, mtime)。
    """
    p_real = Path(os.path.realpath(p))
    root_real = Path(os.path.realpath(root)) if root is not None else p_real
    if not p_real.is_relative_to(root_real):
        return
    try:
        root_mtime = p.stat().st_mtime
    except OSError:
        root_mtime = 0.0
    seen = {os.path.normcase(str(p_real))}
    stack: list[tuple[Path, str, bool, float]] = [(p, str(p_real), True, root_mtime)]

    while stack:
        cur_dir, cur_real, is_top, cur_mtime = stack.pop()
        try:
            with os.scandir(cur_dir) as it:
                raw_entries = list(it)
        except OSError:
            if not is_top:
                yield (cur_dir, True, 0, cur_mtime)
            continue

        files_to_yield: list[tuple[Path, int, float]] = []
        subdirs_to_push: list[tuple[Path, str, float]] = []

        for e in raw_entries:
            if _is_internal_name(e.name):
                continue
            try:
                if _is_entry_link(e):
                    rp = os.path.realpath(e.path)
                    if not Path(rp).is_relative_to(root_real):
                        continue
                else:
                    rp = os.path.join(cur_real, e.name)
                st = e.stat(follow_symlinks=True)
                if e.is_dir(follow_symlinks=True):
                    rp_key = os.path.normcase(rp)
                    if rp_key not in seen:
                        seen.add(rp_key)
                        subdirs_to_push.append((Path(e.path), rp, st.st_mtime))
                elif e.is_file(follow_symlinks=True):
                    files_to_yield.append((Path(e.path), st.st_size, st.st_mtime))
            except OSError:
                continue

        if not files_to_yield and not subdirs_to_push:
            if not is_top:
                yield (cur_dir, True, 0, cur_mtime)
            continue

        files_to_yield.sort(key=lambda item: item[0].name.lower())
        for fp, fsz, fmtime in files_to_yield:
            yield (fp, False, fsz, fmtime)

        subdirs_to_push.sort(key=lambda item: item[0].name.lower(), reverse=True)
        for sdp, srp, smtime in subdirs_to_push:
            stack.append((sdp, srp, False, smtime))


def walk_files(p: Path, root: Path | None = None):
    """遍历目录下的所有文件（跳过内部项、不可读条目，防循环且严禁越出 root）。"""
    for ep, is_dir, _sz, _mtime in walk_entries(p, root=root):
        if not is_dir:
            yield ep


# ---------- 虚拟路径解析与文件名校验 ----------

def _normalize_rel(rel: str) -> str:
    return (rel or "").strip().replace("\\", "/").strip("/")


def validate_name(name: str, *, allow_shares_keyword: bool = True) -> str:
    """校验单个文件或文件夹名（支持常规点文件如 .gitignore/.vscode，拦截内部保留名与 Windows 非法字符）。"""
    cleaned = (name or "").strip()
    if not cleaned or cleaned in (".", ".."):
        raise HTTPException(400, "名称不能为空或为 . / ..")
    if _is_internal_name(cleaned):
        raise HTTPException(400, "该名称为系统内部保留名称")
    if cleaned.endswith(".") or _WIN_ILLEGAL_RE.search(cleaned):
        raise HTTPException(400, "名称包含不支持的字符或以点结尾")
    stem = cleaned.split(".", 1)[0].upper()
    if stem in _WIN_RESERVED:
        raise HTTPException(400, f"名称 {cleaned} 为系统保留字，请更换")
    if not allow_shares_keyword and cleaned.lower() == SHARES_KEY:
        raise HTTPException(400, f"根目录下不能使用保留名称 {SHARES_KEY}")
    return cleaned


def resolve_virtual_path_with_root(
    rel: str, mounts: dict[str, str] | None = None
) -> tuple[Path, str, bool, Path]:
    """把虚拟路径解析为 (真实 Path, 规范虚拟路径, 是否位于只读挂载, 允许的根目录 Path)。"""
    share_dir = get_share_dir()
    norm = _normalize_rel(rel)
    if norm in ("", "."):
        return share_dir, "", False, share_dir

    parts = [seg for seg in norm.split("/") if seg]
    if any(seg in (".", "..") or _is_internal_name(seg) for seg in parts):
        raise HTTPException(400, "非法路径")

    if parts[0] == SHARES_KEY:
        if len(parts) < 2:
            raise HTTPException(400, "非法路径")
        first = parts[1]
        rest = "/".join(parts[2:])
        if mounts is None:
            mounts = _load_mounts()
        if first not in mounts:
            raise HTTPException(404, "共享不存在或已移除")
        root = Path(mounts[first]).resolve()
        if rest:
            if not root.is_dir():
                raise HTTPException(404, "路径不存在")
            p = (root / rest).resolve()
        else:
            p = root
        if not p.is_relative_to(root):
            raise HTTPException(400, "非法路径")
        canonical = f"{SHARES_KEY}/{first}/{rest}" if rest else f"{SHARES_KEY}/{first}"
        return p, canonical, True, root

    p = (share_dir / "/".join(parts)).resolve()
    if not p.is_relative_to(share_dir):
        raise HTTPException(400, "非法路径")
    return p, "/".join(parts), False, share_dir


def resolve_virtual_path(rel: str, mounts: dict[str, str] | None = None) -> tuple[Path, str, bool]:
    """把虚拟路径解析为 (真实 Path, 规范虚拟路径, 是否位于只读挂载)。"""
    p, canonical, is_share, _ = resolve_virtual_path_with_root(rel, mounts=mounts)
    return p, canonical, is_share


def safe_path(rel: str) -> Path:
    """兼容辅助函数：返回虚拟路径对应的安全真实路径。"""
    p, _, _ = resolve_virtual_path(rel)
    return p


def check_readonly(path: str):
    """共享挂载对普通写接口只读，按虚拟路径前缀判断。"""
    norm = _normalize_rel(path)
    if norm == SHARES_KEY or norm.startswith(SHARES_KEY + "/"):
        raise HTTPException(400, "共享内容是只读的")


def _open_unique_binary(dest: Path, share_dir: Path):
    """原子创建新文件；若同名已存在，自动追加 (1)、(2)... 后缀避免覆盖。"""
    stem, suf = dest.stem, dest.suffix
    candidates = [dest] + [dest.with_name(f"{stem} ({i}){suf}") for i in range(1, 1000)]
    for cand in candidates:
        if not cand.resolve().is_relative_to(share_dir):
            raise HTTPException(400, "非法文件名")
        try:
            return open(cand, "xb"), cand
        except FileExistsError:
            continue
    raise HTTPException(400, "同名文件过多，请重命名后再上传")


def _move_unique(tmp_path: Path, dest_hint: Path, share_dir: Path) -> Path:
    """将临时文件原子移动到唯一目标名（同名自动追加 (1)/(2)... 避免覆盖）。"""
    stem, suf = dest_hint.stem, dest_hint.suffix
    candidates = [dest_hint] + [dest_hint.with_name(f"{stem} ({i}){suf}") for i in range(1, 1000)]
    with _upload_move_lock:
        for cand in candidates:
            if not cand.resolve().is_relative_to(share_dir):
                raise HTTPException(400, "非法文件名")
            if sys.platform == "win32":
                try:
                    os.rename(tmp_path, cand)
                    return cand
                except FileExistsError:
                    continue
            else:
                try:
                    os.link(tmp_path, cand)
                except FileExistsError:
                    continue
                except OSError:
                    if cand.exists():
                        continue
                    os.replace(tmp_path, cand)
                    return cand
                else:
                    tmp_path.unlink(missing_ok=True)
                    return cand
    raise HTTPException(400, "同名文件过多，请重命名后再上传")


def _content_disposition(disposition: str, filename: str) -> str:
    quoted = urllib.parse.quote(filename)
    ascii_fallback = re.sub(r'[^\x20-\x7e]', "_", filename).replace('"', "_").replace("\\", "_") or "file"
    return f'{disposition}; filename="{ascii_fallback}"; filename*=UTF-8\'\'{quoted}'


# ---------- 基础页面、健康检查、认证与主机设置 ----------

@app.get("/")
def index():
    html = HTML_PAGE.replace("__SHAREDOCK_CSRF__", CSRF_TOKEN)
    return HTMLResponse(html, headers={"Cache-Control": "no-store"})


@app.get("/favicon.ico")
def favicon():
    icon_path = Path(__file__).resolve().parent / "icon.ico"
    if icon_path.is_file():
        return FileResponse(icon_path, media_type="image/x-icon")
    return Response(status_code=204)


@app.get("/api/health")
def health():
    return {"app": "ShareDock", "port": PORT}


@app.get("/api/auth-status")
def auth_status(request: Request):
    local = _is_local(request)
    cfg = _load_config()
    pin = cfg["access_pin"]
    auth_required = bool(pin) and not local
    authenticated = True if (local or not pin) else _check_auth_cookie(request, pin)
    return {
        "authenticated": authenticated,
        "auth_required": auth_required,
        "is_local": local,
    }


@app.post("/api/auth")
async def auth_login(request: Request):
    client_ip = request.client.host if request.client else "unknown"
    if not _check_pin_rate_limit(client_ip):
        raise HTTPException(429, "尝试次数过多，请 1 分钟后再试")

    body = await _read_body_dict(request)
    submitted = str(body.get("pin", "")).strip()
    cfg = _load_config()
    expected = cfg["access_pin"]

    if not expected:
        return {"ok": True}
    if not submitted or not secrets.compare_digest(submitted, expected):
        _record_pin_failure(client_ip)
        raise HTTPException(403, "访问码错误")

    _clear_pin_failure(client_ip)
    resp = JSONResponse({"ok": True})
    resp.set_cookie(
        key="sd_auth",
        value=_make_auth_cookie(expected),
        httponly=True,
        samesite="lax",
        path="/",
        max_age=7 * 86400,
    )
    return resp


@app.get("/api/lan")
def lan(request: Request):
    local = _is_local(request)
    cfg = _load_config()
    pin = cfg["access_pin"]
    guest_mode = cfg.get("guest_mode", "readonly" if cfg.get("guest_readonly") else "full")
    auth_required = bool(pin) and not local
    authenticated = True if (local or not pin) else _check_auth_cookie(request, pin)
    payload = {
        "ips": lan_ips(),
        "port": PORT,
        "is_local": local,
        "hostname": socket.gethostname(),
        "guest_mode": guest_mode,
        "guest_readonly": guest_mode == "readonly",
        "guest_no_delete": guest_mode in ("upload_download", "readonly"),
        "auth_required": auth_required,
        "authenticated": authenticated,
    }
    if local:
        payload["share_dir"] = str(get_share_dir())
        payload["has_pin"] = bool(pin)
        payload["access_pin"] = pin
    return payload


@app.get("/api/settings")
def get_settings(request: Request):
    if not _is_local(request):
        raise HTTPException(403, "只有主机可以查看设置")
    cfg = _load_config()
    guest_mode = cfg.get("guest_mode", "readonly" if cfg.get("guest_readonly") else "full")
    return {
        "guest_mode": guest_mode,
        "guest_readonly": guest_mode == "readonly",
        "guest_no_delete": guest_mode in ("upload_download", "readonly"),
        "access_pin": cfg["access_pin"],
        "share_dir": str(get_share_dir()),
    }


def _is_forbidden_internal_dir(p: Path) -> bool:
    """防止把配置/回收站/缩略图目录设为接收区或挂载。"""
    if p == DATA_DIR or DATA_DIR.is_relative_to(p):
        return True
    if any(_is_internal_name(seg) for seg in p.parts):
        return True
    for reserved in (TRASH_DIR.resolve(), THUMBS_DIR.resolve()):
        if p == reserved or p.is_relative_to(reserved) or reserved.is_relative_to(p):
            return True
    for cfg_file in (CONFIG_PATH.resolve(), MOUNTS_PATH.resolve(), NOTES_PATH.resolve(), TRASH_ROOTS_PATH.resolve()):
        if p == cfg_file:
            return True
    return False


@app.post("/api/settings")
async def update_settings(request: Request):
    if not _is_local(request):
        raise HTTPException(403, "只有主机可以修改设置")
    body = await _read_body_dict(request)
    global SHARE_DIR

    share_dir_changed = False
    pin_changed = False
    with _config_lock:
        cfg = _load_config(force_stat=True)
        if "guest_mode" in body:
            mode = str(body["guest_mode"] or "").strip()
            if mode not in _GUEST_MODES:
                raise HTTPException(400, "无效的访客权限模式")
            cfg["guest_mode"] = mode
            cfg["guest_readonly"] = mode == "readonly"
        elif "guest_readonly" in body:
            val = body["guest_readonly"]
            if isinstance(val, bool):
                ro = val
            elif isinstance(val, str):
                ro = val.strip().lower() in ("1", "true", "yes", "on")
            else:
                ro = bool(val)
            cfg["guest_readonly"] = ro
            cfg["guest_mode"] = "readonly" if ro else "full"

        if "access_pin" in body:
            pin = str(body["access_pin"] or "").strip()
            if pin and not _PIN_RE.match(pin):
                raise HTTPException(400, "访问码须为空或 4-8 位字母数字")
            if pin != cfg.get("access_pin", ""):
                pin_changed = True
            cfg["access_pin"] = pin

        if "share_dir" in body:
            raw_dir = str(body["share_dir"] or "").strip().strip('"')
            old_active = get_share_dir()
            if raw_dir == "":
                DEFAULT_SHARE_DIR.mkdir(parents=True, exist_ok=True)
                target = DEFAULT_SHARE_DIR
                new_stored = ""
            else:
                cand = Path(raw_dir).expanduser()
                if not cand.is_dir():
                    raise HTTPException(400, f"不是有效的文件夹: {raw_dir}")
                target = cand.resolve()
                if _is_forbidden_internal_dir(target):
                    raise HTTPException(400, "不能将程序内部数据目录设为接收目录")
                new_stored = "" if target == DEFAULT_SHARE_DIR else str(target)

            mounts = _load_mounts()
            for mname, mpath in mounts.items():
                try:
                    mp = Path(mpath).resolve()
                except OSError:
                    continue
                if target == mp or target.is_relative_to(mp) or mp.is_relative_to(target):
                    raise HTTPException(400, f"接收目录不能与已共享的「{mname}」互为父子目录")

            if target != old_active:
                # Retain access to existing trash before changing the active directory.
                if (old_active / ".sharedock_trash").is_dir():
                    try:
                        _remember_trash_root(old_active)
                    except (OSError, ValueError) as exc:
                        raise HTTPException(409, "无法保存旧回收站位置，接收目录未更换") from exc
                share_dir_changed = True
            cfg["share_dir"] = new_stored

        _save_config(cfg)
        SHARE_DIR = get_share_dir()

    if pin_changed:
        with _share_links_lock:
            _share_links.clear()
        with _zip_tickets_lock:
            for t_entry in _zip_tickets.values():
                if isinstance(t_entry, dict):
                    t_entry["explicit_cancel"] = True
                    t_entry["status"] = "canceled"
                    ev = t_entry.get("cancel_ev")
                    if ev is not None:
                        ev.set()
            _zip_tickets.clear()

    if share_dir_changed:
        _clear_size_cache()
        _trigger_watch_reload()
        _notify_change("files")
    _notify_change("settings")
    guest_mode = cfg["guest_mode"]
    return {
        "guest_mode": guest_mode,
        "guest_readonly": guest_mode == "readonly",
        "guest_no_delete": guest_mode in ("upload_download", "readonly"),
        "access_pin": cfg["access_pin"],
        "share_dir": str(get_share_dir()),
    }


@app.post("/api/settings-pick-dir")
async def settings_pick_dir(request: Request):
    if not _is_local(request):
        raise HTTPException(403, "只有主机可以选择接收目录")
    chosen = await asyncio.to_thread(_pick_dialog_serialized, "dir", "选择接收文件存放的目录")
    return {"path": chosen or None}


@app.post("/api/open-local")
async def open_local(request: Request):
    if not _is_local(request):
        raise HTTPException(403, "只有主机可以打开本机目录")
    body = await _read_body_dict(request)
    raw_path = str(body.get("path", "") or "")
    if not _normalize_rel(raw_path):
        target = get_share_dir()
    else:
        p, _, _ = resolve_virtual_path(raw_path)
        if not p.exists():
            raise HTTPException(404, "路径不存在")
        target = p if p.is_dir() else p.parent

    try:
        if sys.platform == "win32":
            os.startfile(str(target))
        elif sys.platform == "darwin":
            subprocess.Popen(["open", str(target)])
        else:
            subprocess.Popen(["xdg-open", str(target)])
    except OSError as e:
        raise HTTPException(400, f"无法打开目录: {e}")
    return {"ok": True}


# ---------- 文件列表、搜索、目录树与可写目录枚举 ----------

@app.get("/api/list")
def list_dir(request: Request, path: str = Query("")):
    mounts = _load_mounts()
    share_dir = get_share_dir()
    d, cur_rel, is_share, cur_root = resolve_virtual_path_with_root(path, mounts=mounts)
    if not d.exists():
        raise HTTPException(404, "目录不存在")
    if d.is_file():
        raise HTTPException(400, "不是目录")
    cur_root_real = Path(os.path.realpath(cur_root))
    if not _is_within_root(d, cur_root_real):
        raise HTTPException(400, "非法路径")

    local = _is_local(request)
    items = []
    try:
        with os.scandir(d) as it:
            entries = list(it)
    except OSError as e:
        raise HTTPException(403, f"无法读取目录: {e}")

    list_deadline = time.monotonic() + _LIST_BUDGET_SEC

    for e in entries:
        if _is_internal_name(e.name):
            continue
        try:
            if _is_entry_link(e):
                rp = os.path.realpath(e.path)
                if not Path(rp).is_relative_to(cur_root_real):
                    continue
            is_dir = e.is_dir(follow_symlinks=True)
            st = e.stat(follow_symlinks=True)
        except OSError:
            continue
        vpath = f"{cur_rel}/{e.name}" if cur_rel else e.name
        if is_dir:
            ep = Path(e.path)
            cnt = _count_direct_items(ep, cur_root_real, deadline=list_deadline)
            cached = _get_cached_dir_size(ep, cur_root_real)
            if cached is not None:
                sz = None if cached[1] else cached[0]
            elif time.monotonic() < list_deadline:
                calc_sz, partial = dir_size(ep, root=cur_root_real, deadline=list_deadline)
                sz = None if partial else calc_sz
            else:
                sz = None
            item = {
                "name": e.name,
                "path": vpath,
                "is_dir": True,
                "size": sz,
                "item_count": cnt,
                "mtime": int(st.st_mtime),
            }
        else:
            item = {
                "name": e.name,
                "path": vpath,
                "is_dir": False,
                "size": st.st_size,
                "mtime": int(st.st_mtime),
            }
        items.append(item)

    if d == share_dir:
        for name, mpath in mounts.items():
            mp = Path(mpath)
            try:
                if not mp.exists():
                    raise OSError("missing")
                st = mp.stat()
                m_is_dir = mp.is_dir()
                m_is_file = mp.is_file()
                if not m_is_dir and not m_is_file:
                    raise OSError("not file or dir")
            except OSError:
                if local:
                    items.append({
                        "name": name,
                        "path": f"{SHARES_KEY}/{name}",
                        "is_dir": True,
                        "size": None,
                        "mtime": 0,
                        "mount": True,
                        "offline": True,
                        "mount_source": mpath,
                    })
                continue

            if m_is_dir:
                m_root = Path(os.path.realpath(mp))
                cnt = _count_direct_items(mp, m_root, deadline=list_deadline)
                cached = _get_cached_dir_size(mp, m_root)
                if cached is not None:
                    sz = None if cached[1] else cached[0]
                elif time.monotonic() < list_deadline:
                    calc_sz, partial = dir_size(mp, root=m_root, deadline=list_deadline)
                    sz = None if partial else calc_sz
                else:
                    sz = None
                m_item = {
                    "name": name,
                    "path": f"{SHARES_KEY}/{name}",
                    "is_dir": True,
                    "size": sz,
                    "item_count": cnt,
                    "mtime": int(st.st_mtime),
                    "mount": True,
                }
            else:
                m_item = {
                    "name": name,
                    "path": f"{SHARES_KEY}/{name}",
                    "is_dir": False,
                    "size": st.st_size,
                    "mtime": int(st.st_mtime),
                    "mount": True,
                }
            if local:
                m_item["mount_source"] = mpath
            items.append(m_item)

    items.sort(key=lambda x: (bool(x.get("offline")), not x["is_dir"], x["name"].lower()))
    res = {"path": cur_rel, "is_share": is_share, "items": items}
    if is_share and local:
        mount_name = cur_rel.split("/", 2)[1]
        res["mount_source"] = mounts.get(mount_name)
    return Response(json.dumps(res, ensure_ascii=False), media_type="application/json")


@app.get("/api/search")
def search_files(q: str = Query(""), path: str = Query("")):
    """在当前目录（或在根目录包含全部在线挂载）下递归按文件名模糊搜索。"""
    q_clean = (q or "").strip()
    if not q_clean:
        return {"query": "", "items": [], "truncated": False}

    terms = q_clean.lower().split()
    mounts = _load_mounts()
    share_dir = get_share_dir()
    d, cur_rel, is_share, cur_root = resolve_virtual_path_with_root(path, mounts=mounts)
    if not d.exists() or not d.is_dir():
        raise HTTPException(404, "目录不存在")
    cur_root_real = Path(os.path.realpath(cur_root))
    d_real = os.path.realpath(d)
    if not Path(d_real).is_relative_to(cur_root_real):
        raise HTTPException(400, "非法路径")

    deadline = time.monotonic() + _SEARCH_BUDGET_SEC
    items: list[dict] = []
    truncated = False

    # 队列项：(物理目录, 物理真实路径, 虚拟前缀, 根目录约束, 是否来自挂载, 已访问集合)
    queue_dirs: deque[tuple[Path, str, str, Path, bool, set[str]]] = deque()
    queue_dirs.append((d, d_real, cur_rel, cur_root_real, is_share, {os.path.normcase(d_real)}))

    # 根目录搜索时同步纳入全部在线挂载项
    if d == share_dir:
        for mname, mpath in mounts.items():
            mp = Path(mpath)
            try:
                if not mp.exists():
                    continue
                st = mp.stat()
                m_is_dir = mp.is_dir()
                m_is_file = mp.is_file()
                if not m_is_dir and not m_is_file:
                    continue
            except OSError:
                continue
            m_vpath = f"{SHARES_KEY}/{mname}"
            if all(t in mname.lower() for t in terms):
                items.append({
                    "name": mname,
                    "path": m_vpath,
                    "is_dir": m_is_dir,
                    "size": None if m_is_dir else st.st_size,
                    "mtime": int(st.st_mtime),
                    "parent_rel": "",
                    "mount": True,
                })
                if len(items) >= _SEARCH_MAX_RESULTS:
                    truncated = True
                    break
            if m_is_dir:
                m_root_str = os.path.realpath(mp)
                m_root = Path(m_root_str)
                queue_dirs.append((mp, m_root_str, m_vpath, m_root, True, {os.path.normcase(m_root_str)}))

    while queue_dirs and not truncated:
        if time.monotonic() > deadline:
            truncated = True
            break
        cur_dir, cur_real, vprefix, root_real, from_mount, seen = queue_dirs.popleft()
        try:
            with os.scandir(cur_dir) as it:
                for e in it:
                    if _is_internal_name(e.name):
                        continue
                    if time.monotonic() > deadline:
                        truncated = True
                        break
                    try:
                        if _is_entry_link(e):
                            rp = os.path.realpath(e.path)
                            if not Path(rp).is_relative_to(root_real):
                                continue
                        else:
                            rp = os.path.join(cur_real, e.name)
                        e_is_dir = e.is_dir(follow_symlinks=True)
                        st = e.stat(follow_symlinks=True)
                    except OSError:
                        continue

                    evpath = f"{vprefix}/{e.name}" if vprefix else e.name
                    if all(t in e.name.lower() for t in terms):
                        rec = {
                            "name": e.name,
                            "path": evpath,
                            "is_dir": e_is_dir,
                            "size": None if e_is_dir else st.st_size,
                            "mtime": int(st.st_mtime),
                            "parent_rel": vprefix,
                        }
                        if from_mount:
                            rec["mount"] = True
                        items.append(rec)
                        if len(items) >= _SEARCH_MAX_RESULTS:
                            truncated = True
                            break

                    if e_is_dir:
                        rp_key = os.path.normcase(rp)
                        if rp_key not in seen:
                            seen.add(rp_key)
                            queue_dirs.append((Path(e.path), rp, evpath, root_real, from_mount, seen))
        except OSError:
            continue

    payload = {"query": q_clean, "items": items, "truncated": truncated}
    return Response(json.dumps(payload, ensure_ascii=False), media_type="application/json")


@app.get("/api/tree")
def tree(path: str):
    """一次性返回目录全树（扁平相对路径列表，保留空目录），严禁暴露根目录外的符号链接目标。"""
    p, vpath, _, root = resolve_virtual_path_with_root(path)
    if not p.exists():
        raise HTTPException(404, "目录不存在")
    if not p.is_dir():
        raise HTTPException(400, "不是目录")

    root_real = Path(os.path.realpath(root))
    p_real = os.path.realpath(p)
    if not Path(p_real).is_relative_to(root_real):
        raise HTTPException(400, "非法路径")
    out = []
    seen = {os.path.normcase(p_real)}

    def walk(d: Path, d_real: str, rel: str):
        try:
            with os.scandir(d) as it:
                entries = sorted(it, key=lambda e: (not e.is_dir(), e.name.lower()))
        except OSError:
            return
        for e in entries:
            if _is_internal_name(e.name):
                continue
            r = f"{rel}/{e.name}" if rel else e.name
            try:
                if _is_entry_link(e):
                    rp = os.path.realpath(e.path)
                    if not Path(rp).is_relative_to(root_real):
                        continue
                else:
                    rp = os.path.join(d_real, e.name)
                if e.is_dir(follow_symlinks=True):
                    rp_key = os.path.normcase(rp)
                    if rp_key in seen:
                        continue
                    seen.add(rp_key)
                    out.append({"path": r, "is_dir": True})
                    walk(Path(e.path), rp, r)
                elif e.is_file(follow_symlinks=True):
                    out.append({"path": r, "is_dir": False, "size": e.stat(follow_symlinks=True).st_size})
            except OSError:
                continue

    walk(p, p_real, "")
    return Response(
        json.dumps({"root": vpath, "items": out}, ensure_ascii=False),
        media_type="application/json",
    )


@app.get("/api/dirs")
def list_writable_dirs():
    """列出接收区内全部可写目录（含根目录 ""，排序且上限 500 项，供前端移动到对话框使用）。"""
    share_dir = get_share_dir()
    root_real_str = os.path.realpath(share_dir)
    root_real = Path(root_real_str)
    dirs: list[str] = [""]
    seen = {os.path.normcase(root_real_str)}
    q: deque[tuple[Path, str, str]] = deque([(share_dir, root_real_str, "")])

    while q and len(dirs) < _DIRS_MAX:
        cur_dir, cur_real, rel_prefix = q.popleft()
        try:
            with os.scandir(cur_dir) as it:
                sub_entries = [e for e in it if not _is_internal_name(e.name)]
        except OSError:
            continue
        sub_entries.sort(key=lambda e: e.name.lower())
        for e in sub_entries:
            if len(dirs) >= _DIRS_MAX:
                break
            try:
                if _is_entry_link(e):
                    rp = os.path.realpath(e.path)
                    if not Path(rp).is_relative_to(root_real):
                        continue
                else:
                    rp = os.path.join(cur_real, e.name)
                if not e.is_dir(follow_symlinks=True):
                    continue
                rp_key = os.path.normcase(rp)
                if rp_key in seen:
                    continue
                seen.add(rp_key)
                rel = f"{rel_prefix}/{e.name}" if rel_prefix else e.name
                dirs.append(rel)
                q.append((Path(e.path), rp, rel))
            except OSError:
                continue

    dirs.sort(key=lambda s: (s != "", s.lower()))
    return {"dirs": dirs}


# ---------- 上传：流式单文件（推荐）与兼容多文件表单 ----------

def _prepare_upload_target(dir_rel: str, raw_rel: str, preserve_subdirs: bool) -> tuple[Path, Path, str, Path]:
    """解析并创建上传目标目录，返回 (share_dir, target_dir, orig_name, dest_hint)。"""
    check_readonly(dir_rel)
    share_dir = get_share_dir()
    d, cur_rel, _ = resolve_virtual_path(dir_rel)
    if not d.is_dir():
        raise HTTPException(400, "目标目录不存在")

    norm_rel = _normalize_rel(raw_rel)
    parts = [seg for seg in norm_rel.split("/") if seg] if preserve_subdirs else [Path(raw_rel or "unnamed").name]
    if not parts:
        raise HTTPException(400, "非法文件名")

    target_dir = d
    for seg_i, seg in enumerate(parts[:-1]):
        allow_kw = bool(cur_rel) or seg_i > 0
        clean_seg = validate_name(seg, allow_shares_keyword=allow_kw)
        target_dir = target_dir / clean_seg
    if not target_dir.resolve().is_relative_to(share_dir):
        raise HTTPException(400, "非法路径")
    target_dir.mkdir(parents=True, exist_ok=True)
    if not target_dir.resolve().is_relative_to(share_dir):
        raise HTTPException(400, "非法路径")

    allow_kw_file = bool(cur_rel) or len(parts) > 1
    orig_name = validate_name(parts[-1], allow_shares_keyword=allow_kw_file)
    dest_hint = target_dir / orig_name
    return share_dir, target_dir, orig_name, dest_hint


@app.api_route("/api/upload-raw", methods=["POST", "PUT"])
async def upload_raw(
    request: Request,
    dir: str = Query(""),
    rel: str = Query(...),
):
    """流式单文件上传：1MB 内存聚合写入目标目录临时文件 .sdpart_*，完成后原子重命名。"""
    cl_raw = request.headers.get("content-length")
    content_length = 0
    if cl_raw:
        try:
            content_length = int(cl_raw)
        except ValueError:
            content_length = 0

    def _prep_and_check():
        res = _prepare_upload_target(dir, rel, preserve_subdirs=True)
        if content_length > 0:
            try:
                free_bytes = shutil.disk_usage(res[1]).free
            except OSError:
                free_bytes = None
            if free_bytes is not None and free_bytes < content_length + _UPLOAD_DISK_MARGIN:
                raise HTTPException(507, "主机磁盘剩余空间不足")
        return res

    share_dir, target_dir, orig_name, dest_hint = await asyncio.to_thread(_prep_and_check)
    tmp_path = target_dir / f".sdpart_{secrets.token_hex(8)}"

    io_lock = threading.Lock()
    fh = None
    moved = False
    total_bytes = 0

    def _open_tmp():
        return open(tmp_path, "wb")

    def _write_chunk(handle, data: bytes):
        with io_lock:
            if not handle.closed:
                handle.write(data)

    def _close_handle(handle):
        with io_lock:
            if handle is not None and not handle.closed:
                handle.close()

    def _cleanup_tmp(handle):
        with io_lock:
            if handle is not None and not handle.closed:
                try:
                    handle.close()
                except OSError:
                    pass
            try:
                tmp_path.unlink(missing_ok=True)
            except OSError:
                pass

    buf = bytearray()
    try:
        fh = await asyncio.to_thread(_open_tmp)
        async for chunk in request.stream():
            if not chunk:
                continue
            buf.extend(chunk)
            total_bytes += len(chunk)
            if len(buf) >= _UPLOAD_BUF_SIZE:
                payload_bytes = bytes(buf)
                buf.clear()
                await asyncio.to_thread(_write_chunk, fh, payload_bytes)
        if buf:
            payload_bytes = bytes(buf)
            buf.clear()
            await asyncio.to_thread(_write_chunk, fh, payload_bytes)
        await asyncio.to_thread(_close_handle, fh)
        fh = None
        dest = await asyncio.to_thread(_move_unique, tmp_path, dest_hint, share_dir)
        moved = True
    except ClientDisconnect:
        _cleanup_tmp(fh)
        return Response(status_code=499)
    except HTTPException:
        _cleanup_tmp(fh)
        raise
    except OSError as e:
        _cleanup_tmp(fh)
        raise HTTPException(400, f"写入失败: {e}")
    except BaseException:
        _cleanup_tmp(fh)
        raise
    finally:
        if not moved:
            _cleanup_tmp(fh)

    _invalidate_size_cache(target_dir)
    _notify_change("files")
    return {
        "ok": True,
        "name": dest.name,
        "orig_name": orig_name,
        "path": dest.relative_to(share_dir).as_posix(),
        "size": total_bytes,
        "renamed": dest.name != orig_name,
    }


@app.post("/api/upload")
async def upload(
    path: str = Form(""),
    files: list[UploadFile] = File(...),
    rel_paths: list[str] = Form(default=[]),
):
    """兼容旧版表单批量上传；断连/取消/出错均清理半截文件。"""
    check_readonly(path)
    share_dir = get_share_dir()
    d, cur_rel, _ = resolve_virtual_path(path)
    if not d.is_dir():
        raise HTTPException(400, "目标目录不存在")

    saved: list[str] = []
    renamed: list[dict[str, str]] = []
    use_rel = len(rel_paths) == len(files) and len(rel_paths) > 0

    for idx, uf in enumerate(files):
        raw_rel = rel_paths[idx] if use_rel else (uf.filename or "unnamed")
        _, target_dir, orig_name, dest_hint = await asyncio.to_thread(
            _prepare_upload_target, cur_rel, raw_rel, use_rel
        )

        out = None
        dest = None
        done = False
        try:
            out, dest = await asyncio.to_thread(_open_unique_binary, dest_hint, share_dir)
            while chunk := await uf.read(1024 * 1024):
                await asyncio.to_thread(out.write, chunk)
            await asyncio.to_thread(out.close)
            out = None
            done = True
        except ClientDisconnect:
            if out is not None:
                try:
                    out.close()
                except OSError:
                    pass
            if dest and not done:
                try:
                    dest.unlink(missing_ok=True)
                except OSError:
                    pass
            return Response(status_code=499)
        except HTTPException:
            if out is not None:
                try:
                    out.close()
                except OSError:
                    pass
            if dest and not done:
                try:
                    dest.unlink(missing_ok=True)
                except OSError:
                    pass
            raise
        except OSError as e:
            if out is not None:
                try:
                    out.close()
                except OSError:
                    pass
            if dest and not done:
                try:
                    dest.unlink(missing_ok=True)
                except OSError:
                    pass
            raise HTTPException(400, f"写入失败: {e}")
        except BaseException:
            if out is not None:
                try:
                    out.close()
                except OSError:
                    pass
            if dest and not done:
                try:
                    dest.unlink(missing_ok=True)
                except OSError:
                    pass
            raise

        saved.append(dest.name)
        if dest.name != orig_name:
            renamed.append({"from": orig_name, "to": dest.name})

    _invalidate_size_cache(d)
    _notify_change("files")
    return {"saved": saved, "renamed": renamed}


# ---------- 下载、高吞吐聚合打包票据与短链分享 ----------

class _ZipCanceledError(Exception):
    """用户主动取消 ZIP 打包流传输时抛出。"""


class _ZipSourceChangedError(OSError):
    """A source stopped matching the scanned ZIP entry."""


def _iter_file_safe(
    path: Path,
    expected_size: int | None,
    cancel_ev: threading.Event | None = None,
    on_bytes=None,
    on_done=None,
):
    """Read exactly the scanned source, or fail the archive instead of inventing bytes."""
    if cancel_ev is not None and cancel_ev.is_set():
        raise _ZipCanceledError()
    try:
        with open(path, "rb", buffering=0) as fh:
            before = os.fstat(fh.fileno())
            if expected_size is not None and before.st_size != expected_size:
                raise _ZipSourceChangedError()
            sent = 0
            while expected_size is None or sent < expected_size:
                if cancel_ev is not None and cancel_ev.is_set():
                    raise _ZipCanceledError()
                read_len = _ZIP_READ_CHUNK if expected_size is None else min(_ZIP_READ_CHUNK, expected_size - sent)
                chunk = fh.read(read_len)
                if not chunk:
                    break
                sent += len(chunk)
                if on_bytes is not None:
                    on_bytes(len(chunk))
                yield chunk
            after = os.fstat(fh.fileno())
            if (expected_size is not None and sent != expected_size
                    or (before.st_size, before.st_mtime_ns) != (after.st_size, after.st_mtime_ns)):
                raise _ZipSourceChangedError()
    except OSError as exc:
        raise _ZipSourceChangedError("打包源文件无法读取或已变化，请重新选择文件下载") from exc
    if on_done is not None:
        on_done()


def _coalesce_zip_stream(
    zs: ZipStream,
    target_size: int = _ZIP_READ_CHUNK,
    progress_entry: dict | None = None,
):
    """在工作线程内将海量小文件头/数据块聚合成 >=512KB 大块（兼顾 150ms 实时进度刷新），消除线程频繁切换。"""
    cancel_ev = progress_entry.get("cancel_ev") if progress_entry is not None else None
    buf = bytearray()
    last_flush = time.monotonic()
    n_iter = 0
    try:
        for chunk in zs:
            n_iter += 1
            if cancel_ev is not None and cancel_ev.is_set():
                raise _ZipCanceledError()
            if not chunk:
                continue
            buf.extend(chunk)
            if len(buf) >= target_size or (
                (n_iter & 63) == 0 and len(buf) >= 65536 and (time.monotonic() - last_flush) >= 0.20
            ):
                out = bytes(buf)
                buf.clear()
                last_flush = time.monotonic()
                if progress_entry is not None:
                    progress_entry["sent_bytes"] += len(out)
                yield out
        if buf:
            out = bytes(buf)
            buf.clear()
            if progress_entry is not None:
                progress_entry["sent_bytes"] += len(out)
            yield out
        if progress_entry is not None and progress_entry.get("status") != "canceled":
            progress_entry["status"] = "done"
    except (_ZipCanceledError, GeneratorExit):
        if progress_entry is not None:
            progress_entry["status"] = "canceled"
            if cancel_ev is not None:
                cancel_ev.set()
        return
    except BaseException:
        if progress_entry is not None and progress_entry.get("status") == "streaming":
            progress_entry["status"] = "failed"
        raise


def _zip_response(
    zs: ZipStream,
    name: str,
    progress_entry: dict | None = None,
) -> StreamingResponse:
    headers = {"Content-Disposition": _content_disposition("attachment", name)}
    try:
        headers["Content-Length"] = str(len(zs))
    except TypeError:
        pass
    stream = _coalesce_zip_stream(zs, target_size=_ZIP_READ_CHUNK, progress_entry=progress_entry)
    return StreamingResponse(stream, media_type="application/zip", headers=headers)


def _resolve_batch_paths(paths: list[str]) -> list[tuple[Path, str, Path]]:
    mounts = _load_mounts()
    share_dir = get_share_dir()
    resolved: list[tuple[Path, str, Path]] = []
    for x in paths:
        try:
            sp, vp, _, root = resolve_virtual_path_with_root(x, mounts=mounts)
        except HTTPException:
            continue
        if sp != share_dir and sp.exists():
            resolved.append((sp, vp, root))
    return resolved


def _scan_zip_entries(
    resolved: list[tuple[Path, str, Path]],
    max_entries: int = _ZIP_MAX_ENTRIES,
) -> tuple[list[tuple[Path | None, str, int]], int, str]:
    """预扫描目录并生成扁平打包清单 (entries, file_count, zip_name)，零冗余 stat/realpath。"""
    entries: list[tuple[Path | None, str, int]] = []
    seen: set[str] = set()
    file_count = 0

    sorted_res = sorted(resolved, key=lambda tup: not tup[0].is_dir())
    non_share_tops = {vp.split("/", 1)[0] for _, vp, _ in sorted_res if vp and not vp.startswith(SHARES_KEY + "/")}

    for t, vp, root in sorted_res:
        if not vp:
            base_arc = t.name or "download"
        elif vp.startswith(SHARES_KEY + "/"):
            stripped = vp[len(SHARES_KEY) + 1:]
            base_arc = vp if stripped.split("/", 1)[0] in non_share_tops else stripped
        else:
            base_arc = vp

        if t.is_dir():
            added_in_dir = 0
            for ep, is_dir, sz, _mtime in walk_entries(t, root=root):
                rel = ep.relative_to(t).as_posix()
                if is_dir:
                    dir_arc = f"{base_arc}/{rel}/"
                    if dir_arc not in seen:
                        seen.add(dir_arc)
                        entries.append((None, dir_arc, 0))
                else:
                    arc = f"{base_arc}/{rel}"
                    if arc not in seen:
                        seen.add(arc)
                        entries.append((ep, arc, sz))
                        file_count += 1
                added_in_dir += 1
                if len(entries) > max_entries:
                    raise HTTPException(400, f"打包条目数超过上限（最多 {max_entries} 项），请分批下载")
            if added_in_dir == 0:
                dir_arc = f"{base_arc.rstrip('/')}/"
                if dir_arc not in seen:
                    seen.add(dir_arc)
                    entries.append((None, dir_arc, 0))
        else:
            if base_arc not in seen:
                try:
                    st_size = t.stat().st_size
                except OSError:
                    continue
                seen.add(base_arc)
                entries.append((t, base_arc, st_size))
                file_count += 1
                if len(entries) > max_entries:
                    raise HTTPException(400, f"打包条目数超过上限（最多 {max_entries} 项），请分批下载")

    if len(resolved) == 1:
        single_vp = resolved[0][1]
        last_seg = single_vp.split("/")[-1] if single_vp else (resolved[0][0].name or "download")
        zip_name = f"{last_seg}.zip"
    else:
        zip_name = f"ShareDock-{len(resolved)}项.zip"
    return entries, file_count, zip_name


def _build_zipstream_from_entries(
    entries: list[tuple[Path | None, str, int]],
    progress_entry: dict | None = None,
) -> ZipStream:
    """从预扫描条目极速构建 ZipStream(sized=True)，不触发任何额外磁盘 stat 调用。"""
    zs = ZipStream(sized=True, compress_type=zipfile.ZIP_STORED)
    cancel_ev = progress_entry.get("cancel_ev") if progress_entry is not None else None

    def _on_file_done():
        if progress_entry is not None:
            progress_entry["files_done"] += 1

    for fpath, arc, sz in entries:
        if fpath is None:
            zs.mkdir(arc)
        else:
            zs.add(
                _iter_file_safe(fpath, sz, cancel_ev=cancel_ev, on_done=_on_file_done),
                arc,
                size=sz,
            )
    return zs


def _build_zip_from_resolved(resolved: list[tuple[Path, str, Path]]) -> StreamingResponse:
    entries, _file_count, zip_name = _scan_zip_entries(resolved)
    zs = _build_zipstream_from_entries(entries)
    return _zip_response(zs, zip_name)


def _build_folder_zip_response(p: Path, vpath: str, root: Path) -> StreamingResponse:
    entries, _file_count, zip_name = _scan_zip_entries([(p, vpath, root)])
    zs = _build_zipstream_from_entries(entries)
    return _zip_response(zs, zip_name)


@app.get("/api/download")
def download(path: str):
    p, vpath, _, root = resolve_virtual_path_with_root(path)
    if not p.exists():
        raise HTTPException(404, "文件不存在")
    if p.is_file():
        return FileResponse(p, filename=p.name)
    return _build_folder_zip_response(p, vpath, root)


@app.post("/api/zip")
async def zip_selected(request: Request):
    """兼容接口：把选中的文件/文件夹打包成 zip 下载（在后台线程预扫描，不阻塞事件循环）。"""
    paths = await _read_paths_list(request)

    def _prep():
        resolved = _resolve_batch_paths(paths)
        if not resolved:
            raise HTTPException(400, "所选文件不存在（可能已被删除）")
        return _build_zip_from_resolved(resolved)

    return await asyncio.to_thread(_prep)


_zip_tickets: dict[str, dict] = {}


@app.post("/api/zip-ticket")
async def create_zip_ticket(request: Request):
    """后台线程预扫描待打包路径，返回单文件直下地址或带精确总字节数的 ZIP 票据。"""
    paths = await _read_paths_list(request)

    def _scan():
        resolved = _resolve_batch_paths(paths)
        if not resolved:
            raise HTTPException(400, "所选文件不存在（可能已被删除）")
        if len(resolved) == 1 and resolved[0][0].is_file():
            vp = resolved[0][1]
            return {
                "single_file_url": f"/api/download?path={urllib.parse.quote(vp, safe='')}",
                "count": 1,
            }
        entries, file_count, zip_name = _scan_zip_entries(resolved)
        sizing_zs = _build_zipstream_from_entries(entries)
        total_bytes = len(sizing_zs)
        return {
            "resolved_count": len(resolved),
            "entries": entries,
            "file_count": file_count,
            "total_bytes": total_bytes,
            "zip_name": zip_name,
        }

    scan_res = await asyncio.to_thread(_scan)
    if "single_file_url" in scan_res:
        return scan_res

    now = time.time()
    ticket = secrets.token_urlsafe(18)
    ticket_entry = {
        "exp": now + _ZIP_TICKET_TTL_SEC,
        "entries": scan_res["entries"],
        "zip_name": scan_res["zip_name"],
        "file_count": scan_res["file_count"],
        "total_bytes": scan_res["total_bytes"],
        "sent_bytes": 0,
        "files_done": 0,
        "status": "ready",
        "cancel_ev": threading.Event(),
        "explicit_cancel": False,
    }
    with _zip_tickets_lock:
        for k in [k for k, v in _zip_tickets.items() if v["exp"] < now]:
            _zip_tickets.pop(k, None)
        if len(_zip_tickets) >= _ZIP_TICKET_MAX:
            oldest = sorted(_zip_tickets.items(), key=lambda kv: kv[1]["exp"])[: _ZIP_TICKET_MAX // 4]
            for old_k, _ in oldest:
                _zip_tickets.pop(old_k, None)
        _zip_tickets[ticket] = ticket_entry

    return {
        "ticket": ticket,
        "url": f"/api/zip-download/{ticket}",
        "count": scan_res["resolved_count"],
        "file_count": scan_res["file_count"],
        "total_bytes": scan_res["total_bytes"],
        "name": scan_res["zip_name"],
    }


@app.get("/api/zip-progress/{ticket}")
def get_zip_progress(ticket: str):
    now = time.time()
    with _zip_tickets_lock:
        entry = _zip_tickets.get(ticket)
        if entry is None or entry["exp"] < now:
            if entry is not None:
                _zip_tickets.pop(ticket, None)
            raise HTTPException(404, "打包任务不存在或已过期")
        return {
            "ticket": ticket,
            "status": entry["status"],
            "sent_bytes": entry["sent_bytes"],
            "total_bytes": entry["total_bytes"],
            "files_done": entry["files_done"],
            "file_count": entry["file_count"],
            "name": entry["zip_name"],
        }


@app.post("/api/zip-cancel/{ticket}")
def cancel_zip_ticket(ticket: str):
    with _zip_tickets_lock:
        entry = _zip_tickets.get(ticket)
        if entry is not None:
            entry["explicit_cancel"] = True
            entry["status"] = "canceled"
            entry["cancel_ev"].set()
    return {"ok": True}


@app.get("/api/zip-download/{ticket}")
def download_zip_ticket(ticket: str):
    now = time.time()
    with _zip_tickets_lock:
        entry = _zip_tickets.get(ticket)
        if entry is None or entry["exp"] < now:
            _zip_tickets.pop(ticket, None)
            raise HTTPException(404, "打包链接已过期，请重新选择下载")
        if entry.get("explicit_cancel"):
            raise HTTPException(404, "打包下载已取消")
        # 支持 TTL 内首次流式传输或断流重试，直接复用预扫描列表实现毫秒级 TTFB
        prev_ev = entry.get("cancel_ev")
        if prev_ev is not None and entry.get("status") == "streaming":
            prev_ev.set()
        entry["cancel_ev"] = threading.Event()
        entry["sent_bytes"] = 0
        entry["files_done"] = 0
        entry["status"] = "streaming"
        entries = entry["entries"]
        zip_name = entry["zip_name"]

    zs = _build_zipstream_from_entries(entries, progress_entry=entry)
    return _zip_response(zs, zip_name, progress_entry=entry)


_share_links: "OrderedDict[str, dict]" = OrderedDict()


def _gen_short_code(length: int = 6) -> str:
    return "".join(secrets.choice(_SHORT_CODE_ALPHABET) for _ in range(length))


@app.post("/api/share-link")
async def create_share_link(request: Request):
    """生成 6 位短链码（24 小时有效），供单文件/目录扫码直达或打包直下。"""
    body = await _read_body_dict(request)
    raw_path = str(body.get("path", "") or "")
    download_flag = body.get("download", True)
    if isinstance(download_flag, str):
        download_flag = download_flag.strip().lower() not in ("0", "false", "no")
    else:
        download_flag = bool(download_flag)

    p, vpath, _ = resolve_virtual_path(raw_path)
    try:
        st = p.stat()
        target_key = (str(p.resolve()), st.st_dev, st.st_ino)
    except OSError as exc:
        raise HTTPException(404, "文件或目录不存在") from exc

    now = time.time()
    with _share_links_lock:
        for stale_k in [k for k, v in _share_links.items() if now - float(v.get("created_at", 0)) > _SHARE_LINK_TTL_SEC]:
            _share_links.pop(stale_k, None)
        for existing_code, info in _share_links.items():
            if info["path"] == vpath and info["target"] == target_key and info["download"] == download_flag:
                _share_links.move_to_end(existing_code)
                return {"code": existing_code, "url_path": f"/s/{existing_code}"}
        code = _gen_short_code(6)
        while code in _share_links:
            code = _gen_short_code(6)
        _share_links[code] = {
            "path": vpath,
            "target": target_key,
            "download": download_flag,
            "created_at": now,
        }
        while len(_share_links) > _SHARE_LINKS_MAX:
            _share_links.popitem(last=False)

    return {"code": code, "url_path": f"/s/{code}"}


@app.get("/s/{code}")
def resolve_share_link(code: str, request: Request):
    """短链与普通下载使用同样的访客访问码规则。"""
    if len(code) != 6 or any(ch not in _SHORT_CODE_ALPHABET for ch in code):
        raise HTTPException(404, "分享链接不存在或已失效")
    pin = _get_config_cached()["access_pin"]
    if pin and not _is_local(request) and not _check_auth_cookie(request, pin):
        return RedirectResponse(url=f"/#share={code}", status_code=303,
                                headers={"Cache-Control": "no-store"})
    now = time.time()
    with _share_links_lock:
        info = _share_links.get(code)
        if info is not None:
            if now - float(info.get("created_at", 0)) > _SHARE_LINK_TTL_SEC:
                _share_links.pop(code, None)
                info = None
            else:
                _share_links.move_to_end(code)
    if info is None:
        raise HTTPException(404, "分享链接不存在或已失效")

    p, vpath, _, root = resolve_virtual_path_with_root(info["path"])
    try:
        st = p.stat()
        current_key = (str(p.resolve()), st.st_dev, st.st_ino)
    except OSError as exc:
        raise HTTPException(404, "目标文件或目录已不存在") from exc
    if current_key != info.get("target"):
        raise HTTPException(404, "目标文件或目录已变化，请重新生成分享链接")
    if p.is_file():
        return FileResponse(p, filename=p.name)
    if info.get("download"):
        return _build_folder_zip_response(p, vpath, root)
    encoded = urllib.parse.quote(vpath, safe="")
    return RedirectResponse(url=f"/#path={encoded}", status_code=302)


# ---------- 在线预览与图片缩略图 ----------

def _decode_text_bytes(raw: bytes, truncated: bool = False) -> str:
    """优先按 UTF-8 解码，失败时回退 GB18030（兼容中文 Windows 文本文件）。"""
    cuts = range(4) if truncated else (0,)
    for enc in ("utf-8-sig", "gb18030"):
        for cut in cuts:
            chunk = raw[:-cut] if cut else raw
            try:
                return chunk.decode(enc)
            except UnicodeDecodeError:
                continue
    return raw.decode("utf-8", errors="replace")


@app.get("/api/preview")
def preview(path: str):
    """按原始类型返回文件内容用于在线预览；禁用脚本执行并兼容常见中文编码。"""
    p = safe_path(path)
    if not p.is_file():
        raise HTTPException(404, "文件不存在")
    suffix = p.suffix.lower()
    if suffix in TEXT_EXTS:
        size = p.stat().st_size
        with open(p, "rb") as f:
            raw = f.read(TEXT_PREVIEW_LIMIT + 1)
        truncated = len(raw) > TEXT_PREVIEW_LIMIT
        if truncated:
            raw = raw[:TEXT_PREVIEW_LIMIT]
        text = _decode_text_bytes(raw, truncated=truncated)
        headers = {
            "X-Content-Type-Options": "nosniff",
            "X-Preview-Truncated": "1" if truncated else "0",
            "X-Preview-Size": str(size),
        }
        return Response(text, media_type="text/plain; charset=utf-8", headers=headers)

    guess = mimetypes.guess_type(p.name)[0] or "application/octet-stream"
    headers = {"X-Content-Type-Options": "nosniff"}
    if suffix in (".svg", ".html", ".htm", ".xml") or "svg" in guess or "html" in guess:
        headers["Content-Security-Policy"] = "default-src 'none'; style-src 'unsafe-inline'; sandbox"
    if suffix == ".pdf" or guess == "application/pdf" or guess.startswith(("image/", "video/", "audio/")):
        headers["Content-Disposition"] = _content_disposition("inline", p.name)
    return FileResponse(p, media_type=guess, headers=headers)


_thumb_sem = threading.BoundedSemaphore(3)
_thumb_gen_lock = threading.Lock()
_thumb_gen_counter = 0


def _prune_thumb_cache():
    try:
        with os.scandir(THUMBS_DIR) as it:
            files = [(e.path, e.stat().st_mtime) for e in it if e.is_file() and e.name.endswith(".jpg")]
        if len(files) > _THUMBS_MAX_FILES:
            files.sort(key=lambda x: x[1])
            for fp, _ in files[: len(files) - int(_THUMBS_MAX_FILES * 0.75)]:
                try:
                    os.unlink(fp)
                except OSError:
                    pass
    except OSError:
        pass


def _generate_thumbnail(src: Path, cache_path: Path, max_side: int):
    from PIL import Image, ImageOps

    global _thumb_gen_counter
    THUMBS_DIR.mkdir(parents=True, exist_ok=True)
    with Image.open(src) as im:
        orient = im.getexif().get(0x0112, 1) if hasattr(im, "getexif") else 1
        if im.format == "JPEG" and orient in (1, None):
            try:
                im.draft("RGB", (max_side * 2, max_side * 2))
            except Exception:
                pass
        im = ImageOps.exif_transpose(im)
        im.thumbnail((max_side, max_side), Image.Resampling.BILINEAR)
        if im.mode in ("RGBA", "LA") or (im.mode == "P" and "transparency" in im.info):
            bg = Image.new("RGB", im.size, (255, 255, 255))
            rgba = im.convert("RGBA")
            bg.paste(rgba, mask=rgba.split()[3])
            out_im = bg
        elif im.mode != "RGB":
            out_im = im.convert("RGB")
        else:
            out_im = im

        fd, tmp_name = tempfile.mkstemp(prefix=".th_", suffix=".tmp", dir=str(THUMBS_DIR))
        try:
            with os.fdopen(fd, "wb") as f:
                out_im.save(f, format="JPEG", quality=82)
            try:
                os.replace(tmp_name, cache_path)
            except PermissionError:
                # Windows 并发读取同一缩略图时保留已有文件并清理临时文件
                try:
                    os.unlink(tmp_name)
                except OSError:
                    pass
                if not cache_path.is_file():
                    raise
        except Exception:
            try:
                os.unlink(tmp_name)
            except OSError:
                pass
            raise

    should_prune = False
    with _thumb_gen_lock:
        _thumb_gen_counter += 1
        if _thumb_gen_counter >= 50:
            _thumb_gen_counter = 0
            should_prune = True
    if should_prune:
        _prune_thumb_cache()


@app.get("/api/thumb")
def thumbnail(request: Request, path: str = Query(...), w: int = Query(320)):
    """生成并缓存 EXIF 方向矫正后的光栅图片缩略图（限制并发解码保护 CPU）。"""
    p = safe_path(path)
    if not p.is_file():
        raise HTTPException(404, "文件不存在")
    if p.suffix.lower() not in THUMB_EXTS:
        raise HTTPException(400, "该文件类型不支持缩略图")

    max_side = max(64, min(640, int(w)))
    try:
        st = p.stat()
    except OSError:
        raise HTTPException(404, "无法读取文件")

    key_src = f"{p}|{st.st_mtime_ns}|{st.st_size}|{max_side}".encode("utf-8")
    key = hashlib.sha256(key_src).hexdigest()[:24]
    etag = f'"{key}"'
    cache_headers = {
        "ETag": etag,
        "Cache-Control": "private, max-age=3600",
        "X-Content-Type-Options": "nosniff",
    }

    inm = request.headers.get("if-none-match", "")
    if inm.strip() == etag:
        return Response(status_code=304, headers=cache_headers)

    cache_path = THUMBS_DIR / f"{key}.jpg"
    if not cache_path.is_file():
        with _thumb_sem:
            if not cache_path.is_file():
                try:
                    _generate_thumbnail(p, cache_path, max_side)
                except Exception:
                    raise HTTPException(400, "无法生成缩略图")

    return FileResponse(cache_path, media_type="image/jpeg", headers=cache_headers)


# ---------- 目录/文件写操作、批量移动与同分区回收站撤销 ----------

@app.post("/api/mkdir")
async def mkdir(request: Request):
    body = await _read_body_dict(request)
    path = str(body.get("path", "") or "")
    check_readonly(path)
    norm = _normalize_rel(path)
    parts = [seg for seg in norm.split("/") if seg]
    if not parts:
        raise HTTPException(400, "请输入文件夹名称")
    for i, seg in enumerate(parts):
        validate_name(seg, allow_shares_keyword=(i > 0))
    d, _, _ = resolve_virtual_path(norm)
    if d.exists():
        raise HTTPException(400, "同名文件或文件夹已存在")
    try:
        d.mkdir(parents=True)
    except OSError as e:
        raise HTTPException(400, f"创建失败: {e}")
    _invalidate_size_cache(d.parent)
    _notify_change("files")
    return {"ok": True}


@app.post("/api/rename")
async def rename(request: Request):
    body = await _read_body_dict(request)
    path = str(body.get("path", "") or "")
    name = str(body.get("name", "") or "")
    check_readonly(path)
    share_dir = get_share_dir()
    p, _, _ = resolve_virtual_path(path)
    if p == share_dir:
        raise HTTPException(400, "不能重命名根目录")
    if not p.exists():
        raise HTTPException(404, "文件不存在")
    clean = validate_name(name, allow_shares_keyword=(p.parent != share_dir))
    new = p.parent / clean
    if not new.resolve().is_relative_to(share_dir):
        raise HTTPException(400, "非法名称")
    if new.exists() and not (p.name.lower() == clean.lower() and p.parent == new.parent):
        raise HTTPException(400, "同名文件或文件夹已存在")
    try:
        p.rename(new)
    except OSError as e:
        raise HTTPException(400, f"重命名失败: {e}")
    _invalidate_size_cache(p)
    _invalidate_size_cache(new)
    _notify_change("files")
    return {"ok": True}


@app.post("/api/move")
async def move_items(request: Request):
    """将接收区内的一个或多个文件/文件夹移动到指定目标目录（冲突自动追加 (1) 后缀）。"""
    if not _is_local(request):
        cfg = _get_config_cached()
        if cfg.get("guest_mode", "full") != "full":
            raise HTTPException(403, "当前权限模式禁止移动文件")

    body = await _read_body_dict(request)
    raw_paths = body.get("paths")
    if not isinstance(raw_paths, list) or not raw_paths:
        raise HTTPException(400, "缺少有效的 paths 参数")
    paths = [str(x) for x in raw_paths if isinstance(x, str) and x.strip()]
    if not paths:
        raise HTTPException(400, "缺少有效的 paths 参数")

    raw_target = str(body.get("target_dir", "") or "")
    check_readonly(raw_target)
    share_dir = get_share_dir()
    share_real = Path(os.path.realpath(share_dir))
    target_p, _, target_is_share, _ = resolve_virtual_path_with_root(raw_target)
    if target_is_share:
        raise HTTPException(400, "共享内容是只读的")
    if not target_p.exists() or not target_p.is_dir():
        raise HTTPException(404, "目标文件夹不存在")
    target_real = Path(os.path.realpath(target_p))
    if not target_real.is_relative_to(share_real):
        raise HTTPException(400, "非法目标路径")

    sources: list[tuple[Path, Path]] = []
    seen_vp: set[str] = set()
    for raw_src in paths:
        norm_src = _normalize_rel(raw_src)
        if norm_src in ("", "."):
            continue
        check_readonly(norm_src)
        src_p, src_vp, src_is_share, _ = resolve_virtual_path_with_root(norm_src)
        if src_is_share:
            raise HTTPException(400, "共享内容是只读的")
        if src_vp in seen_vp or src_p == share_dir:
            continue
        seen_vp.add(src_vp)
        if not src_p.exists():
            raise HTTPException(404, f"文件或文件夹不存在: {src_p.name}")
        src_real = Path(os.path.realpath(src_p))
        if not src_real.is_relative_to(share_real):
            raise HTTPException(400, "非法源路径")
        if src_p.is_dir():
            if target_real == src_real or target_real.is_relative_to(src_real):
                raise HTTPException(400, "不能将文件夹移动到自身或其子目录中")
        validate_name(src_p.name, allow_shares_keyword=(target_real != share_real))
        sources.append((src_p, src_real))

    def _do_move() -> tuple[int, int, set[Path]]:
        moved_count = 0
        renamed_count = 0
        dirty_dirs: set[Path] = set()
        for src_p, _src_real in sources:
            if not src_p.exists():
                continue
            if Path(os.path.realpath(src_p.parent)) == target_real:
                continue
            orig_name = src_p.name
            is_dir = src_p.is_dir()
            dest_hint = target_p / orig_name
            with _upload_move_lock:
                if is_dir:
                    cands = [dest_hint] + [dest_hint.with_name(f"{orig_name} ({i})") for i in range(1, 1000)]
                else:
                    stem, suf = dest_hint.stem, dest_hint.suffix
                    cands = [dest_hint] + [dest_hint.with_name(f"{stem} ({i}){suf}") for i in range(1, 1000)]
                final_dest = None
                for cand in cands:
                    if not cand.resolve().is_relative_to(share_real):
                        raise HTTPException(400, "非法目标文件名")
                    if not cand.exists():
                        final_dest = cand
                        break
                if final_dest is None:
                    raise HTTPException(400, "目标位置同名项过多，无法移动")
                old_parent = src_p.parent
                shutil.move(str(src_p), str(final_dest))
            moved_count += 1
            if final_dest.name != orig_name:
                renamed_count += 1
            dirty_dirs.add(old_parent)
            dirty_dirs.add(target_p)
        return moved_count, renamed_count, dirty_dirs

    try:
        moved_count, renamed_count, dirty_dirs = await asyncio.to_thread(_do_move)
    except HTTPException:
        raise
    except OSError as e:
        raise HTTPException(400, f"移动失败: {e}")

    if moved_count > 0:
        for dd in dirty_dirs:
            _invalidate_size_cache(dd)
        _notify_change("files")
    return {"ok": True, "moved": moved_count, "renamed": renamed_count}


def _move_to_trash(p: Path, vpath: str, share_dir: Path, trash_id: str):
    trash_root = share_dir / ".sharedock_trash"
    entry = trash_root / trash_id
    with _trash_lock:
        _remember_trash_root(share_dir)
        trash_root.mkdir(exist_ok=True)
        if trash_root.resolve() != trash_root:
            raise OSError("回收站目录不能是链接")
        entry.mkdir()
        item = entry / "item"
        try:
            # Prepare recovery metadata first. The payload moves atomically on the same volume.
            _atomic_write_json(entry / "meta.json", {
                "trash_id": trash_id, "orig_rel": vpath, "name": p.name,
                "is_dir": p.is_dir(), "deleted_at": int(time.time()), "share_dir": str(share_dir),
            })
            os.replace(p, item)
        except BaseException:
            # Never remove a payload while handling a delete or metadata failure.
            if not item.exists() and not item.is_symlink():
                try:
                    (entry / "meta.json").unlink(missing_ok=True)
                    entry.rmdir()
                except OSError:
                    pass
            raise


@app.post("/api/delete")
async def delete_item(request: Request):
    """Move to the same-volume trash without losing the recovery metadata."""
    body = await _read_body_dict(request)
    path = str(body.get("path", "") or "")
    check_readonly(path)
    p, vpath, _, share_dir = resolve_virtual_path_with_root(path)
    if p == share_dir:
        raise HTTPException(400, "不能删除根目录")
    if not p.exists():
        raise HTTPException(404, "文件不存在")
    trash_id = secrets.token_hex(8)
    try:
        await asyncio.to_thread(_move_to_trash, p, vpath, share_dir, trash_id)
    except (OSError, ValueError) as exc:
        raise HTTPException(400, f"删除失败: {exc}") from exc
    _invalidate_size_cache(p)
    _notify_change("files")
    return {"ok": True, "trash_id": trash_id, "name": p.name}


@app.get("/api/trash")
def trash_list(request: Request):
    if not _is_local(request):
        raise HTTPException(403, "只有主机可以查看回收站")
    _cleanup_old_trash()
    items = []
    with _trash_lock:
        for tdir, root in _trash_locations():
            try:
                entries = list(tdir.iterdir())
            except OSError:
                continue
            for entry in entries:
                rec = _trash_record(entry, root)
                if rec:
                    items.append({k: rec[k] for k in ("trash_id", "name", "orig_rel", "deleted_at")}
                                 | {"share_dir": str(rec["root"])})
    return {"items": sorted(items, key=lambda e: e["deleted_at"], reverse=True)}


def _restore_trash_entry(trash_id: str, is_host: bool) -> tuple[Path, Path]:
    active = get_share_dir()
    with _trash_lock:
        record = next((rec for tdir, root in _trash_locations()
                       if (rec := _trash_record(tdir / trash_id, root)) is not None), None)
        if record is None or time.time() - record["deleted_at"] > _TRASH_TTL_SEC:
            raise HTTPException(404, "回收站记录不存在或已过期")
        share_dir = record["root"]
        if share_dir != active and not is_host:
            raise HTTPException(403, "旧接收目录中的条目仅主机可恢复")
        if not share_dir.is_dir() or share_dir.resolve() != share_dir:
            raise HTTPException(409, "原接收目录不可用，未移动回收站中的文件")
        parts = _normalize_rel(record["orig_rel"]).split("/")
        clean = [validate_name(seg, allow_shares_keyword=(idx > 0)) for idx, seg in enumerate(parts)]
        dest_hint = share_dir.joinpath(*clean)
        parent = dest_hint.parent
        if not parent.resolve().is_relative_to(share_dir):
            raise HTTPException(400, "非法恢复路径")
        parent.mkdir(parents=True, exist_ok=True)
        entry = record["entry"]
        item = entry / "item"
        if item.resolve() != item:
            raise HTTPException(400, "无法恢复链接条目")
        with _upload_move_lock:
            is_dir = item.is_dir()
            for i in range(1000):
                if not i:
                    dest = dest_hint
                elif is_dir:
                    dest = dest_hint.with_name(f"{dest_hint.name} ({i})")
                else:
                    dest = dest_hint.with_name(f"{dest_hint.stem} ({i}){dest_hint.suffix}")
                if not dest.resolve().is_relative_to(share_dir):
                    raise HTTPException(400, "非法恢复路径")
                if not dest.exists() and not dest.is_symlink():
                    shutil.move(str(item), str(dest))
                    # Payload is safely out; only remove non-payload metadata.
                    try:
                        (entry / "meta.json").unlink(missing_ok=True)
                        entry.rmdir()
                    except OSError:
                        pass
                    return dest, share_dir
        raise HTTPException(400, "目标位置同名项过多，无法恢复")


@app.post("/api/trash/restore")
async def trash_restore(request: Request):
    body = await _read_body_dict(request)
    trash_id = str(body.get("trash_id", "") or "").strip()
    if not _TRASH_ID_RE.fullmatch(trash_id):
        raise HTTPException(400, "无效的回收站标识")
    try:
        restored, root = await asyncio.to_thread(_restore_trash_entry, trash_id, _is_local(request))
    except OSError as exc:
        raise HTTPException(400, f"恢复失败: {exc}") from exc
    _invalidate_size_cache(restored)
    _notify_change("files")
    return {"ok": True, "name": restored.name, "path": restored.relative_to(root).as_posix()}


# ---------- 局域网文字便签 ----------

@app.get("/api/notes")
def list_notes():
    with _notes_lock:
        notes = _load_notes()
    return {"notes": notes}


@app.post("/api/notes")
async def add_note(request: Request):
    body = await _read_body_dict(request)
    raw = body.get("text")
    if not isinstance(raw, str) or not raw.strip():
        raise HTTPException(400, "内容不能为空")
    if len(raw) > _NOTES_MAX_LEN:
        raise HTTPException(400, f"内容长度不能超过 {_NOTES_MAX_LEN} 字符")

    note = {
        "id": secrets.token_hex(6),
        "text": raw,
        "created_at": int(time.time()),
        "is_host": _is_local(request),
    }
    with _notes_lock:
        notes = _load_notes()
        notes.insert(0, note)
        _save_notes(notes[:_NOTES_MAX])
    _notify_change("notes")
    return {"note": note}


@app.post("/api/notes/delete")
async def delete_note(request: Request):
    body = await _read_body_dict(request)
    note_id = str(body.get("id", "") or "").strip()
    if not note_id:
        raise HTTPException(400, "缺少便签 ID")
    with _notes_lock:
        notes = _load_notes()
        new_notes = [n for n in notes if n["id"] != note_id]
        if len(new_notes) == len(notes):
            raise HTTPException(404, "便签不存在")
        _save_notes(new_notes)
    _notify_change("notes")
    return {"ok": True}


# ---------- SSE 实时事件流 ----------

@app.get("/api/events")
async def events(request: Request):
    loop = asyncio.get_running_loop()
    q: asyncio.Queue = asyncio.Queue(maxsize=32)
    sub = (loop, q)
    with _event_lock:
        if len(_sse_subscribers) >= _SSE_MAX_SUBSCRIBERS:
            raise HTTPException(503, "实时连接数已达上限")
        init_ver = _event_ver
        _sse_subscribers.add(sub)

    async def gen():
        try:
            yield f'event: init\ndata: {json.dumps({"v": init_ver, "kind": "init"})}\n\n'
            last_ping = time.monotonic()
            while True:
                if _uvicorn_server is not None and _uvicorn_server.should_exit:
                    break
                if await request.is_disconnected():
                    break
                try:
                    item = await asyncio.wait_for(q.get(), timeout=1.0)
                except asyncio.TimeoutError:
                    now = time.monotonic()
                    if now - last_ping >= 25.0:
                        yield ": keepalive\n\n"
                        last_ping = now
                    continue
                if item is None:
                    break
                ver, kind = item
                yield f'event: change\ndata: {json.dumps({"v": ver, "kind": kind})}\n\n'
                last_ping = time.monotonic()
        finally:
            with _event_lock:
                _sse_subscribers.discard(sub)

    return StreamingResponse(
        gen(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )


# ---------- 局域网 IP 探测（优先真实默认出站网卡） ----------

def _is_tun_bench_ip(ip: str) -> bool:
    """RFC 2544 (198.18.0.0/15) 常被代理/VPN TUN 虚拟网卡占用，局域网设备无法直连。"""
    return ip.startswith("198.18.") or ip.startswith("198.19.")


def _is_unusable_ip(ip: str) -> bool:
    return not ip or ip.startswith("127.") or ip.startswith("169.254.") or ip.startswith("0.")


def _subnet_rank(ip: str) -> int:
    if ip.startswith("192.168.56."):
        return 4  # VirtualBox Host-Only 网卡降级排后
    if ip.startswith("192.168."):
        return 0
    if ip.startswith("10."):
        return 1
    if ip.startswith("172."):
        parts = ip.split(".")
        if len(parts) == 4 and parts[1].isdigit() and 16 <= int(parts[1]) <= 31:
            return 2
    return 3


def lan_ips() -> list[str]:
    ips: set[str] = set()
    tun_fallback: set[str] = set()
    primary: str | None = None
    # 优先用公网 DNS 路由探测默认出站网卡（UDP connect 不实际发包），若命中 TUN 虚拟网卡则跳过并回退常见私网/热点网关
    for target in (
        ("8.8.8.8", 80),
        ("223.5.5.5", 80),
        ("192.168.0.1", 80),
        ("192.168.1.1", 80),
        ("192.168.31.1", 80),
        ("192.168.2.1", 80),
        ("172.20.10.1", 80),
        ("10.0.0.1", 80),
    ):
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
                s.connect(target)
                ip = s.getsockname()[0]
                if _is_unusable_ip(ip):
                    continue
                if _is_tun_bench_ip(ip):
                    tun_fallback.add(ip)
                    continue
                primary = ip
                ips.add(ip)
                break
        except OSError:
            continue

    try:
        for info in socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET):
            ip = info[4][0]
            if _is_unusable_ip(ip):
                continue
            if _is_tun_bench_ip(ip):
                tun_fallback.add(ip)
                continue
            ips.add(ip)
    except OSError:
        pass

    def pref(ip: str) -> tuple[int, int, str]:
        is_primary = 0 if (ip == primary and not ip.startswith("192.168.56.")) else 1
        return (is_primary, _subnet_rank(ip), ip)

    if ips:
        return sorted(ips, key=pref)
    if tun_fallback:
        return sorted(tun_fallback)
    return ["127.0.0.1"]


# ---------- 本机文件夹/单文件零拷贝挂载：仅主机可增删，所有访客只读 ----------

_pick_lock = threading.Lock()
_tk_init_lock = threading.Lock()
_tk_started = False
_tk_tasks: "queue.Queue[tuple[str | None, str | None, queue.Queue | None]]" = queue.Queue()


def _tk_worker():
    """常驻 Tk 线程：系统文件夹/文件对话框都在这里串行弹出。"""
    import tkinter as tk
    from tkinter import filedialog

    try:
        root = tk.Tk()
        root.geometry("1x1+-50+-50")
        root.overrideredirect(True)
        root.attributes("-topmost", True)
    except Exception:
        root = None
    while True:
        mode, title, reply = _tk_tasks.get()
        if mode is None:
            break
        try:
            if root:
                root.deiconify()
                root.lift()
                root.focus_force()
                if mode == "file":
                    chosen = filedialog.askopenfilename(title=title, parent=root) or ""
                else:
                    chosen = filedialog.askdirectory(title=title, parent=root, mustexist=True) or ""
                reply.put(chosen)
            else:
                reply.put("")
        except Exception:
            if reply is not None:
                reply.put("")
        if root:
            root.withdraw()


def _ensure_tk_worker():
    global _tk_started
    if _tk_started:
        return
    with _tk_init_lock:
        if not _tk_started:
            threading.Thread(target=_tk_worker, daemon=True, name="tk-dialog").start()
            _tk_started = True


def _pick_dialog_serialized(mode: str, title: str) -> str:
    with _pick_lock:
        _ensure_tk_worker()
        reply: queue.Queue = queue.Queue()
        _tk_tasks.put((mode, title, reply))
        try:
            return reply.get(timeout=600)
        except queue.Empty:
            return ""


@app.post("/api/mount-pick")
async def mount_pick(request: Request, mode: str | None = Query(None)):
    """弹出系统文件夹或文件选择框；仅允许本机页面调用。"""
    if not _is_local(request):
        raise HTTPException(403, "只有主机可以选择本机文件或文件夹")
    chosen_mode = mode
    if not chosen_mode:
        body = await _read_body_dict(request)
        chosen_mode = str(body.get("mode", "dir") or "dir")
    chosen_mode = "file" if chosen_mode.strip().lower() == "file" else "dir"
    title = (
        "选择要共享的文件（访客只能查看/下载）"
        if chosen_mode == "file"
        else "选择要共享的文件夹（访客只能浏览/下载）"
    )
    chosen = await asyncio.to_thread(_pick_dialog_serialized, chosen_mode, title)
    return {"path": chosen or None}


def _default_mount_name(p: Path) -> str:
    if p.name:
        base = p.name.lstrip(".")
    elif p.drive:
        drive_letter = p.drive.rstrip(":\\/").upper()
        base = f"{drive_letter}盘" if drive_letter else "共享"
    else:
        base = "共享"
    base = _WIN_ILLEGAL_RE.sub("_", base).strip(". ")
    if not base or base.lower() == SHARES_KEY:
        return "共享文件" if p.is_file() else "共享目录"
    return base


@app.post("/api/mount-add")
async def mount_add(request: Request):
    """主机把本机文件夹或单文件零拷贝挂载进共享区（不复制文件）；仅允许本机页面调用。"""
    if not _is_local(request):
        raise HTTPException(403, "只有主机可以添加本机共享")
    body = await _read_body_dict(request)
    raw_path = str(body.get("path", "") or "").strip().strip('"')
    if not raw_path:
        raise HTTPException(400, "请提供有效的路径")

    p = Path(raw_path).expanduser()
    if not p.exists() or (not p.is_dir() and not p.is_file()):
        raise HTTPException(400, f"不是有效的文件或文件夹: {raw_path}")
    p = p.resolve()

    share_dir = get_share_dir()
    if p == share_dir or p.is_relative_to(share_dir) or share_dir.is_relative_to(p):
        raise HTTPException(400, "不能共享程序自己的接收目录")
    if _is_forbidden_internal_dir(p):
        raise HTTPException(400, "不能共享程序内部数据目录")

    base = _default_mount_name(p)
    is_file = p.is_file()

    with _mounts_lock:
        mounts = _load_mounts()
        for name, mp in mounts.items():
            try:
                if Path(mp).resolve() == p:
                    return {"name": name, "path": str(p), "is_dir": not is_file, "existed": True}
            except OSError:
                continue
        cand, i = base, 2
        while cand in mounts:
            if is_file:
                bp = Path(base)
                cand = f"{bp.stem} ({i}){bp.suffix}"
            else:
                cand = f"{base}({i})"
            i += 1
        mounts[cand] = str(p)
        _save_mounts(mounts)

    _notify_change("files")
    return {"name": cand, "path": str(p), "is_dir": not is_file, "existed": False}


@app.post("/api/mount-remove")
async def mount_remove(request: Request):
    """移除主机的共享项（只解除挂载，不动源文件）；仅允许本机页面调用。"""
    if not _is_local(request):
        raise HTTPException(403, "只有主机可以移除本机共享")
    body = await _read_body_dict(request)
    name = str(body.get("name", "") or "")
    if not name:
        raise HTTPException(400, "缺少共享名称")
    with _mounts_lock:
        mounts = _load_mounts()
        if name not in mounts:
            raise HTTPException(404, "没有这个共享")
        del mounts[name]
        _save_mounts(mounts)
    _notify_change("files")
    return {"ok": True}


@app.post("/api/shutdown")
def shutdown(request: Request):
    """关闭服务进程；仅允许本机页面调用（无控制台窗口时这是唯一的退出入口）。"""
    if not _is_local(request):
        raise HTTPException(403, "只有主机可以关闭服务")
    _trigger_watch_reload()
    _close_all_sse()
    if _uvicorn_server is not None:
        _uvicorn_server.should_exit = True
    return {"ok": True}


# ---------- Windows 系统托盘 ----------

def _copy_to_clipboard(text: str):
    """将文本写入剪贴板（优先 clip.exe，失败时静默忽略）。"""
    if sys.platform == "win32":
        try:
            subprocess.run(
                ["clip"],
                input=text.encode("utf-8"),
                check=False,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
            )
            return
        except OSError:
            pass
    try:
        import tkinter as tk
        r = tk.Tk()
        r.withdraw()
        r.clipboard_clear()
        r.clipboard_append(text)
        r.update()
        r.destroy()
    except Exception:
        pass


def _start_tray():
    """托盘图标：无控制台窗口时的运行指示与快捷入口。"""
    try:
        import pystray
        from PIL import Image

        icon_path = Path(__file__).resolve().parent / "icon.ico"
        img = Image.open(icon_path).convert("RGBA")

        def open_page(icon=None, item=None):
            webbrowser.open(f"http://127.0.0.1:{PORT}")

        def copy_lan_url(icon=None, item=None):
            ip = lan_ips()[0]
            _copy_to_clipboard(f"http://{ip}:{PORT}")

        def open_share_dir(icon=None, item=None):
            try:
                os.startfile(str(get_share_dir()))
            except OSError:
                pass

        def quit_app(icon=None, item=None):
            _trigger_watch_reload()
            _close_all_sse()
            if _uvicorn_server is not None:
                _uvicorn_server.should_exit = True

        icon = pystray.Icon(
            "ShareDock",
            img,
            f"ShareDock 运行中 · :{PORT}",
            menu=pystray.Menu(
                pystray.MenuItem("打开页面", open_page, default=True),
                pystray.MenuItem("复制局域网地址", copy_lan_url),
                pystray.MenuItem("打开接收目录", open_share_dir),
                pystray.Menu.SEPARATOR,
                pystray.MenuItem("退出", quit_app),
            ),
        )
        threading.Thread(target=icon.run, daemon=True).start()
        return icon
    except Exception:
        return None


# ---------- 端口探测与自动顺延 ----------

def _probe_port_status(port: int) -> str:
    """探测端口状态：返回 'sharedock' | 'occupied' | 'free'。"""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as bind_test:
        if hasattr(socket, "SO_EXCLUSIVEADDRUSE"):
            try:
                bind_test.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
            except OSError:
                pass
        try:
            bind_test.bind(("0.0.0.0", port))
            return "free"
        except OSError:
            pass

    conn = None
    try:
        conn = http.client.HTTPConnection("127.0.0.1", port, timeout=1.0)
        conn.request("GET", "/api/health", headers={"Host": f"127.0.0.1:{port}", "Connection": "close"})
        resp = conn.getresponse()
        if resp.status == 200:
            data = json.loads(resp.read(4096).decode("utf-8", errors="replace"))
            if isinstance(data, dict) and data.get("app") == "ShareDock":
                return "sharedock"
    except Exception:
        pass
    finally:
        if conn is not None:
            try:
                conn.close()
            except Exception:
                pass
    return "occupied"


def _select_port(preferred_port: int) -> tuple[int, bool]:
    """选择可用端口或复用已在运行的 ShareDock。返回 (port, reuse_existing)。"""
    status = _probe_port_status(preferred_port)
    if status == "sharedock":
        return preferred_port, True
    if status == "free":
        return preferred_port, False

    end_port = max(preferred_port + 19, 8099)
    for cand in range(preferred_port + 1, end_port + 1):
        st = _probe_port_status(cand)
        if st == "sharedock":
            return cand, True
        if st == "free":
            return cand, False
    raise RuntimeError(f"端口 {preferred_port}..{end_port} 均被占用，无法启动 ShareDock")


if __name__ == "__main__":
    import uvicorn

    _had_no_stderr = sys.stderr is None
    if sys.stdout is None:
        sys.stdout = open(os.devnull, "w", encoding="utf-8")
    if sys.stderr is None:
        sys.stderr = open(os.devnull, "w", encoding="utf-8")
    try:
        sys.stdout.reconfigure(errors="replace")
    except Exception:
        pass

    parser = argparse.ArgumentParser(description="ShareDock LAN file sharing server")
    parser.add_argument("--port", type=int, default=None, help="监听端口（默认 SHAREDOCK_PORT 或 8080）")
    parser.add_argument("--no-browser", action="store_true", help="启动时不自动打开浏览器")
    args, _ = parser.parse_known_args()

    preferred_port = args.port if args.port is not None else PORT
    no_browser = args.no_browser or os.environ.get("SHAREDOCK_NO_BROWSER") == "1"
    no_tray = os.environ.get("SHAREDOCK_NO_TRAY") == "1"

    try:
        chosen_port, reuse_existing = _select_port(preferred_port)
    except RuntimeError as exc:
        print(f"错误: {exc}", file=sys.stderr, flush=True)
        if sys.platform == "win32" and _had_no_stderr:
            try:
                import ctypes
                ctypes.windll.user32.MessageBoxW(0, str(exc), "ShareDock 启动失败", 0x10)
            except Exception:
                pass
        sys.exit(1)

    PORT = chosen_port
    if reuse_existing:
        if not no_browser:
            webbrowser.open(f"http://127.0.0.1:{PORT}")
        sys.exit(0)

    active_share_dir = get_share_dir()
    ips = lan_ips()
    print(f"\n  接收区(可读写): {active_share_dir}\n", flush=True)
    mounts = _load_mounts()
    if mounts:
        print("  共享的本机项(只读):\n", flush=True)
        for name, mp in mounts.items():
            print(f"    {name} → {mp}\n", flush=True)
    print(f"  本机访问: http://127.0.0.1:{PORT}\n", flush=True)
    for ip in ips:
        print(f"  局域网访问: http://{ip}:{PORT}\n", flush=True)

    if not no_browser:
        threading.Timer(1.2, webbrowser.open, args=(f"http://127.0.0.1:{PORT}",)).start()

    _uvicorn_server = uvicorn.Server(
        uvicorn.Config(app, host="0.0.0.0", port=PORT, log_level="warning")
    )
    tray = _start_tray() if (sys.platform == "win32" and not no_tray) else None
    _uvicorn_server.run()
    _close_all_sse()
    if tray is not None:
        try:
            tray.stop()
        except Exception:
            pass
