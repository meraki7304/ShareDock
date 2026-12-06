"""ShareDock Web UI 模板（独立模块，PyInstaller 会随 import 自动打包）。"""

HTML_PAGE = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="sd-csrf" content="__SHAREDOCK_CSRF__">
<title>ShareDock · 局域网文件共享</title>
<link rel="icon" type="image/svg+xml" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Cdefs%3E%3ClinearGradient id='g' x1='0' y1='0' x2='1' y2='1'%3E%3Cstop offset='0%25' stop-color='%232563eb'/%3E%3Cstop offset='100%25' stop-color='%234f46e5'/%3E%3C/linearGradient%3E%3C/defs%3E%3Crect width='32' height='32' rx='9' fill='url(%23g)'/%3E%3Cpath d='M8 19v4a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-4M16 7v12M11.5 11.5L16 7l4.5 4.5' fill='none' stroke='%23fff' stroke-width='2.4' stroke-linecap='round' stroke-linejoin='round'/%3E%3C/svg%3E">
<style>
  :root {
    color-scheme: light;
    --bg: #f5f6f8;
    --bg-accent: radial-gradient(880px 320px at 14% -10%, rgba(37, 99, 235, 0.065), transparent 65%),
                 radial-gradient(720px 300px at 88% -12%, rgba(99, 102, 241, 0.05), transparent 60%);
    --surface: #ffffff;
    --surface-sub: #f8fafc;
    --surface-hover: #f1f5f9;
    --surface-active: rgba(37, 99, 235, 0.07);
    --nav-bg: rgba(255, 255, 255, 0.88);
    --border: rgba(15, 23, 42, 0.085);
    --border-strong: rgba(15, 23, 42, 0.15);
    --text: #0f172a;
    --text-2: #334155;
    --muted: #64748b;
    --accent: #2563eb;
    --accent-hover: #1d4ed8;
    --accent-soft: rgba(37, 99, 235, 0.095);
    --accent-ring: rgba(37, 99, 235, 0.22);
    --ok: #059669;
    --ok-soft: rgba(5, 150, 105, 0.11);
    --warn: #b45309;
    --warn-soft: rgba(217, 119, 6, 0.12);
    --danger: #dc2626;
    --danger-hover: #b91c1c;
    --danger-soft: rgba(220, 38, 38, 0.1);
    --shadow-sm: 0 1px 2px rgba(15, 23, 42, 0.05);
    --shadow-card: 0 1px 2px rgba(15, 23, 42, 0.04), 0 8px 24px -14px rgba(15, 23, 42, 0.08);
    --shadow-menu: 0 10px 30px -6px rgba(15, 23, 42, 0.18), 0 2px 6px rgba(15, 23, 42, 0.06);
    --shadow-float: 0 16px 40px -8px rgba(15, 23, 42, 0.28);
    --radius: 14px;
    --radius-sm: 9px;
    --font: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", sans-serif;
    --mono: ui-monospace, SFMono-Regular, "SF Mono", Menlo, Consolas, monospace;
    --topbar-h: 56px;
    --row-h: 52px;
  }

  [data-theme="dark"] {
    color-scheme: dark;
    --bg: #0b0f17;
    --bg-accent: radial-gradient(880px 320px at 14% -10%, rgba(59, 130, 246, 0.11), transparent 65%),
                 radial-gradient(720px 300px at 88% -12%, rgba(99, 102, 241, 0.09), transparent 60%);
    --surface: #121824;
    --surface-sub: #171f2f;
    --surface-hover: rgba(255, 255, 255, 0.055);
    --surface-active: rgba(59, 130, 246, 0.14);
    --nav-bg: rgba(11, 15, 23, 0.88);
    --border: rgba(255, 255, 255, 0.09);
    --border-strong: rgba(255, 255, 255, 0.16);
    --text: #f1f5f9;
    --text-2: #cbd5e1;
    --muted: #8b9bb4;
    --accent: #3b82f6;
    --accent-hover: #60a5fa;
    --accent-soft: rgba(59, 130, 246, 0.16);
    --accent-ring: rgba(59, 130, 246, 0.34);
    --ok: #34d399;
    --ok-soft: rgba(16, 185, 129, 0.16);
    --warn: #fbbf24;
    --warn-soft: rgba(245, 158, 11, 0.15);
    --danger: #f87171;
    --danger-hover: #ef4444;
    --danger-soft: rgba(248, 113, 113, 0.15);
    --shadow-sm: 0 1px 2px rgba(0, 0, 0, 0.25);
    --shadow-card: 0 1px 2px rgba(0, 0, 0, 0.35), 0 12px 32px -16px rgba(0, 0, 0, 0.55);
    --shadow-menu: 0 14px 36px -6px rgba(0, 0, 0, 0.6), 0 2px 8px rgba(0, 0, 0, 0.35);
    --shadow-float: 0 18px 44px -8px rgba(0, 0, 0, 0.7);
  }

  * { box-sizing: border-box; }
  html, body { margin: 0; padding: 0; }
  body {
    font-family: var(--font);
    background-color: var(--bg);
    background-image: var(--bg-accent);
    background-attachment: fixed;
    color: var(--text);
    min-height: 100vh;
    -webkit-font-smoothing: antialiased;
    line-height: 1.45;
  }
  svg { display: block; flex: none; }
  button, input, select, textarea { font-family: inherit; }
  [hidden] { display: none !important; }

  /* ---------- 通用按钮 ---------- */
  .btn {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    gap: 6px;
    height: 36px;
    padding: 0 12px;
    border-radius: var(--radius-sm);
    border: 1px solid var(--border);
    background: var(--surface);
    color: var(--text);
    font-size: 13.5px;
    font-weight: 500;
    cursor: pointer;
    white-space: nowrap;
    text-decoration: none;
    transition: background .14s, border-color .14s, color .14s, transform .1s, box-shadow .14s;
    user-select: none;
  }
  .btn:hover:not(:disabled) { background: var(--surface-hover); border-color: var(--border-strong); }
  .btn:active:not(:disabled) { transform: scale(0.98); }
  .btn:focus-visible { outline: none; box-shadow: 0 0 0 3px var(--accent-ring); }
  .btn:disabled { opacity: 0.5; cursor: not-allowed; }

  .btn-primary {
    background: var(--accent);
    border-color: transparent;
    color: #fff;
    box-shadow: 0 1px 2px rgba(37, 99, 235, 0.25);
  }
  .btn-primary:hover:not(:disabled) { background: var(--accent-hover); border-color: transparent; color: #fff; }

  .btn-danger {
    background: var(--danger);
    border-color: transparent;
    color: #fff;
  }
  .btn-danger:hover:not(:disabled) { background: var(--danger-hover); border-color: transparent; color: #fff; }

  .btn-ghost {
    background: transparent;
    border-color: transparent;
    color: var(--text-2);
  }
  .btn-ghost:hover:not(:disabled) { background: var(--surface-hover); color: var(--text); border-color: transparent; }

  .btn-danger-ghost {
    background: transparent;
    border-color: transparent;
    color: var(--muted);
  }
  .btn-danger-ghost:hover:not(:disabled) { background: var(--danger-soft); color: var(--danger); border-color: transparent; }

  .btn-sm { height: 32px; padding: 0 10px; font-size: 12.5px; border-radius: 8px; }
  .btn-icon { width: 34px; height: 34px; padding: 0; }

  .pill {
    display: inline-flex;
    align-items: center;
    gap: 5px;
    height: 22px;
    padding: 0 8px;
    border-radius: 999px;
    font-size: 11.5px;
    font-weight: 550;
    white-space: nowrap;
    flex: none;
  }
  .pill-ok { background: var(--ok-soft); color: var(--ok); }
  .pill-warn { background: var(--warn-soft); color: var(--warn); }
  .pill-accent { background: var(--accent-soft); color: var(--accent); }
  .pill-neutral { background: var(--surface-hover); color: var(--muted); }

  /* ---------- 区块 1：极简顶栏 (56px) ---------- */
  header.topbar {
    position: sticky;
    top: 0;
    z-index: 25;
    height: var(--topbar-h);
    background: var(--nav-bg);
    backdrop-filter: blur(14px);
    -webkit-backdrop-filter: blur(14px);
    border-bottom: 1px solid var(--border);
  }
  .topbar-inner {
    max-width: 1120px;
    height: 100%;
    margin: 0 auto;
    padding: 0 18px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
  }
  .brand-group {
    display: flex;
    align-items: center;
    gap: 10px;
    min-width: 0;
    flex: 1 1 auto;
  }
  .brand {
    display: inline-flex;
    align-items: center;
    gap: 9px;
    text-decoration: none;
    color: var(--text);
    flex: none;
  }
  .brand-mark {
    width: 30px;
    height: 30px;
    border-radius: 9px;
    background: linear-gradient(145deg, #2563eb, #4f46e5);
    color: #fff;
    display: grid;
    place-items: center;
    box-shadow: 0 3px 10px -2px rgba(37, 99, 235, 0.42);
    flex: none;
  }
  .brand-title {
    font-size: 15.5px;
    font-weight: 700;
    letter-spacing: -0.02em;
  }
  .status-chip {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    font-size: 12px;
    color: var(--muted);
    padding: 3px 9px;
    border-radius: 999px;
    background: var(--surface-sub);
    border: 1px solid var(--border);
    min-width: 0;
    max-width: 180px;
  }
  .status-chip span.status-txt {
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
  }
  .live-dot {
    width: 6.5px;
    height: 6.5px;
    border-radius: 50%;
    background: var(--ok);
    box-shadow: 0 0 0 2.5px var(--ok-soft);
    flex: none;
  }

  /* 连接胶囊（主机可见） */
  .lan-capsule {
    display: inline-flex;
    align-items: center;
    height: 34px;
    padding: 2px 3px 2px 11px;
    border-radius: 999px;
    background: var(--surface-sub);
    border: 1px solid var(--border);
    gap: 2px;
    flex: none;
  }
  .lan-addr-btn {
    border: 0;
    background: transparent;
    color: var(--accent);
    font-family: var(--mono);
    font-size: 12.5px;
    font-weight: 600;
    padding: 0 6px 0 0;
    cursor: pointer;
    white-space: nowrap;
    max-width: 185px;
    overflow: hidden;
    text-overflow: ellipsis;
  }
  .lan-addr-btn:hover { color: var(--accent-hover); }
  .capsule-icon-btn {
    width: 28px;
    height: 28px;
    border: 0;
    border-radius: 999px;
    background: transparent;
    color: var(--text-2);
    display: grid;
    place-items: center;
    cursor: pointer;
    transition: background .12s, color .12s;
  }
  .capsule-icon-btn:hover { background: var(--surface-hover); color: var(--accent); }

  .top-actions {
    display: flex;
    align-items: center;
    gap: 5px;
    flex: none;
  }
  .top-icon-btn {
    position: relative;
    height: 34px;
    padding: 0 10px;
    border-radius: 9px;
    border: 1px solid transparent;
    background: transparent;
    color: var(--text-2);
    display: inline-flex;
    align-items: center;
    justify-content: center;
    gap: 6px;
    font-size: 13px;
    font-weight: 500;
    cursor: pointer;
    transition: background .13s, color .13s;
  }
  .top-icon-btn:hover { background: var(--surface-hover); color: var(--text); }
  .top-icon-btn.icon-only { width: 34px; padding: 0; }
  .top-icon-btn.danger:hover { background: var(--danger-soft); color: var(--danger); }

  .badge-count {
    min-width: 17px;
    height: 17px;
    padding: 0 5px;
    border-radius: 999px;
    background: var(--accent-soft);
    color: var(--accent);
    font-size: 11px;
    font-weight: 650;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    font-variant-numeric: tabular-nums;
  }
  .badge-count.unread {
    background: var(--accent);
    color: #fff;
  }

  /* ---------- 主容器 ---------- */
  main.app-main {
    max-width: 1120px;
    margin: 12px auto 0;
    padding: 0 18px 96px;
    display: flex;
    flex-direction: column;
    gap: 10px;
  }
  .card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    box-shadow: var(--shadow-card);
  }

  /* ---------- 上传/保存进度条 ---------- */
  #progress {
    padding: 12px 16px;
  }
  .prog-top {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
    margin-bottom: 7px;
  }
  .prog-label {
    font-size: 13px;
    font-weight: 550;
    color: var(--text);
    min-width: 0;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
  }
  .prog-meta {
    font-family: var(--mono);
    font-size: 12px;
    color: var(--muted);
    white-space: nowrap;
    display: flex;
    align-items: center;
    gap: 8px;
    flex: none;
  }
  .prog-track {
    height: 6px;
    background: var(--surface-hover);
    border-radius: 999px;
    overflow: hidden;
  }
  .prog-fill {
    height: 100%;
    width: 0%;
    border-radius: 999px;
    background: linear-gradient(90deg, var(--accent), #6366f1);
    transition: width .14s ease;
  }

  /* ---------- 区块 2：单行主操作栏（紧贴文件区顶部） ---------- */
  .explorer { overflow: visible; }
  .action-bar {
    padding: 9px 16px;
    min-height: 52px;
    border-bottom: 1px solid var(--border);
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
    border-radius: var(--radius) var(--radius) 0 0;
    background: var(--surface);
  }
  .action-left {
    display: flex;
    align-items: center;
    gap: 8px;
    min-width: 0;
    flex: 1 1 auto;
  }
  .action-search-row, .action-primary-row {
    display: flex;
    align-items: center;
    gap: 8px;
    flex: none;
  }
  .crumb-bar {
    display: flex;
    align-items: center;
    gap: 2px;
    min-width: 0;
    overflow-x: auto;
    scrollbar-width: none;
  }
  .crumb-bar::-webkit-scrollbar { display: none; }
  .crumb-link {
    display: inline-flex;
    align-items: center;
    gap: 5px;
    padding: 4px 7px;
    border-radius: 7px;
    font-size: 14px;
    font-weight: 500;
    color: var(--text-2);
    text-decoration: none;
    white-space: nowrap;
    transition: background .12s, color .12s;
  }
  .crumb-link:hover { background: var(--surface-hover); color: var(--text); }
  .crumb-link.current { color: var(--text); font-weight: 650; pointer-events: none; }
  .crumb-sep { color: var(--muted); opacity: 0.5; flex: none; }
  .item-summary {
    font-size: 12px;
    color: var(--muted);
    white-space: nowrap;
    font-variant-numeric: tabular-nums;
    flex: none;
  }

  .action-right {
    display: flex;
    align-items: center;
    gap: 8px;
    flex: none;
  }

  /* 紧凑搜索框 + 递归开关 */
  .search-group {
    display: inline-flex;
    align-items: center;
    height: 36px;
    background: var(--surface-sub);
    border: 1px solid var(--border);
    border-radius: var(--radius-sm);
    padding: 0 4px 0 10px;
    gap: 4px;
    width: 256px;
    transition: border-color .14s, box-shadow .14s, background .14s;
  }
  .search-group:focus-within {
    border-color: var(--accent);
    background: var(--surface);
    box-shadow: 0 0 0 3px var(--accent-ring);
  }
  .search-group .s-icon { color: var(--muted); flex: none; }
  .search-input {
    border: 0;
    background: transparent;
    color: var(--text);
    font-size: 13px;
    outline: none;
    width: 0;
    min-width: 0;
    flex: 1;
    height: 100%;
    padding: 0 4px;
  }
  .search-input::placeholder { color: var(--muted); }
  .search-input::-webkit-search-cancel-button { -webkit-appearance: none; }
  .search-kbd {
    font-family: var(--mono);
    font-size: 11px;
    color: var(--muted);
    border: 1px solid var(--border);
    background: var(--surface);
    border-radius: 5px;
    padding: 0 5px;
    line-height: 18px;
    flex: none;
    pointer-events: none;
  }
  .search-clear {
    width: 22px;
    height: 22px;
    border: 0;
    border-radius: 6px;
    background: transparent;
    color: var(--muted);
    cursor: pointer;
    display: grid;
    place-items: center;
    flex: none;
  }
  .search-clear:hover { background: var(--surface-hover); color: var(--text); }
  .scope-btn {
    height: 26px;
    padding: 0 7px;
    border-radius: 6px;
    border: 1px solid transparent;
    background: transparent;
    color: var(--muted);
    font-size: 11.5px;
    font-weight: 550;
    cursor: pointer;
    white-space: nowrap;
    flex: none;
    transition: background .12s, color .12s, border-color .12s;
  }
  .scope-btn:hover { background: var(--surface-hover); color: var(--text); }
  .scope-btn.active {
    background: var(--accent-soft);
    color: var(--accent);
    border-color: rgba(37, 99, 235, 0.22);
  }

  /* 视图切换 */
  .view-toggle {
    display: inline-flex;
    align-items: center;
    height: 36px;
    padding: 3px;
    border-radius: var(--radius-sm);
    background: var(--surface-sub);
    border: 1px solid var(--border);
    gap: 2px;
    flex: none;
  }
  .view-btn {
    width: 28px;
    height: 28px;
    border: 0;
    border-radius: 6px;
    background: transparent;
    color: var(--muted);
    display: grid;
    place-items: center;
    cursor: pointer;
    transition: background .12s, color .12s, box-shadow .12s;
  }
  .view-btn:hover { color: var(--text); }
  .view-btn.active {
    background: var(--surface);
    color: var(--accent);
    box-shadow: var(--shadow-sm);
  }

  /* 唯一蓝色主按钮：上传 + ▾ 合并下拉 */
  .split-btn {
    position: relative;
    display: inline-flex;
    align-items: stretch;
    height: 36px;
    border-radius: var(--radius-sm);
    box-shadow: 0 1px 3px rgba(37, 99, 235, 0.28);
    flex: none;
  }
  .split-main {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 0 12px 0 13px;
    border: 0;
    border-radius: var(--radius-sm) 0 0 var(--radius-sm);
    background: var(--accent);
    color: #fff;
    font-size: 13.5px;
    font-weight: 550;
    cursor: pointer;
    white-space: nowrap;
    transition: background .13s;
  }
  .split-main:hover { background: var(--accent-hover); }
  .split-caret {
    width: 29px;
    border: 0;
    border-left: 1px solid rgba(255, 255, 255, 0.22);
    border-radius: 0 var(--radius-sm) var(--radius-sm) 0;
    background: var(--accent);
    color: #fff;
    display: grid;
    place-items: center;
    cursor: pointer;
    transition: background .13s;
  }
  .split-caret:hover { background: var(--accent-hover); }

  .mobile-sel-btn { display: none; }
  .share-actions { display: inline-flex; align-items: center; gap: 6px; flex: none; }

  /* 内联新建文件夹条 */
  .mkdir-bar {
    padding: 10px 16px;
    background: var(--accent-soft);
    border-bottom: 1px solid var(--border);
    display: flex;
    align-items: center;
    gap: 8px;
    flex-wrap: wrap;
  }
  .mkdir-input {
    flex: 1;
    min-width: 170px;
    max-width: 340px;
    height: 34px;
    padding: 0 11px;
    border-radius: 8px;
    border: 1px solid var(--accent);
    background: var(--surface);
    color: var(--text);
    font-size: 13.5px;
    outline: none;
    box-shadow: 0 0 0 3px var(--accent-ring);
  }

  /* 搜索结果条 */
  .search-banner {
    padding: 8px 16px;
    background: var(--accent-soft);
    border-bottom: 1px solid var(--border);
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
    font-size: 12.5px;
    color: var(--accent);
  }
  .search-banner button {
    border: 0;
    background: transparent;
    color: var(--accent);
    font-weight: 600;
    font-size: 12.5px;
    cursor: pointer;
    padding: 2px 6px;
    border-radius: 6px;
  }
  .search-banner button:hover { background: rgba(37, 99, 235, 0.12); }

  /* 分类快捷芯片（按需显示：>=10 项且 >=2 分类） */
  .filter-bar {
    padding: 6px 16px;
    border-bottom: 1px solid var(--border);
    display: flex;
    align-items: center;
    gap: 6px;
    overflow-x: auto;
    scrollbar-width: none;
    flex-wrap: nowrap;
  }
  .filter-bar::-webkit-scrollbar { display: none; }
  .chip {
    height: 27px;
    padding: 0 10px;
    border-radius: 999px;
    border: 1px solid transparent;
    background: transparent;
    color: var(--muted);
    font-size: 12.5px;
    font-weight: 500;
    cursor: pointer;
    display: inline-flex;
    align-items: center;
    gap: 5px;
    white-space: nowrap;
    flex: none;
    transition: background .12s, color .12s, border-color .12s;
  }
  .chip:hover { background: var(--surface-hover); color: var(--text); }
  .chip.active { background: var(--accent-soft); color: var(--accent); border-color: rgba(37, 99, 235, 0.22); }
  .chip .cnt { font-size: 11px; opacity: 0.78; font-variant-numeric: tabular-nums; }

  /* 延迟加载条 */
  .loading-bar {
    height: 2.5px;
    background: var(--accent-soft);
    overflow: hidden;
    position: relative;
  }
  .loading-bar::after {
    content: "";
    position: absolute;
    inset: 0;
    width: 38%;
    background: var(--accent);
    border-radius: 999px;
    animation: slideLoad 1s ease-in-out infinite;
  }
  @keyframes slideLoad {
    0% { transform: translateX(-110%); }
    100% { transform: translateX(300%); }
  }

  /* ---------- 区块 3：文件工作区（列表 + 网格） ---------- */
  .listwrap { border-radius: 0 0 var(--radius) var(--radius); overflow: clip; }
  .lhead {
    display: flex;
    align-items: center;
    padding: 0 16px;
    height: 36px;
    border-bottom: 1px solid var(--border);
    font-size: 12px;
    font-weight: 600;
    color: var(--muted);
    user-select: none;
    position: sticky;
    top: var(--topbar-h);
    z-index: 10;
    background: var(--surface-sub);
  }
  .sortable {
    cursor: pointer;
    display: inline-flex;
    align-items: center;
    gap: 4px;
    transition: color .12s;
  }
  .sortable:hover, .sortable.active { color: var(--accent); }

  /* 分组标题（本机共享 · 仅下载 / 互传文件） */
  .group-head {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 0 16px;
    height: 34px;
    background: var(--surface-sub);
    border-bottom: 1px solid var(--border);
    font-size: 11.5px;
    font-weight: 650;
    color: var(--muted);
    letter-spacing: 0.01em;
  }
  .group-head-left { display: inline-flex; align-items: center; gap: 6px; }
  .group-head .g-cnt { font-weight: 500; opacity: 0.8; font-variant-numeric: tabular-nums; }

  .lrow {
    display: flex;
    align-items: center;
    padding: 0 16px;
    height: var(--row-h);
    border-bottom: 1px solid var(--border);
    transition: background .1s;
  }
  .lrow:last-child { border-bottom: 0; }
  .lrow:hover { background: var(--surface-hover); }
  .lrow.selected { background: var(--surface-active); }
  .lrow.offline { opacity: 0.68; }

  .c-sel {
    width: 36px;
    flex: none;
    display: flex;
    align-items: center;
    justify-content: flex-start;
  }
  .sel-hit {
    width: 32px;
    height: 36px;
    display: grid;
    place-items: center;
    cursor: pointer;
    margin-left: -6px;
    border-radius: 8px;
  }
  .selbox {
    width: 17px;
    height: 17px;
    cursor: pointer;
    accent-color: var(--accent);
    margin: 0;
  }
  .mobile-check {
    display: none;
    width: 22px;
    height: 22px;
    border-radius: 50%;
    border: 2px solid var(--border-strong);
    align-items: center;
    justify-content: center;
    flex: none;
    transition: background .12s, border-color .12s;
  }
  .lrow.selected .mobile-check, .gcard.selected .mobile-check {
    background: var(--accent);
    border-color: var(--accent);
    color: #fff;
  }

  .c-name {
    flex: 1;
    min-width: 0;
    height: 100%;
    padding-right: 10px;
    display: flex;
    align-items: center;
    gap: 11px;
    cursor: pointer;
  }
  .c-size {
    width: 96px;
    flex: none;
    text-align: right;
    padding-right: 14px;
    font-family: var(--mono);
    font-size: 12.5px;
    color: var(--muted);
    font-variant-numeric: tabular-nums;
    white-space: nowrap;
  }
  .c-time {
    width: 118px;
    flex: none;
    text-align: right;
    padding-right: 14px;
    font-size: 12.5px;
    color: var(--muted);
    font-variant-numeric: tabular-nums;
    white-space: nowrap;
  }
  .c-ops {
    width: 122px;
    flex: none;
    display: flex;
    align-items: center;
    justify-content: flex-end;
    gap: 4px;
    white-space: nowrap;
  }
  .lhead .c-size, .lhead .c-time, .lhead .c-ops { justify-content: flex-end; font-family: var(--font); }

  /* 图标与缩略图 */
  .f-icon {
    width: 34px;
    height: 34px;
    border-radius: 9px;
    display: grid;
    place-items: center;
    flex: none;
    overflow: hidden;
  }
  .f-thumb {
    width: 34px;
    height: 34px;
    border-radius: 9px;
    object-fit: cover;
    flex: none;
    background: var(--surface-sub);
    border: 1px solid var(--border);
  }
  .f-thumb-svg { object-fit: contain; padding: 3px; background: #fff; }

  .fi-dir { background: rgba(59, 130, 246, 0.12); color: #2563eb; }
  .fi-mount { background: rgba(99, 102, 241, 0.13); color: #4f46e5; }
  .fi-offline { background: var(--surface-hover); color: var(--muted); }
  .fi-img { background: rgba(236, 72, 153, 0.11); color: #db2777; }
  .fi-video { background: rgba(139, 92, 246, 0.12); color: #7c3aed; }
  .fi-audio { background: rgba(20, 184, 166, 0.12); color: #0d9488; }
  .fi-pdf { background: rgba(239, 68, 68, 0.11); color: #dc2626; }
  .fi-text { background: rgba(14, 165, 233, 0.12); color: #0284c7; }
  .fi-archive { background: rgba(245, 158, 11, 0.13); color: #d97706; }
  .fi-other { background: rgba(100, 116, 139, 0.11); color: #64748b; }
  [data-theme="dark"] .fi-dir { color: #60a5fa; }
  [data-theme="dark"] .fi-mount { color: #818cf8; }
  [data-theme="dark"] .fi-img { color: #f472b6; }
  [data-theme="dark"] .fi-video { color: #a78bfa; }
  [data-theme="dark"] .fi-audio { color: #2dd4bf; }
  [data-theme="dark"] .fi-pdf { color: #f87171; }
  [data-theme="dark"] .fi-text { color: #38bdf8; }
  [data-theme="dark"] .fi-archive { color: #fbbf24; }
  [data-theme="dark"] .fi-other { color: #94a3b8; }

  .name-box {
    min-width: 0;
    flex: 1;
    display: flex;
    flex-direction: column;
    justify-content: center;
  }
  .name-line {
    display: flex;
    align-items: center;
    gap: 6px;
    min-width: 0;
  }
  .name-link {
    color: var(--text);
    text-decoration: none;
    font-size: 14px;
    font-weight: 500;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
  }
  .c-name:hover .name-link { color: var(--accent); }
  .lrow.offline .c-name:hover .name-link { color: var(--muted); }
  .sub-meta {
    display: none;
    font-size: 12px;
    color: var(--muted);
    font-variant-numeric: tabular-nums;
    margin-top: 1px;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }
  .sub-meta.always-show { display: block; font-size: 11.5px; }

  /* 行右侧极简 2 控件：下载 + ⋯ */
  .row-btn {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    gap: 4px;
    height: 32px;
    padding: 0 9px;
    border-radius: 8px;
    border: 1px solid transparent;
    background: transparent;
    color: var(--text-2);
    font-size: 12.5px;
    font-weight: 500;
    text-decoration: none;
    cursor: pointer;
    transition: background .12s, color .12s, border-color .12s;
    flex: none;
  }
  .row-btn:hover { background: var(--surface); border-color: var(--border); color: var(--accent); }
  .row-btn.more-btn { width: 32px; padding: 0; }
  .row-btn.remove-offline { color: var(--muted); border-color: var(--border); }
  .row-btn.remove-offline:hover { color: var(--danger); background: var(--danger-soft); border-color: transparent; }

  /* 内联重命名 */
  .rename-wrap {
    display: flex;
    align-items: center;
    gap: 6px;
    width: 100%;
    max-width: 420px;
  }
  .rename-input {
    flex: 1;
    min-width: 110px;
    height: 32px;
    border: 1px solid var(--accent);
    border-radius: 7px;
    padding: 0 9px;
    font-size: 13.5px;
    background: var(--surface);
    color: var(--text);
    outline: none;
    box-shadow: 0 0 0 3px var(--accent-ring);
  }

  /* ---------- 网格缩略图视图 ---------- */
  .grid-section {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(172px, 1fr));
    gap: 12px;
    padding: 14px 16px;
  }
  .gcard {
    position: relative;
    display: flex;
    flex-direction: column;
    border-radius: 12px;
    border: 1px solid var(--border);
    background: var(--surface);
    overflow: hidden;
    transition: border-color .14s, box-shadow .14s, transform .12s, background .14s;
    cursor: pointer;
  }
  .gcard:hover { border-color: var(--border-strong); box-shadow: var(--shadow-sm); }
  .gcard.selected { border-color: var(--accent); background: var(--surface-active); box-shadow: 0 0 0 1px var(--accent); }
  .gcard.offline { opacity: 0.7; }

  .g-stage {
    position: relative;
    height: 118px;
    background: var(--surface-sub);
    display: grid;
    place-items: center;
    overflow: hidden;
    border-bottom: 1px solid var(--border);
  }
  .g-thumb {
    width: 100%;
    height: 100%;
    object-fit: cover;
    display: block;
  }
  .g-thumb-svg { object-fit: contain; padding: 14px; background: #fff; }
  .g-icon-lg {
    width: 48px;
    height: 48px;
    border-radius: 13px;
    display: grid;
    place-items: center;
  }
  .g-icon-lg svg { width: 24px; height: 24px; }
  .g-ext-tag {
    position: absolute;
    bottom: 7px;
    right: 8px;
    padding: 1px 6px;
    border-radius: 5px;
    background: var(--surface);
    border: 1px solid var(--border);
    font-family: var(--mono);
    font-size: 10.5px;
    font-weight: 600;
    color: var(--muted);
    text-transform: uppercase;
  }
  .g-sel-wrap {
    position: absolute;
    top: 7px;
    left: 7px;
    width: 28px;
    height: 28px;
    border-radius: 7px;
    background: rgba(255, 255, 255, 0.88);
    display: grid;
    place-items: center;
    opacity: 0;
    transition: opacity .12s;
    box-shadow: 0 1px 4px rgba(0, 0, 0, 0.14);
  }
  [data-theme="dark"] .g-sel-wrap { background: rgba(15, 23, 42, 0.85); }
  .gcard:hover .g-sel-wrap, .gcard.selected .g-sel-wrap { opacity: 1; }
  .g-more-btn {
    position: absolute;
    top: 7px;
    right: 7px;
    width: 30px;
    height: 30px;
    border: 0;
    border-radius: 8px;
    background: rgba(255, 255, 255, 0.88);
    color: var(--text);
    display: grid;
    place-items: center;
    cursor: pointer;
    box-shadow: 0 1px 4px rgba(0, 0, 0, 0.14);
    transition: background .12s, color .12s;
  }
  [data-theme="dark"] .g-more-btn { background: rgba(15, 23, 42, 0.86); color: var(--text); }
  .g-more-btn:hover { color: var(--accent); }

  .g-foot {
    padding: 9px 10px;
    display: flex;
    flex-direction: column;
    gap: 3px;
  }
  .g-name {
    font-size: 13px;
    font-weight: 550;
    color: var(--text);
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
  }
  .g-meta-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 6px;
    min-height: 24px;
  }
  .g-meta {
    font-size: 11.5px;
    color: var(--muted);
    font-variant-numeric: tabular-nums;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
  }
  .g-dl-btn {
    width: 26px;
    height: 26px;
    border: 0;
    padding: 0;
    background: transparent;
    border-radius: 7px;
    color: var(--text-2);
    display: grid;
    place-items: center;
    text-decoration: none;
    cursor: pointer;
    flex: none;
  }
  .g-dl-btn:hover { background: var(--surface-hover); color: var(--accent); }

  /* ---------- 空状态引导卡（仅空目录可见） ---------- */
  .emptybox {
    padding: 54px 22px 60px;
    text-align: center;
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 10px;
  }
  .empty-card {
    width: min(100%, 460px);
    padding: 32px 24px;
    border-radius: 16px;
    border: 1.5px dashed var(--border-strong);
    background: var(--surface-sub);
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 10px;
  }
  .empty-icon {
    width: 52px;
    height: 52px;
    border-radius: 15px;
    background: var(--surface);
    border: 1px solid var(--border);
    color: var(--accent);
    display: grid;
    place-items: center;
    margin-bottom: 2px;
  }
  .empty-title { font-size: 15.5px; font-weight: 650; color: var(--text); margin: 0; }
  .empty-desc { font-size: 13px; color: var(--muted); margin: 0; max-width: 360px; }
  .empty-actions { display: flex; gap: 8px; flex-wrap: wrap; justify-content: center; margin-top: 8px; }
  .empty-mobile-hint { display: none; }

  /* ---------- 悬浮下拉菜单 & 移动端 Bottom Sheet ---------- */
  .popover-back {
    position: fixed;
    inset: 0;
    z-index: 40;
    background: transparent;
  }
  .popover-menu {
    position: fixed;
    z-index: 41;
    min-width: 224px;
    max-width: min(92vw, 310px);
    padding: 6px;
    border-radius: 12px;
    background: var(--surface);
    border: 1px solid var(--border-strong);
    box-shadow: var(--shadow-menu);
    display: flex;
    flex-direction: column;
    gap: 2px;
    animation: popIn .12s ease-out;
  }
  .sheet-head { display: none; }
  .sheet-handle { display: none; }
  .menu-item {
    width: 100%;
    border: 0;
    background: transparent;
    color: var(--text);
    padding: 8px 10px;
    border-radius: 8px;
    display: flex;
    align-items: center;
    gap: 10px;
    text-align: left;
    cursor: pointer;
    text-decoration: none;
    transition: background .1s, color .1s;
  }
  .menu-item:hover { background: var(--surface-hover); }
  .menu-item.danger { color: var(--danger); }
  .menu-item.danger:hover { background: var(--danger-soft); }
  .menu-item-ico {
    width: 20px;
    height: 20px;
    display: grid;
    place-items: center;
    color: var(--muted);
    flex: none;
  }
  .menu-item.danger .menu-item-ico { color: var(--danger); }
  .menu-item-txt { min-width: 0; flex: 1; display: flex; flex-direction: column; }
  .menu-item-title { font-size: 13.5px; font-weight: 500; line-height: 1.3; }
  .menu-item-sub { font-size: 11.5px; color: var(--muted); line-height: 1.3; margin-top: 1px; }
  .menu-sep { height: 1px; background: var(--border); margin: 4px 6px; }

  /* ---------- 底部批量操作栏 ---------- */
  #batchbar {
    position: fixed;
    bottom: max(18px, env(safe-area-inset-bottom));
    left: 50%;
    transform: translateX(-50%);
    display: flex;
    align-items: center;
    gap: 8px;
    background: #0f172a;
    color: #f8fafc;
    padding: 8px 10px 8px 14px;
    border-radius: 14px;
    border: 1px solid rgba(255, 255, 255, 0.14);
    box-shadow: var(--shadow-float);
    z-index: 32;
    max-width: calc(100vw - 24px);
    animation: riseIn .16s ease-out;
  }
  [data-theme="dark"] #batchbar { background: #1e293b; }
  @keyframes riseIn {
    from { opacity: 0; transform: translateX(-50%) translateY(10px); }
    to { opacity: 1; transform: translateX(-50%) translateY(0); }
  }
  #batchInfo { font-size: 13px; font-weight: 600; white-space: nowrap; }
  #batchbar .btn { height: 32px; font-size: 12.5px; padding: 0 11px; }
  #batchbar .btn-ghost { color: #cbd5e1; }
  #batchbar .btn-ghost:hover { background: rgba(255, 255, 255, 0.1); color: #fff; }
  #batchbar .btn-dark-sec {
    background: rgba(255, 255, 255, 0.1);
    border-color: rgba(255, 255, 255, 0.18);
    color: #f1f5f9;
  }
  #batchbar .btn-dark-sec:hover { background: rgba(255, 255, 255, 0.18); color: #fff; }
  #batchbar .btn-danger-dark {
    background: rgba(239, 68, 68, 0.2);
    border-color: rgba(239, 68, 68, 0.35);
    color: #fca5a5;
  }
  #batchbar .btn-danger-dark:hover { background: rgba(239, 68, 68, 0.34); color: #fff; }

  /* ---------- Toast（支持撤销 / 操作按钮） ---------- */
  #toast {
    position: fixed;
    bottom: max(76px, calc(env(safe-area-inset-bottom) + 64px));
    left: 50%;
    transform: translateX(-50%) translateY(10px);
    background: #0f172a;
    color: #fff;
    padding: 10px 14px 10px 16px;
    border-radius: 12px;
    opacity: 0;
    transition: opacity .18s, transform .18s;
    pointer-events: none;
    max-width: min(92vw, 480px);
    font-size: 13.5px;
    font-weight: 500;
    box-shadow: var(--shadow-float);
    z-index: 70;
    display: inline-flex;
    align-items: center;
    gap: 12px;
  }
  #toast.show { opacity: 1; transform: translateX(-50%) translateY(0); pointer-events: auto; }
  #toast.error { background: var(--danger); }
  #toast.ok { background: #047857; }
  .toast-act-btn {
    border: 0;
    border-radius: 7px;
    padding: 4px 10px;
    background: rgba(255, 255, 255, 0.2);
    color: #fff;
    font-size: 12.5px;
    font-weight: 650;
    cursor: pointer;
    white-space: nowrap;
    flex: none;
  }
  .toast-act-btn:hover { background: rgba(255, 255, 255, 0.3); }

  /* ---------- 全屏拖拽遮罩 ---------- */
  #dropOverlay {
    position: fixed;
    inset: 0;
    z-index: 60;
    background: rgba(15, 23, 42, 0.48);
    backdrop-filter: blur(6px);
    display: grid;
    place-items: center;
    padding: 24px;
  }
  .drop-overlay-box {
    background: var(--surface);
    border: 2px dashed var(--accent);
    border-radius: 20px;
    padding: 36px 50px;
    text-align: center;
    box-shadow: var(--shadow-float);
    color: var(--text);
  }
  .drop-overlay-box .d-ico {
    width: 54px; height: 54px; margin: 0 auto 12px; border-radius: 15px;
    background: var(--accent-soft); color: var(--accent);
    display: grid; place-items: center;
  }
  .drop-overlay-box h3 { margin: 0 0 6px; font-size: 17px; }
  .drop-overlay-box p { margin: 0; font-size: 13px; color: var(--muted); }

  /* ---------- 通用弹窗 ---------- */
  .modal { position: fixed; inset: 0; z-index: 50; display: grid; place-items: center; padding: 18px; }
  .modal-back { position: absolute; inset: 0; background: rgba(15, 23, 42, 0.62); backdrop-filter: blur(5px); }
  .modal-box {
    position: relative;
    z-index: 1;
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 16px;
    width: min(94vw, 960px);
    max-height: 90vh;
    display: flex;
    flex-direction: column;
    overflow: hidden;
    box-shadow: var(--shadow-float);
    animation: popIn .15s ease-out;
  }
  .modal-box.sm-box { width: min(92vw, 410px); }
  .modal-box.md-box { width: min(94vw, 480px); }
  @keyframes popIn {
    from { opacity: 0; transform: scale(0.97); }
    to { opacity: 1; transform: scale(1); }
  }
  .modal-head {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
    padding: 12px 16px;
    border-bottom: 1px solid var(--border);
    background: var(--surface-sub);
  }
  .modal-title-wrap { min-width: 0; flex: 1; }
  .modal-title {
    font-size: 14.5px;
    font-weight: 650;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
  }
  .modal-meta { font-size: 12px; color: var(--muted); margin-top: 2px; font-variant-numeric: tabular-nums; }
  .modal-actions { display: flex; align-items: center; gap: 6px; flex: none; }
  .modal-body {
    position: relative;
    overflow: auto;
    padding: 16px;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    min-height: 240px;
    background: var(--bg);
    flex: 1;
  }
  .modal-body img {
    max-width: 100%;
    max-height: 70vh;
    object-fit: contain;
    border-radius: 8px;
    cursor: zoom-in;
  }
  .modal-body img.zoomed { max-width: none; max-height: none; cursor: zoom-out; }
  .modal-body video { max-width: 100%; max-height: 70vh; border-radius: 8px; background: #000; }
  .modal-body iframe { width: 100%; height: 72vh; border: 0; border-radius: 8px; background: #fff; }
  .media-fallback, .audio-stage {
    width: min(100%, 440px);
    padding: 28px 22px;
    border-radius: 14px;
    background: var(--surface);
    border: 1px solid var(--border);
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 12px;
    text-align: center;
  }
  .audio-stage audio { width: 100%; }
  .text-stage {
    width: 100%;
    max-height: 72vh;
    overflow: auto;
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 10px;
    display: flex;
    flex-direction: column;
  }
  .trunc-note {
    padding: 8px 14px;
    background: var(--warn-soft);
    color: var(--warn);
    font-size: 12.5px;
    border-bottom: 1px solid var(--border);
  }
  .text-stage pre {
    margin: 0;
    padding: 16px 18px;
    font-family: var(--mono);
    font-size: 12.8px;
    line-height: 1.65;
    white-space: pre-wrap;
    word-break: break-word;
    color: var(--text);
  }
  .modal-foot {
    padding: 10px 16px;
    border-top: 1px solid var(--border);
    background: var(--surface);
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
    font-size: 12.5px;
    color: var(--muted);
  }

  /* 确认弹窗 / 重命名弹窗 */
  .dialog-body {
    padding: 20px 20px 16px;
    display: flex;
    flex-direction: column;
    gap: 10px;
    background: var(--surface);
  }
  .dialog-title { margin: 0; font-size: 16px; font-weight: 650; color: var(--text); }
  .dialog-desc { margin: 0; font-size: 13.5px; color: var(--text-2); line-height: 1.55; }
  .dialog-foot {
    padding: 12px 20px 16px;
    display: flex;
    justify-content: flex-end;
    gap: 8px;
    background: var(--surface);
  }

  /* 二维码弹窗 & 单文件扫码弹窗 */
  .qr-modal-body {
    padding: 20px 20px 22px;
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 12px;
    text-align: center;
    background: var(--surface);
  }
  .qr-large {
    width: 228px;
    height: 228px;
    padding: 10px;
    border-radius: 16px;
    background: #ffffff;
    border: 1px solid rgba(15, 23, 42, 0.1);
    box-shadow: var(--shadow-sm);
  }
  .qr-large svg { width: 100%; height: 100%; }
  .qr-url-box {
    width: 100%;
    padding: 8px 12px;
    border-radius: 10px;
    background: var(--surface-sub);
    border: 1px solid var(--border);
    font-family: var(--mono);
    font-size: 13px;
    font-weight: 600;
    color: var(--text);
    word-break: break-all;
    user-select: all;
  }
  .qr-select {
    width: 100%;
    height: 36px;
    padding: 0 10px;
    border-radius: 9px;
    border: 1px solid var(--border);
    background: var(--surface-sub);
    color: var(--text);
    font-family: var(--mono);
    font-size: 12.5px;
    outline: none;
  }
  .qr-select:focus { border-color: var(--accent); box-shadow: 0 0 0 3px var(--accent-ring); }
  .qr-tip {
    font-size: 12px;
    color: var(--muted);
    background: var(--surface-sub);
    border-radius: 9px;
    padding: 8px 11px;
    line-height: 1.5;
    width: 100%;
  }
  .seg-switch {
    width: 100%;
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 4px;
    padding: 3px;
    border-radius: 10px;
    background: var(--surface-sub);
    border: 1px solid var(--border);
  }
  .seg-btn {
    height: 32px;
    border: 0;
    border-radius: 7px;
    background: transparent;
    color: var(--muted);
    font-size: 12.5px;
    font-weight: 550;
    cursor: pointer;
    transition: background .12s, color .12s, box-shadow .12s;
  }
  .seg-btn:hover { color: var(--text); }
  .seg-btn.active {
    background: var(--surface);
    color: var(--accent);
    box-shadow: var(--shadow-sm);
  }

  /* ---------- 移动到目标目录弹窗 ---------- */
  .move-body {
    padding: 14px 18px 10px;
    display: flex;
    flex-direction: column;
    gap: 10px;
    background: var(--surface);
    overflow: hidden;
    flex: 1;
    min-height: 0;
  }
  .move-dir-list {
    max-height: min(50vh, 330px);
    min-height: 132px;
    overflow-y: auto;
    border: 1px solid var(--border);
    border-radius: 10px;
    background: var(--surface-sub);
    padding: 5px;
    display: flex;
    flex-direction: column;
    gap: 2px;
  }
  .move-dir-item {
    width: 100%;
    border: 1px solid transparent;
    background: transparent;
    color: var(--text);
    padding: 8px 10px;
    border-radius: 8px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
    text-align: left;
    cursor: pointer;
    font-size: 13.5px;
    transition: background .12s, border-color .12s, color .12s;
  }
  .move-dir-item:hover:not(:disabled) { background: var(--surface-hover); }
  .move-dir-item.active {
    background: var(--accent-soft);
    border-color: rgba(37, 99, 235, 0.28);
    color: var(--accent);
    font-weight: 600;
  }
  .move-dir-left {
    display: flex;
    align-items: center;
    gap: 8px;
    min-width: 0;
    flex: 1;
  }
  .move-dir-left svg { color: var(--accent); flex: none; }
  .move-dir-path {
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
  }

  /* ---------- 主机设置弹窗 ---------- */
  .perm-list {
    display: flex;
    flex-direction: column;
    gap: 7px;
  }
  .perm-card {
    display: flex;
    align-items: flex-start;
    gap: 10px;
    padding: 10px 12px;
    border-radius: 10px;
    border: 1px solid var(--border-strong);
    background: var(--surface-sub);
    cursor: pointer;
    transition: border-color .14s, background .14s, box-shadow .14s;
    user-select: none;
  }
  .perm-card:hover { background: var(--surface-hover); }
  .perm-card.active {
    border-color: var(--accent);
    background: var(--accent-soft);
    box-shadow: 0 0 0 1px var(--accent-ring);
  }
  .perm-card input[type="radio"] {
    margin: 3px 0 0;
    width: 15px;
    height: 15px;
    accent-color: var(--accent);
    flex: none;
    cursor: pointer;
  }
  .perm-card-body { min-width: 0; flex: 1; }
  .perm-card-title {
    font-size: 13.5px;
    font-weight: 600;
    color: var(--text);
    display: flex;
    align-items: center;
    gap: 6px;
    line-height: 1.35;
  }
  .perm-card-desc {
    font-size: 12px;
    color: var(--muted);
    margin-top: 2px;
    line-height: 1.4;
  }
  .settings-body {
    padding: 16px 20px;
    display: flex;
    flex-direction: column;
    gap: 16px;
    background: var(--surface);
    overflow-y: auto;
  }
  .setting-row {
    display: flex;
    align-items: flex-start;
    justify-content: space-between;
    gap: 14px;
  }
  .setting-info { flex: 1; min-width: 0; }
  .setting-label { font-size: 14px; font-weight: 600; color: var(--text); }
  .setting-desc { font-size: 12px; color: var(--muted); margin-top: 2px; line-height: 1.45; }
  .setting-block { display: flex; flex-direction: column; gap: 7px; }
  .field-input {
    width: 100%;
    height: 38px;
    padding: 0 12px;
    border-radius: 9px;
    border: 1px solid var(--border-strong);
    background: var(--surface-sub);
    color: var(--text);
    font-size: 13.5px;
    outline: none;
  }
  .field-input:focus { border-color: var(--accent); background: var(--surface); box-shadow: 0 0 0 3px var(--accent-ring); }
  .pin-row, .dir-row { display: flex; align-items: center; gap: 8px; }
  .dir-display {
    flex: 1;
    min-width: 0;
    padding: 8px 11px;
    border-radius: 9px;
    border: 1px solid var(--border);
    background: var(--surface-sub);
    font-family: var(--mono);
    font-size: 12px;
    color: var(--text-2);
    word-break: break-all;
  }
  /* 开关组件 */
  .switch {
    position: relative;
    width: 44px;
    height: 25px;
    flex: none;
    cursor: pointer;
    margin-top: 2px;
  }
  .switch input { opacity: 0; width: 0; height: 0; position: absolute; }
  .switch-track {
    position: absolute;
    inset: 0;
    border-radius: 999px;
    background: var(--border-strong);
    transition: background .16s;
  }
  .switch-track::after {
    content: "";
    position: absolute;
    top: 3px;
    left: 3px;
    width: 19px;
    height: 19px;
    border-radius: 50%;
    background: #fff;
    box-shadow: 0 1px 3px rgba(0, 0, 0, 0.22);
    transition: transform .16s;
  }
  .switch input:checked + .switch-track { background: var(--accent); }
  .switch input:checked + .switch-track::after { transform: translateX(19px); }

  /* ---------- 快捷传文字侧边抽屉 ---------- */
  .drawer { position: fixed; inset: 0; z-index: 48; display: flex; justify-content: flex-end; }
  .drawer-back { position: absolute; inset: 0; background: rgba(15, 23, 42, 0.45); backdrop-filter: blur(4px); }
  .drawer-panel {
    position: relative;
    z-index: 1;
    width: min(100vw, 420px);
    height: 100%;
    background: var(--surface);
    border-left: 1px solid var(--border);
    box-shadow: var(--shadow-float);
    display: flex;
    flex-direction: column;
    animation: slideInRight .18s ease-out;
  }
  @keyframes slideInRight {
    from { transform: translateX(24px); opacity: 0; }
    to { transform: translateX(0); opacity: 1; }
  }
  .notes-compose {
    padding: 14px 16px;
    border-bottom: 1px solid var(--border);
    display: flex;
    flex-direction: column;
    gap: 8px;
    background: var(--surface-sub);
  }
  .note-textarea {
    width: 100%;
    min-height: 82px;
    max-height: 180px;
    resize: vertical;
    padding: 10px 12px;
    border-radius: 10px;
    border: 1px solid var(--border-strong);
    background: var(--surface);
    color: var(--text);
    font-size: 13.5px;
    line-height: 1.5;
    outline: none;
  }
  .note-textarea:focus { border-color: var(--accent); box-shadow: 0 0 0 3px var(--accent-ring); }
  .notes-compose-foot {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
    font-size: 11.5px;
    color: var(--muted);
  }
  .notes-list {
    flex: 1;
    overflow-y: auto;
    padding: 14px 16px;
    display: flex;
    flex-direction: column;
    gap: 10px;
  }
  .note-item {
    padding: 12px 13px;
    border-radius: 12px;
    background: var(--surface-sub);
    border: 1px solid var(--border);
    display: flex;
    flex-direction: column;
    gap: 7px;
  }
  .note-meta {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
    font-size: 11.5px;
    color: var(--muted);
  }
  .note-meta-left { display: flex; align-items: center; gap: 6px; }
  .note-actions { display: flex; align-items: center; gap: 4px; }
  .note-act-btn {
    border: 0;
    background: transparent;
    color: var(--muted);
    padding: 3px 7px;
    border-radius: 6px;
    font-size: 12px;
    cursor: pointer;
    display: inline-flex;
    align-items: center;
    gap: 4px;
  }
  .note-act-btn:hover { background: var(--surface-hover); color: var(--accent); }
  .note-act-btn.danger:hover { background: var(--danger-soft); color: var(--danger); }
  .note-text {
    margin: 0;
    font-size: 13.5px;
    color: var(--text);
    white-space: pre-wrap;
    word-break: break-word;
    line-height: 1.55;
  }
  .note-link { color: var(--accent); text-decoration: underline; word-break: break-all; }
  .notes-empty {
    margin: auto;
    padding: 36px 20px;
    text-align: center;
    color: var(--muted);
    font-size: 13px;
  }

  /* ---------- 访客访问码输入页 ---------- */
  #authGate {
    min-height: 100vh;
    display: grid;
    place-items: center;
    padding: 24px;
  }
  .auth-card {
    width: min(100%, 360px);
    padding: 32px 26px 28px;
    border-radius: 18px;
    background: var(--surface);
    border: 1px solid var(--border);
    box-shadow: var(--shadow-card);
    display: flex;
    flex-direction: column;
    align-items: center;
    text-align: center;
    gap: 12px;
  }
  .auth-card h1 { margin: 4px 0 0; font-size: 18px; font-weight: 700; }
  .auth-card p { margin: 0; font-size: 13px; color: var(--muted); }
  .auth-form { width: 100%; display: flex; flex-direction: column; gap: 10px; margin-top: 6px; }
  .auth-input {
    width: 100%;
    height: 44px;
    text-align: center;
    font-family: var(--mono);
    font-size: 18px;
    letter-spacing: 0.22em;
    border-radius: 11px;
    border: 1.5px solid var(--border-strong);
    background: var(--surface-sub);
    color: var(--text);
    outline: none;
  }
  .auth-input:focus { border-color: var(--accent); background: var(--surface); box-shadow: 0 0 0 3px var(--accent-ring); }
  .auth-err { font-size: 12.5px; color: var(--danger); min-height: 18px; }

  /* 关闭后的落幕页 */
  .bye-page {
    min-height: 100vh;
    display: grid;
    place-items: center;
    padding: 24px;
  }
  .bye-card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 18px;
    padding: 34px 30px;
    text-align: center;
    max-width: 390px;
    box-shadow: var(--shadow-card);
  }
  .bye-ico {
    width: 50px; height: 50px; border-radius: 14px;
    background: var(--surface-sub); border: 1px solid var(--border);
    color: var(--muted); display: grid; place-items: center; margin: 0 auto 14px;
  }
  .bye-card h2 { margin: 0 0 8px; font-size: 17.5px; }
  .bye-card p { margin: 0; font-size: 13.5px; color: var(--muted); }

  /* ---------- 响应式与移动端触控专项优化 (<= 820px / <= 640px) ---------- */
  @media (max-width: 860px) {
    .c-time { display: none; }
    .item-summary { display: none; }
    .lan-addr-btn { max-width: 136px; }
    .search-group { width: 205px; }
  }
  @media (max-width: 720px) {
    .lan-capsule .lan-addr-btn, .lan-capsule #lanCopyBtn { display: none; }
    .lan-capsule { padding: 2px; background: transparent; border-color: transparent; }
    .top-icon-btn .top-lbl { display: none; }
    .top-icon-btn { width: 34px; padding: 0; }
    .top-icon-btn .badge-count { position: absolute; top: -2px; right: -2px; min-width: 16px; height: 16px; padding: 0 4px; font-size: 10px; }
  }
  @media (max-width: 640px) {
    :root { --row-h: 64px; }
    .topbar-inner { padding: 0 12px; gap: 6px; }
    .status-chip { max-width: 96px; padding: 2px 7px; font-size: 11px; }
    .top-actions { gap: 2px; }

    main.app-main { margin-top: 10px; padding: 0 10px 92px; gap: 10px; }

    .action-bar {
      padding: 9px 12px;
      flex-wrap: wrap;
      align-items: center;
      gap: 8px 6px;
    }
    .action-left {
      order: 1;
      flex: 1 1 0;
      min-width: 0;
    }
    .action-primary-row {
      order: 2;
      flex: none;
      gap: 6px;
    }
    .action-search-row {
      order: 3;
      flex: 1 0 100%;
      width: 100%;
      min-width: 0;
      gap: 6px;
    }
    .search-group { flex: 1 1 0; min-width: 0; width: auto; height: 38px; padding: 0 4px 0 9px; }
    .search-kbd { display: none !important; }
    .view-toggle { height: 38px; flex: none; }
    .view-btn { width: 30px; height: 30px; }
    .mobile-sel-btn {
      display: inline-flex;
      height: 36px;
      padding: 0 10px;
      font-size: 12.5px;
    }
    .mobile-sel-btn.active { background: var(--accent-soft); color: var(--accent); border-color: rgba(37, 99, 235, 0.3); }
    .split-btn { height: 36px; }
    .split-main { padding: 0 9px 0 10px; font-size: 13px; }
    .split-caret { width: 26px; }
    .share-actions { flex-wrap: wrap; justify-content: flex-end; }
    .share-actions .btn-sm { padding: 0 8px; font-size: 12px; }

    .filter-bar { padding: 7px 12px; }
    .lhead { padding: 0 12px; }
    .group-head { padding: 0 12px; }
    .lrow { padding: 0 6px 0 12px; }
    .c-size { display: none; }
    .c-sel { display: none; }
    .lhead .c-sel { display: none; }
    body.mobile-selecting .c-sel { display: flex; width: 32px; }
    body.mobile-selecting .lhead .c-sel { display: flex; width: 32px; }
    body.mobile-selecting .sel-hit { display: none; }
    body.mobile-selecting .mobile-check { display: inline-flex; }

    .c-name { padding-right: 4px; gap: 10px; }
    .sub-meta { display: block; }
    .c-ops { width: auto; gap: 0; }
    .row-btn {
      width: 44px;
      height: 44px;
      padding: 0;
      border-radius: 10px;
    }
    .row-btn .row-dl-lbl { display: none; }
    .row-btn.more-btn { width: 44px; height: 44px; }
    .row-btn.remove-offline { width: auto; height: 36px; padding: 0 10px; margin-right: 4px; }

    .grid-section {
      grid-template-columns: repeat(2, minmax(0, 1fr));
      gap: 10px;
      padding: 12px;
    }
    .g-stage { height: 104px; }
    .g-sel-wrap { display: none; }
    body.mobile-selecting .g-sel-wrap { display: grid; opacity: 1; background: transparent; box-shadow: none; }
    body.mobile-selecting .g-sel-wrap .selbox { display: none; }
    .g-more-btn { width: 38px; height: 38px; top: 5px; right: 5px; }
    .g-dl-btn { width: 34px; height: 34px; }

    .empty-desktop-hint { display: none; }
    .empty-mobile-hint { display: inline; }

    /* 移动端 Bottom Sheet */
    .popover-back { background: rgba(15, 23, 42, 0.5); backdrop-filter: blur(3px); }
    .popover-menu {
      left: 0 !important;
      right: 0 !important;
      top: auto !important;
      bottom: 0 !important;
      width: 100% !important;
      max-width: 100% !important;
      border-radius: 20px 20px 0 0;
      border-left: 0;
      border-right: 0;
      border-bottom: 0;
      padding: 8px 12px calc(14px + env(safe-area-inset-bottom));
      animation: sheetUp .18s ease-out;
    }
    @keyframes sheetUp {
      from { transform: translateY(28px); opacity: 0.6; }
      to { transform: translateY(0); opacity: 1; }
    }
    .sheet-handle {
      display: block;
      width: 36px;
      height: 4px;
      border-radius: 999px;
      background: var(--border-strong);
      margin: 2px auto 10px;
    }
    .sheet-head {
      display: flex;
      align-items: center;
      gap: 10px;
      padding: 4px 8px 12px;
      border-bottom: 1px solid var(--border);
      margin-bottom: 6px;
    }
    .sheet-head-info { min-width: 0; flex: 1; }
    .sheet-head-name { font-size: 14.5px; font-weight: 650; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
    .sheet-head-meta { font-size: 12px; color: var(--muted); }
    .menu-item { min-height: 48px; padding: 10px 12px; border-radius: 11px; }
    .menu-item-title { font-size: 15px; }

    /* 移动端批量栏紧凑不溢出 */
    #batchbar {
      width: calc(100vw - 20px);
      justify-content: space-between;
      flex-wrap: wrap;
      padding: 8px 10px 8px 12px;
      gap: 6px;
    }
    #batchbar .btn { padding: 0 8px; font-size: 12px; }

    /* 移动端预览顶栏精简 */
    .modal { padding: 10px; }
    .modal-head { padding: 10px 12px; gap: 8px; }
    .modal-actions .m-lbl { display: none; }
    .modal-actions .btn-sm { min-width: 34px; padding: 0 8px; }
    .modal-body { padding: 12px; }
    .modal-foot { padding: 9px 12px; font-size: 12px; }
    .drawer-panel { width: 100vw; border-left: 0; }
  }
  @media (hover: none) {
    .search-kbd { display: none !important; }
    .empty-desktop-hint { display: none; }
    .empty-mobile-hint { display: inline; }
  }
</style>
</head>
<body>

<!-- 访客访问码门禁 -->
<div id="authGate" hidden>
  <div class="auth-card">
    <div class="brand-mark" style="width:44px;height:44px;border-radius:13px;">
      <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 14.5V18a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-3.5"/><path d="M12 3v11"/><path d="m7.5 7.5 4.5-4.5 4.5 4.5"/></svg>
    </div>
    <h1>需要访问码</h1>
    <p id="authSubtitle">此 ShareDock 已开启访问保护，请输入主机提供的访问码</p>
    <form id="authForm" class="auth-form">
      <input id="authPinInput" class="auth-input" type="password" inputmode="text" maxlength="8" autocomplete="one-time-code" placeholder="输入访问码" required>
      <div id="authErr" class="auth-err"></div>
      <button id="authSubmitBtn" type="submit" class="btn btn-primary" style="height:42px;width:100%;">进入共享</button>
    </form>
  </div>
</div>

<!-- 区块 1：极简顶栏 (56px) -->
<header class="topbar" id="topbar">
  <div class="topbar-inner">
    <div class="brand-group">
      <a href="#" class="brand" data-go="">
        <div class="brand-mark" aria-hidden="true">
          <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round">
            <path d="M4 14.5V18a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-3.5"/>
            <path d="M12 3v11"/>
            <path d="m7.5 7.5 4.5-4.5 4.5 4.5"/>
          </svg>
        </div>
        <span class="brand-title">ShareDock</span>
      </a>
      <span class="status-chip" id="statusChip" title="局域网服务在线">
        <span class="live-dot"></span>
        <span class="status-txt" id="statusText">在线</span>
      </span>
      <span id="guestRoBadge" class="pill pill-warn" hidden>仅下载模式</span>
    </div>

    <!-- 主机紧凑连接胶囊 -->
    <div id="lanCapsule" class="lan-capsule" hidden>
      <button id="lanAddrBtn" class="lan-addr-btn" title="点击打开二维码与网卡切换"></button>
      <button id="lanCopyBtn" class="capsule-icon-btn" title="复制局域网地址" aria-label="复制局域网地址">
        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="9" y="9" width="13" height="13" rx="2"/><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"/></svg>
      </button>
      <button id="lanQrBtn" class="capsule-icon-btn" title="手机扫码连接" aria-label="打开连接二维码">
        <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="3" width="7" height="7" rx="1"/><rect x="14" y="3" width="7" height="7" rx="1"/><rect x="3" y="14" width="7" height="7" rx="1"/><path d="M14 14h3v3h-3zM20 14v3M14 20h6"/></svg>
      </button>
    </div>

    <div class="top-actions">
      <button id="notesBtn" class="top-icon-btn" title="局域网快捷传文字" aria-label="传文字">
        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/><path d="M8 9h8M8 13h5"/></svg>
        <span class="top-lbl">传文字</span>
        <span id="notesBadge" class="badge-count" hidden>0</span>
      </button>
      <button id="settingsBtn" class="top-icon-btn icon-only" hidden title="共享设置" aria-label="共享设置">
        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 0 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-4 0v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 0 1-2.83-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1 0-4h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 0 1 2.83-2.83l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 4 0v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 0 1 2.83 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 0 1 0 4h-.09a1.65 1.65 0 0 0-1.51 1z"/></svg>
      </button>
      <button id="themeBtn" class="top-icon-btn icon-only" title="切换浅色 / 深色主题" aria-label="切换主题"></button>
      <button id="shutdownBtn" class="top-icon-btn icon-only danger" hidden title="退出 ShareDock 服务" aria-label="退出服务">
        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 2v10"/><path d="M18.4 6.6a9 9 0 1 1-12.77.04"/></svg>
      </button>
    </div>
  </div>
</header>

<main class="app-main" id="appMain">
  <!-- 传输队列进度卡片（仅传输时显示） -->
  <section id="progress" class="card" hidden aria-live="polite">
    <div class="prog-top">
      <div class="prog-label" id="progressLabel">准备中…</div>
      <div class="prog-meta">
        <span id="progressMeta"></span>
        <button id="cancelProgBtn" class="btn btn-ghost btn-sm" style="height:24px;padding:0 8px;" hidden>取消</button>
      </div>
    </div>
    <div class="prog-track"><div class="prog-fill" id="progressFill"></div></div>
  </section>

  <!-- 区块 2 + 区块 3：单行主操作栏 + 清爽文件工作区 -->
  <section class="card explorer">
    <div class="action-bar">
      <div class="action-left">
        <nav class="crumb-bar" id="breadcrumb" aria-label="目录路径"></nav>
        <span id="readonlyTag" class="pill pill-warn" hidden>仅下载</span>
        <span id="itemSummary" class="item-summary"></span>
      </div>

      <div class="action-search-row">
        <div class="search-group">
          <svg class="s-icon" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/></svg>
          <input id="searchInput" class="search-input" type="search" placeholder="搜索当前目录…" autocomplete="off">
          <span id="searchKbd" class="search-kbd">/</span>
          <button id="searchClearBtn" class="search-clear" hidden aria-label="清除搜索">
            <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><path d="M18 6 6 18M6 6l12 12"/></svg>
          </button>
          <button id="searchScopeBtn" class="scope-btn" type="button" aria-pressed="false" title="开启后递归搜索当前目录及全部子目录">子目录</button>
        </div>

        <div class="view-toggle" role="group" aria-label="切换视图">
          <button id="viewListBtn" class="view-btn active" type="button" title="列表视图" aria-label="列表视图">
            <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><line x1="8" y1="6" x2="21" y2="6"/><line x1="8" y1="12" x2="21" y2="12"/><line x1="8" y1="18" x2="21" y2="18"/><line x1="3" y1="6" x2="3.01" y2="6"/><line x1="3" y1="12" x2="3.01" y2="12"/><line x1="3" y1="18" x2="3.01" y2="18"/></svg>
          </button>
          <button id="viewGridBtn" class="view-btn" type="button" title="网格缩略图视图" aria-label="网格视图">
            <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="3" width="7" height="7" rx="1.5"/><rect x="14" y="3" width="7" height="7" rx="1.5"/><rect x="3" y="14" width="7" height="7" rx="1.5"/><rect x="14" y="14" width="7" height="7" rx="1.5"/></svg>
          </button>
        </div>
      </div>

      <div class="action-primary-row">
        <button id="mobileSelectBtn" class="btn mobile-sel-btn" type="button">多选</button>

        <!-- 唯一蓝色主按钮：上传 ▾ -->
        <div id="uploadSplit" class="split-btn">
          <button id="uploadPrimaryBtn" class="split-main" type="button">
            <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="17 8 12 3 7 8"/><line x1="12" y1="3" x2="12" y2="15"/></svg>
            <span>上传</span>
          </button>
          <button id="uploadMenuBtn" class="split-caret" type="button" aria-label="更多上传与共享操作" aria-haspopup="menu">
            <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="m6 9 6 6 6-6"/></svg>
          </button>
        </div>

        <!-- 只读共享目录操作组 -->
        <div id="shareActions" class="share-actions" hidden>
          <button id="backRootBtn" class="btn btn-sm" type="button">
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m15 18-6-6 6-6"/></svg>
            <span>返回全部文件</span>
          </button>
          <button id="openOriginBtn" class="btn btn-sm" type="button" hidden>
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 20h16a2 2 0 0 0 2-2V8a2 2 0 0 0-2-2h-7.93a2 2 0 0 1-1.66-.9l-.82-1.2A2 2 0 0 0 7.93 3H4a2 2 0 0 0-2 2v13a2 2 0 0 0 2 2Z"/></svg>
            <span>打开原文件夹</span>
          </button>
        </div>

        <input id="fileInput" type="file" multiple hidden>
        <input id="dirInput" type="file" webkitdirectory directory multiple hidden>
      </div>
    </div>

    <!-- 内联新建文件夹 -->
    <div id="mkdirBar" class="mkdir-bar" hidden>
      <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="var(--accent)" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 20h16a2 2 0 0 0 2-2V8a2 2 0 0 0-2-2h-7.93a2 2 0 0 1-1.66-.9l-.82-1.2A2 2 0 0 0 7.93 3H4a2 2 0 0 0-2 2v13a2 2 0 0 0 2 2Z"/></svg>
      <input id="dirname" class="mkdir-input" type="text" placeholder="输入新文件夹名称，按 Enter 创建">
      <button id="mkdirConfirmBtn" class="btn btn-primary btn-sm" type="button">创建</button>
      <button id="mkdirCancelBtn" class="btn btn-ghost btn-sm" type="button">取消</button>
    </div>

    <!-- 全局递归搜索提示条 -->
    <div id="searchBanner" class="search-banner" hidden>
      <span id="searchBannerText"></span>
      <button id="exitGlobalSearchBtn" type="button">返回当前目录</button>
    </div>

    <!-- 按需展示的分类芯片（>=10 项且 >=2 分类） -->
    <div id="filterBar" class="filter-bar" hidden></div>

    <!-- 延迟 150ms 加载指示条 -->
    <div id="loadingBar" class="loading-bar" hidden></div>

    <!-- 文件列表 / 网格容器 -->
    <div class="listwrap">
      <div class="lhead" id="lhead">
        <div class="c-sel">
          <label class="sel-hit" title="全选当前列表">
            <input type="checkbox" id="selall" class="selbox" aria-label="全选当前列表">
          </label>
        </div>
        <div class="c-name"><span class="sortable" data-key="name">名称</span></div>
        <div class="c-size"><span class="sortable" data-key="size">大小</span></div>
        <div class="c-time"><span class="sortable" data-key="mtime">修改时间</span></div>
        <div class="c-ops">操作</div>
      </div>
      <div id="list"></div>
    </div>
  </section>
</main>

<!-- 底部批量操作栏 -->
<div id="batchbar" hidden>
  <span id="batchInfo">已选 0 项</span>
  <div style="display:flex;align-items:center;gap:6px;flex-wrap:wrap;justify-content:flex-end;">
    <button id="batchZipBtn" class="btn btn-primary" type="button">
      <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="7 10 12 15 17 10"/><line x1="12" y1="15" x2="12" y2="3"/></svg>
      <span>打包下载</span>
    </button>
    <button id="batchMoveBtn" class="btn btn-dark-sec" type="button">
      <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 20h16a2 2 0 0 0 2-2V8a2 2 0 0 0-2-2h-7.93a2 2 0 0 1-1.66-.9l-.82-1.2A2 2 0 0 0 7.93 3H4a2 2 0 0 0-2 2v13a2 2 0 0 0 2 2Z"/><path d="M10 13h5"/><path d="m13 10 3 3-3 3"/></svg>
      <span id="batchMoveText">移动到…</span>
    </button>
    <button id="batchDelBtn" class="btn btn-danger-dark" type="button">
      <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="3 6 5 6 21 6"/><path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"/></svg>
      <span id="batchDelText">删除</span>
    </button>
    <button id="batchClearBtn" class="btn btn-ghost" type="button">取消</button>
  </div>
</div>

<!-- 桌面悬浮菜单 / 移动端 Bottom Sheet 复用层 -->
<div id="actionMenuWrap" hidden>
  <div id="actionMenuBack" class="popover-back"></div>
  <div id="actionMenu" class="popover-menu" role="menu"></div>
</div>

<!-- 全屏拖拽遮罩（仅拖入文件时浮现） -->
<div id="dropOverlay" hidden>
  <div class="drop-overlay-box">
    <div class="d-ico">
      <svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="17 8 12 3 7 8"/><line x1="12" y1="3" x2="12" y2="15"/></svg>
    </div>
    <h3>松开鼠标即可上传</h3>
    <p id="dropOverlayDesc">文件与文件夹将保存到当前目录</p>
  </div>
</div>

<!-- 文件预览弹窗 -->
<div id="modal" class="modal" hidden role="dialog" aria-modal="true">
  <div class="modal-back" id="modalBack"></div>
  <div class="modal-box">
    <div class="modal-head">
      <div class="modal-title-wrap">
        <div class="modal-title" id="modalTitle"></div>
        <div class="modal-meta" id="modalMeta"></div>
      </div>
      <div class="modal-actions">
        <button id="modalCopyBtn" class="btn btn-sm" type="button" hidden>
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="9" y="9" width="13" height="13" rx="2"/><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"/></svg>
          <span class="m-lbl" id="modalCopyLbl">复制内容</span>
        </button>
        <a id="modalOpenRaw" class="btn btn-sm" target="_blank" rel="noopener">
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6"/><polyline points="15 3 21 3 21 9"/><line x1="10" y1="14" x2="21" y2="3"/></svg>
          <span class="m-lbl">新窗口</span>
        </a>
        <a id="modalDlBtn" class="btn btn-primary btn-sm" download>
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="7 10 12 15 17 10"/><line x1="12" y1="15" x2="12" y2="3"/></svg>
          <span class="m-lbl">下载</span>
        </a>
        <button id="modalClose" class="btn btn-ghost btn-icon btn-sm" type="button" title="关闭 (Esc)" aria-label="关闭">
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><path d="M18 6 6 18M6 6l12 12"/></svg>
        </button>
      </div>
    </div>
    <div class="modal-body" id="modalBody"></div>
    <div class="modal-foot" id="modalFoot" hidden>
      <button id="modalPrevBtn" class="btn btn-sm" type="button">← 上一个</button>
      <span id="modalCounter"></span>
      <button id="modalNextBtn" class="btn btn-sm" type="button">下一个 →</button>
    </div>
  </div>
</div>

<!-- 局域网连接二维码弹窗 -->
<div id="qrModal" class="modal" hidden role="dialog" aria-modal="true">
  <div class="modal-back" id="qrModalBack"></div>
  <div class="modal-box sm-box">
    <div class="modal-head">
      <div class="modal-title-wrap">
        <div class="modal-title">手机扫码访问 ShareDock</div>
        <div class="modal-meta">同一局域网内扫码即用，免装客户端</div>
      </div>
      <button id="qrModalClose" class="btn btn-ghost btn-icon btn-sm" type="button" aria-label="关闭">
        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><path d="M18 6 6 18M6 6l12 12"/></svg>
      </button>
    </div>
    <div class="qr-modal-body">
      <select id="qrIpSelect" class="qr-select" hidden aria-label="切换局域网网卡地址"></select>
      <div id="qrModalSvg" class="qr-large"></div>
      <div id="qrModalUrl" class="qr-url-box"></div>
      <button id="qrModalCopyBtn" class="btn btn-primary" type="button" style="width:100%;">复制局域网链接</button>
      <div class="qr-tip">连不上？请确保手机与电脑连接同一 Wi-Fi，并放行 Windows 防火墙。</div>
    </div>
  </div>
</div>

<!-- 单文件 / 目录扫码直下弹窗 -->
<div id="shareLinkModal" class="modal" hidden role="dialog" aria-modal="true">
  <div class="modal-back" id="shareLinkBack"></div>
  <div class="modal-box sm-box">
    <div class="modal-head">
      <div class="modal-title-wrap">
        <div class="modal-title" id="shareLinkTitle">扫码直下</div>
        <div class="modal-meta" id="shareLinkSub">若主机启用了访问码，请先验证；短链随程序重启失效，最多有效 24 小时</div>
      </div>
      <button id="shareLinkClose" class="btn btn-ghost btn-icon btn-sm" type="button" aria-label="关闭">
        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><path d="M18 6 6 18M6 6l12 12"/></svg>
      </button>
    </div>
    <div class="qr-modal-body">
      <select id="shareIpSelect" class="qr-select" hidden aria-label="切换局域网网卡地址"></select>
      <div id="shareDirModeToggle" class="seg-switch" hidden role="group" aria-label="文件夹扫码方式">
        <button type="button" class="seg-btn active" data-dir-dl="0">扫码浏览目录</button>
        <button type="button" class="seg-btn" data-dir-dl="1">扫码直接打包下载</button>
      </div>
      <div id="shareLinkQr" class="qr-large"></div>
      <div id="shareLinkUrl" class="qr-url-box"></div>
      <button id="shareLinkCopyBtn" class="btn btn-primary" type="button" style="width:100%;">复制分享短链</button>
    </div>
  </div>
</div>

<!-- 主机设置弹窗 -->
<div id="settingsModal" class="modal" hidden role="dialog" aria-modal="true">
  <div class="modal-back" id="settingsBack"></div>
  <div class="modal-box md-box">
    <div class="modal-head">
      <div class="modal-title-wrap">
        <div class="modal-title">本机共享设置</div>
        <div class="modal-meta">修改后即时同步生效</div>
      </div>
      <button id="settingsClose" class="btn btn-ghost btn-icon btn-sm" type="button" aria-label="关闭">
        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><path d="M18 6 6 18M6 6l12 12"/></svg>
      </button>
    </div>
    <div class="settings-body">
      <div class="setting-block">
        <div class="setting-label">访客权限</div>
        <div class="setting-desc">控制局域网其他设备连接后的操作范围（本机始终拥有完整权限）。</div>
        <div id="setGuestMode" class="perm-list" role="radiogroup" aria-label="访客权限">
          <label class="perm-card active" data-guest-mode="full">
            <input type="radio" name="guest_mode" value="full" checked>
            <div class="perm-card-body">
              <div class="perm-card-title"><span>完全互传</span><span class="pill pill-ok" style="height:19px;font-size:10.5px;">默认</span></div>
              <div class="perm-card-desc">可上传、下载、新建与管理文件</div>
            </div>
          </label>
          <label class="perm-card" data-guest-mode="upload_download">
            <input type="radio" name="guest_mode" value="upload_download">
            <div class="perm-card-body">
              <div class="perm-card-title"><span>上传与下载 · 防误删</span><span class="pill pill-accent" style="height:19px;font-size:10.5px;">防误删</span></div>
              <div class="perm-card-desc">允许上传和发文字，禁止访客删改文件</div>
            </div>
          </label>
          <label class="perm-card" data-guest-mode="readonly">
            <input type="radio" name="guest_mode" value="readonly">
            <div class="perm-card-body">
              <div class="perm-card-title"><span>仅允许下载</span><span class="pill pill-warn" style="height:19px;font-size:10.5px;">只读</span></div>
              <div class="perm-card-desc">访客只能浏览与下载，禁止上传</div>
            </div>
          </label>
        </div>
      </div>

      <div class="setting-block">
        <div class="setting-label">访问码（PIN）</div>
        <div class="setting-desc">设置 4–8 位字母或数字后，局域网访客需输入访问码才能浏览文件；留空则免密访问。</div>
        <div class="pin-row">
          <input id="setAccessPin" class="field-input" type="text" maxlength="8" placeholder="留空表示不启用访问码" autocomplete="off" style="font-family:var(--mono);letter-spacing:.08em;">
          <button id="genPinBtn" class="btn btn-sm" type="button">随机</button>
          <button id="clearPinBtn" class="btn btn-ghost btn-sm" type="button">清除</button>
        </div>
      </div>

      <div class="setting-block">
        <div class="setting-label">互传接收目录</div>
        <div class="setting-desc">访客上传的文件将保存在此本机目录。</div>
        <div class="dir-display" id="setShareDirText"></div>
        <div class="dir-row">
          <button id="openShareDirBtn" class="btn btn-sm" type="button">在电脑打开</button>
          <button id="pickShareDirBtn" class="btn btn-sm" type="button">更换接收目录…</button>
        </div>
      </div>
      <div class="setting-block">
        <div class="setting-label">回收站</div>
        <div class="setting-desc">在保留期内可恢复，文件会放回原接收目录。通常保留 24 小时。</div>
        <button id="settingsTrashBtn" class="btn btn-sm" type="button" aria-expanded="false" aria-controls="settingsTrashItems">查看回收站</button>
        <div id="settingsTrashItems" aria-live="polite" hidden></div>
      </div>
    </div>
    <div class="dialog-foot" style="border-top:1px solid var(--border);">
      <button id="settingsCancelBtn" class="btn" type="button">取消</button>
      <button id="settingsSaveBtn" class="btn btn-primary" type="button">保存设置</button>
    </div>
  </div>
</div>

<!-- 居中确认弹窗（删除非空文件夹 / 批量删除 / 退出服务） -->
<div id="confirmModal" class="modal" hidden role="dialog" aria-modal="true">
  <div class="modal-back" id="confirmBack"></div>
  <div class="modal-box sm-box">
    <div class="dialog-body">
      <h3 class="dialog-title" id="confirmTitle">确认操作</h3>
      <p class="dialog-desc" id="confirmDesc"></p>
    </div>
    <div class="dialog-foot">
      <button id="confirmCancelBtn" class="btn" type="button">取消</button>
      <button id="confirmOkBtn" class="btn btn-danger" type="button">确定</button>
    </div>
  </div>
</div>

<!-- 居中重命名弹窗（用于网格视图与移动端） -->
<div id="renameModal" class="modal" hidden role="dialog" aria-modal="true">
  <div class="modal-back" id="renameModalBack"></div>
  <div class="modal-box sm-box">
    <div class="dialog-body">
      <h3 class="dialog-title">重命名</h3>
      <input id="renameModalInput" class="field-input" type="text" autocomplete="off">
    </div>
    <div class="dialog-foot">
      <button id="renameModalCancel" class="btn" type="button">取消</button>
      <button id="renameModalOk" class="btn btn-primary" type="button">保存</button>
    </div>
  </div>
</div>

<!-- 移动到目标文件夹弹窗 -->
<div id="moveModal" class="modal" hidden role="dialog" aria-modal="true">
  <div class="modal-back" id="moveModalBack"></div>
  <div class="modal-box md-box">
    <div class="modal-head">
      <div class="modal-title-wrap">
        <div class="modal-title" id="moveModalTitle">移动到…</div>
        <div class="modal-meta" id="moveModalSub">选择目标文件夹（同名项目自动添加序号后缀）</div>
      </div>
      <button id="moveModalClose" class="btn btn-ghost btn-icon btn-sm" type="button" aria-label="关闭">
        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><path d="M18 6 6 18M6 6l12 12"/></svg>
      </button>
    </div>
    <div class="move-body">
      <input id="moveFilterInput" class="field-input" type="search" placeholder="筛选目标文件夹…" autocomplete="off" hidden style="height:34px;font-size:13px;">
      <div id="moveDirList" class="move-dir-list" role="listbox" aria-label="目标文件夹"></div>
      <div id="moveEmptyHint" style="font-size:12px;color:var(--muted);padding:0 2px;" hidden>暂无其他可移动的子文件夹，可先在目录中新建文件夹。</div>
    </div>
    <div class="dialog-foot" style="border-top:1px solid var(--border);">
      <button id="moveModalCancel" class="btn" type="button">取消</button>
      <button id="moveConfirmBtn" class="btn btn-primary" type="button">移动到此处</button>
    </div>
  </div>
</div>

<!-- 快捷传文字侧边抽屉 -->
<div id="notesDrawer" class="drawer" hidden role="dialog" aria-modal="true">
  <div class="drawer-back" id="notesBack"></div>
  <div class="drawer-panel">
    <div class="modal-head">
      <div class="modal-title-wrap">
        <div class="modal-title">快捷传文字</div>
        <div class="modal-meta">局域网实时同步剪贴板文字、链接与验证码</div>
      </div>
      <button id="notesClose" class="btn btn-ghost btn-icon btn-sm" type="button" aria-label="关闭">
        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><path d="M18 6 6 18M6 6l12 12"/></svg>
      </button>
    </div>
    <div id="notesComposeWrap" class="notes-compose">
      <textarea id="noteInput" class="note-textarea" placeholder="输入或粘贴文字、网址、验证码…（Ctrl+Enter 快速发送）"></textarea>
      <div class="notes-compose-foot">
        <span id="noteHint">最多保留最近 50 条</span>
        <button id="noteSendBtn" class="btn btn-primary btn-sm" type="button">发送</button>
      </div>
    </div>
    <div id="notesRoBanner" class="notes-compose" hidden style="font-size:12.5px;color:var(--warn);background:var(--warn-soft);">
      主机已开启仅下载模式，当前仅支持查看和复制文字。
    </div>
    <div id="notesList" class="notes-list"></div>
  </div>
</div>

<div id="toast" role="status" aria-live="polite"></div>

<script>
(() => {
"use strict";

/* ============================================================================
 * 1. 纯本地离线 QR Code 编码器（ISO/IEC 18004, Byte 模式, 纠错等级 M, V1–V6）
 *    quiet zone = 4 模块，零外部 CDN 依赖，暴露 window.__ShareDockQR
 * ============================================================================ */
const QR = (() => {
  const EXP = new Uint8Array(512), LOG = new Uint8Array(256);
  let x = 1;
  for (let i = 0; i < 255; i++) {
    EXP[i] = x; EXP[i + 255] = x; LOG[x] = i;
    x <<= 1; if (x & 256) x ^= 0x11d;
  }
  const gfMul = (a, b) => (a && b) ? EXP[LOG[a] + LOG[b]] : 0;
  function rsGen(deg) {
    let poly = [1];
    for (let i = 0; i < deg; i++) {
      const next = new Array(poly.length + 1).fill(0);
      for (let j = 0; j < poly.length; j++) {
        next[j] ^= poly[j];
        next[j + 1] ^= gfMul(poly[j], EXP[i]);
      }
      poly = next;
    }
    return poly;
  }
  function rsEncode(data, ecLen) {
    const gen = rsGen(ecLen);
    const out = new Uint8Array(data.length + ecLen);
    out.set(data);
    for (let i = 0; i < data.length; i++) {
      const f = out[i];
      if (!f) continue;
      for (let j = 1; j < gen.length; j++) out[i + j] ^= gfMul(gen[j], f);
    }
    return out.slice(data.length);
  }
  const SPEC = [
    [1, 21, 16, 10, 1, []],
    [2, 25, 28, 16, 1, [6, 18]],
    [3, 29, 44, 26, 1, [6, 22]],
    [4, 33, 64, 18, 2, [6, 26]],
    [5, 37, 86, 24, 2, [6, 30]],
    [6, 41, 108, 16, 4, [6, 34]],
  ];
  const MASK_FN = [
    (r, c) => (r + c) % 2 === 0,
    (r, c) => r % 2 === 0,
    (r, c) => c % 3 === 0,
    (r, c) => (r + c) % 3 === 0,
    (r, c) => ((r >> 1) + Math.floor(c / 3)) % 2 === 0,
    (r, c) => ((r * c) % 2) + ((r * c) % 3) === 0,
    (r, c) => (((r * c) % 2) + ((r * c) % 3)) % 2 === 0,
    (r, c) => (((r + c) % 2) + ((r * c) % 3)) % 2 === 0,
  ];
  function bchFormat(mask) {
    let d = mask & 7;
    let rem = d << 10;
    for (let i = 14; i >= 10; i--) {
      if (rem & (1 << i)) rem ^= 0x537 << (i - 10);
    }
    return ((d << 10) | rem) ^ 0x5412;
  }
  function makeMatrix(text) {
    const bytes = new TextEncoder().encode(text);
    const sp = SPEC.find(s => bytes.length <= s[2] - 2);
    if (!sp) return null;
    const [, size, dataCW, ecPerBlock, blocks, aligns] = sp;
    const bits = [];
    const pushBits = (val, len) => { for (let i = len - 1; i >= 0; i--) bits.push((val >> i) & 1); };
    pushBits(0b0100, 4);
    pushBits(bytes.length, 8);
    for (const b of bytes) pushBits(b, 8);
    const totalBits = dataCW * 8;
    for (let i = 0; i < 4 && bits.length < totalBits; i++) bits.push(0);
    while (bits.length % 8) bits.push(0);
    const raw = [];
    for (let i = 0; i < bits.length; i += 8) {
      let v = 0;
      for (let j = 0; j < 8; j++) v = (v << 1) | bits[i + j];
      raw.push(v);
    }
    let padIdx = 0;
    while (raw.length < dataCW) raw.push((padIdx++ & 1) ? 0x11 : 0xec);

    const perBlock = dataCW / blocks;
    const dBlocks = [], eBlocks = [];
    for (let b = 0; b < blocks; b++) {
      const slice = Uint8Array.from(raw.slice(b * perBlock, (b + 1) * perBlock));
      dBlocks.push(slice);
      eBlocks.push(rsEncode(slice, ecPerBlock));
    }
    const cw = [];
    for (let i = 0; i < perBlock; i++) for (let b = 0; b < blocks; b++) cw.push(dBlocks[b][i]);
    for (let i = 0; i < ecPerBlock; i++) for (let b = 0; b < blocks; b++) cw.push(eBlocks[b][i]);

    const fn = Array.from({ length: size }, () => new Uint8Array(size));
    const base = Array.from({ length: size }, () => new Uint8Array(size));
    const setFn = (r, c, v) => { if (r >= 0 && r < size && c >= 0 && c < size) { fn[r][c] = 1; base[r][c] = v ? 1 : 0; } };

    for (const [fr, fc] of [[0, 0], [0, size - 7], [size - 7, 0]]) {
      for (let dr = -1; dr <= 7; dr++) {
        for (let dc = -1; dc <= 7; dc++) {
          const on = dr >= 0 && dr <= 6 && dc >= 0 && dc <= 6 &&
            (dr === 0 || dr === 6 || dc === 0 || dc === 6 || (dr >= 2 && dr <= 4 && dc >= 2 && dc <= 4));
          setFn(fr + dr, fc + dc, on ? 1 : 0);
        }
      }
    }
    for (const ar of aligns) {
      for (const ac of aligns) {
        if ((ar === 6 && ac === 6) || (ar === 6 && ac === size - 7) || (ar === size - 7 && ac === 6)) continue;
        for (let dr = -2; dr <= 2; dr++) {
          for (let dc = -2; dc <= 2; dc++) {
            const d = Math.max(Math.abs(dr), Math.abs(dc));
            setFn(ar + dr, ac + dc, d === 0 || d === 2 ? 1 : 0);
          }
        }
      }
    }
    for (let i = 8; i < size - 8; i++) {
      setFn(6, i, (i & 1) === 0);
      setFn(i, 6, (i & 1) === 0);
    }
    for (let i = 0; i < 9; i++) { setFn(8, i, 0); setFn(i, 8, 0); }
    for (let i = 0; i < 8; i++) { setFn(8, size - 1 - i, 0); setFn(size - 1 - i, 8, 0); }
    setFn(size - 8, 8, 1);

    let bitIdx = 0;
    const totalDataBits = cw.length * 8;
    for (let col = size - 1; col >= 1; col -= 2) {
      if (col === 6) col--;
      const up = (((size - 1 - col) >> 1) & 1) === 0;
      for (let step = 0; step < size; step++) {
        const row = up ? size - 1 - step : step;
        for (let dx = 0; dx < 2; dx++) {
          const c = col - dx;
          if (fn[row][c]) continue;
          const b = bitIdx < totalDataBits ? ((cw[bitIdx >> 3] >> (7 - (bitIdx & 7))) & 1) : 0;
          base[row][c] = b;
          bitIdx++;
        }
      }
    }

    let bestMat = null, bestScore = Infinity;
    for (let m = 0; m < 8; m++) {
      const mat = base.map((row, r) => row.map((v, c) => (!fn[r][c] && MASK_FN[m](r, c)) ? (v ^ 1) : v));
      const fmt = bchFormat(m);
      const fb = i => (fmt >> i) & 1;
      for (let i = 0; i < 6; i++) mat[8][i] = fb(14 - i);
      mat[8][7] = fb(8); mat[8][8] = fb(7); mat[7][8] = fb(6);
      for (let i = 0; i < 6; i++) mat[5 - i][8] = fb(5 - i);
      for (let i = 0; i < 7; i++) mat[size - 1 - i][8] = fb(14 - i);
      for (let i = 0; i < 8; i++) mat[8][size - 8 + i] = fb(7 - i);

      let score = 0, dark = 0;
      for (let r = 0; r < size; r++) {
        let runR = 1, runC = 1;
        for (let c = 0; c < size; c++) {
          if (mat[r][c]) dark++;
          if (c > 0) {
            if (mat[r][c] === mat[r][c - 1]) { runR++; if (runR === 5) score += 3; else if (runR > 5) score += 1; }
            else runR = 1;
            if (mat[c][r] === mat[c - 1][r]) { runC++; if (runC === 5) score += 3; else if (runC > 5) score += 1; }
            else runC = 1;
          }
          if (r > 0 && c > 0) {
            const v = mat[r][c];
            if (v === mat[r - 1][c] && v === mat[r][c - 1] && v === mat[r - 1][c - 1]) score += 3;
          }
        }
      }
      score += Math.floor(Math.abs(dark * 100 / (size * size) - 50) / 5) * 10;
      if (score < bestScore) { bestScore = score; bestMat = mat; }
    }
    return bestMat;
  }

  function toSVG(text) {
    const mat = makeMatrix(text);
    if (!mat) return "";
    const n = mat.length, q = 4, full = n + q * 2;
    let d = "";
    for (let r = 0; r < n; r++) {
      for (let c = 0; c < n; c++) {
        if (mat[r][c]) d += `M${c + q},${r + q}h1v1h-1z`;
      }
    }
    return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${full} ${full}" shape-rendering="crispEdges"><rect width="${full}" height="${full}" fill="#fff"/><path d="${d}" fill="#0f172a"/></svg>`;
  }

  return { makeMatrix, toSVG };
})();
window.__ShareDockQR = QR;

/* ============================================================================
 * 2. CSRF 封装、图标与基础工具
 * ============================================================================ */
const CSRF_TOKEN = (document.querySelector('meta[name="sd-csrf"]') || {}).content || "";

const $ = s => document.querySelector(s);
const esc = s => String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
const enc = p => String(p).split("/").map(encodeURIComponent).join("/");
const ext = n => { const i = n.lastIndexOf("."); return i > 0 ? n.slice(i + 1).toLowerCase() : ""; };

const ICONS = {
  sun: `<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2M6.34 17.66l-1.41 1.41M19.07 4.93l-1.41 1.41"/></svg>`,
  moon: `<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3a6 6 0 0 0 9 9 9 9 0 1 1-9-9Z"/></svg>`,
  home: `<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m3 9 9-7 9 7v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/><polyline points="9 22 9 12 15 12 15 22"/></svg>`,
  chev: `<svg class="crumb-sep" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m9 18 6-6-6-6"/></svg>`,
  dir: `<svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M4 20h16a2 2 0 0 0 2-2V8a2 2 0 0 0-2-2h-7.93a2 2 0 0 1-1.66-.9l-.82-1.2A2 2 0 0 0 7.93 3H4a2 2 0 0 0-2 2v13a2 2 0 0 0 2 2Z"/></svg>`,
  mount: `<svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><rect x="2" y="3" width="20" height="14" rx="2"/><path d="M8 21h8M12 17v4"/></svg>`,
  img: `<svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="3" width="18" height="18" rx="2"/><circle cx="9" cy="9" r="2"/><path d="m21 15-3.086-3.086a2 2 0 0 0-2.828 0L6 21"/></svg>`,
  video: `<svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><rect x="2" y="4" width="20" height="16" rx="2"/><polygon points="10 9 15 12 10 15 10 9" fill="currentColor" stroke="none"/></svg>`,
  audio: `<svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M9 18V5l12-2v13"/><circle cx="6" cy="18" r="3"/><circle cx="18" cy="16" r="3"/></svg>`,
  pdf: `<svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/><path d="M9 15h6M9 11h3"/></svg>`,
  text: `<svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/><line x1="16" y1="13" x2="8" y2="13"/><line x1="16" y1="17" x2="8" y2="17"/></svg>`,
  archive: `<svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="4" width="18" height="4" rx="1"/><path d="M5 8v10a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8"/><path d="M10 12h4"/></svg>`,
  other: `<svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/></svg>`,
  dl: `<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="7 10 12 15 17 10"/><line x1="12" y1="15" x2="12" y2="3"/></svg>`,
  more: `<svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor"><circle cx="5" cy="12" r="1.8"/><circle cx="12" cy="12" r="1.8"/><circle cx="19" cy="12" r="1.8"/></svg>`,
  eye: `<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M2 12s3-7 10-7 10 7 10 7-3 7-10 7-10-7-10-7Z"/><circle cx="12" cy="12" r="3"/></svg>`,
  qr: `<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="3" width="7" height="7" rx="1"/><rect x="14" y="3" width="7" height="7" rx="1"/><rect x="3" y="14" width="7" height="7" rx="1"/><path d="M14 14h3v3h-3zM20 14v3M14 20h6"/></svg>`,
  link: `<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M10 13a5 5 0 0 0 7.54.54l3-3a5 5 0 0 0-7.07-7.07l-1.72 1.71"/><path d="M14 11a5 5 0 0 0-7.54-.54l-3 3a5 5 0 0 0 7.07 7.07l1.71-1.71"/></svg>`,
  save: `<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M19 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h11l5 5v11a2 2 0 0 1-2 2z"/><polyline points="17 21 17 13 7 13 7 21"/><polyline points="7 3 7 8 15 8"/></svg>`,
  edit: `<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M17 3a2.85 2.83 0 1 1 4 4L7.5 20.5 2 22l1.5-5.5Z"/></svg>`,
  trash: `<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="3 6 5 6 21 6"/><path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"/></svg>`,
  unlink: `<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m18.84 12.25 1.72-1.71h-.02a5.004 5.004 0 0 0-.12-7.07 5.006 5.006 0 0 0-6.95 0l-1.72 1.71"/><path d="m5.17 11.75-1.71 1.71a5.004 5.004 0 0 0 .12 7.07 5.006 5.006 0 0 0 6.95 0l1.71-1.71"/><line x1="8" y1="2" x2="8" y2="5"/><line x1="2" y1="8" x2="5" y2="8"/><line x1="16" y1="19" x2="16" y2="22"/><line x1="19" y1="16" x2="22" y2="16"/></svg>`,
  openExt: `<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6"/><polyline points="15 3 21 3 21 9"/><line x1="10" y1="14" x2="21" y2="3"/></svg>`,
  upload: `<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="17 8 12 3 7 8"/><line x1="12" y1="3" x2="12" y2="15"/></svg>`,
  folderUp: `<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 20h16a2 2 0 0 0 2-2V8a2 2 0 0 0-2-2h-7.93a2 2 0 0 1-1.66-.9l-.82-1.2A2 2 0 0 0 7.93 3H4a2 2 0 0 0-2 2v13a2 2 0 0 0 2 2Z"/><path d="M12 10v6"/><path d="m9 13 3-3 3 3"/></svg>`,
  folderPlus: `<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 10v6"/><path d="M9 13h6"/><path d="M20 20a2 2 0 0 0 2-2V8a2 2 0 0 0-2-2h-7.9a2 2 0 0 1-1.69-.9L9.6 3.9A2 2 0 0 0 7.93 3H4a2 2 0 0 0-2 2v13a2 2 0 0 0 2 2Z"/></svg>`,
  folderMove: `<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 20h16a2 2 0 0 0 2-2V8a2 2 0 0 0-2-2h-7.93a2 2 0 0 1-1.66-.9l-.82-1.2A2 2 0 0 0 7.93 3H4a2 2 0 0 0-2 2v13a2 2 0 0 0 2 2Z"/><path d="M10 13h5"/><path d="m13 10 3 3-3 3"/></svg>`,
  filePlus: `<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/><line x1="12" y1="18" x2="12" y2="12"/><line x1="9" y1="15" x2="15" y2="15"/></svg>`,
  check: `<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><polyline points="20 6 9 17 4 12"/></svg>`,
  sortNone: `<svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="opacity:.4"><path d="m7 15 5 5 5-5"/><path d="m7 9 5-5 5 5"/></svg>`,
  sortAsc: `<svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="m18 15-6-6-6 6"/></svg>`,
  sortDesc: `<svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="m6 9 6 6 6-6"/></svg>`,
};

const RASTER_IMG = new Set("jpg jpeg png gif webp bmp".split(" "));
const IMG = new Set("jpg jpeg png gif webp bmp svg avif ico".split(" "));
const VID = new Set("mp4 webm mov m4v mkv".split(" "));
const AUD = new Set("mp3 wav ogg flac m4a aac".split(" "));
const TXT = new Set("txt md csv log json xml py js ts jsx tsx css scss html htm ini cfg conf toml bat cmd ps1 sh yaml yml c h cpp hpp java go rs sql vue properties".split(" "));
const ARC = new Set("zip rar 7z tar gz bz2 xz tgz iso dmg".split(" "));

const isMobileUA = /Android|iPhone|iPad|iPod|Mobile/i.test(navigator.userAgent);
const supportsDirUpload = !isMobileUA && ("webkitdirectory" in document.createElement("input"));
const canSaveLocal = !isMobileUA && ("showDirectoryPicker" in window);

function isMobileViewport() { return window.innerWidth <= 640; }

async function apiFetch(url, opts = {}) {
  const headers = new Headers(opts.headers || {});
  if (CSRF_TOKEN) headers.set("X-ShareDock-Token", CSRF_TOKEN);
  const resp = await fetch(url, { ...opts, headers });
  if (resp.status === 401 && url !== "/api/auth") {
    try {
      const cloned = resp.clone();
      const j = await cloned.json();
      if (j && j.auth_required) showAuthGate();
    } catch {}
  }
  return resp;
}

function apiXhr(method, url) {
  const xhr = new XMLHttpRequest();
  xhr.open(method, url);
  if (CSRF_TOKEN) xhr.setRequestHeader("X-ShareDock-Token", CSRF_TOKEN);
  return xhr;
}

function kindOf(n) {
  const e = ext(n);
  if (IMG.has(e)) return "img";
  if (VID.has(e)) return "video";
  if (AUD.has(e)) return "audio";
  if (e === "pdf") return "pdf";
  if (TXT.has(e)) return "text";
  return null;
}

function categoryOf(it) {
  if (it.is_dir) return "dir";
  const k = kindOf(it.name);
  if (k === "img") return "img";
  if (k === "video" || k === "audio") return "media";
  if (k === "pdf" || k === "text") return "doc";
  return "other";
}

function fallbackIconClass(it) {
  if (it.offline) return ["fi-offline", ICONS.unlink];
  if (it.is_dir) return it.mount ? ["fi-mount", ICONS.mount] : ["fi-dir", ICONS.dir];
  const k = kindOf(it.name);
  if (k) return [`fi-${k}`, ICONS[k]];
  if (ARC.has(ext(it.name))) return ["fi-archive", ICONS.archive];
  return ["fi-other", ICONS.other];
}

function thumbUrlOf(it, width) {
  if (it.is_dir || it.offline) return null;
  const e = ext(it.name);
  if (RASTER_IMG.has(e)) return `/api/thumb?path=${enc(it.path)}&w=${width}`;
  if (e === "svg") return `/api/preview?path=${enc(it.path)}`;
  return null;
}

function listIconHTML(it) {
  const tu = thumbUrlOf(it, 128);
  if (tu) {
    const isSvg = ext(it.name) === "svg";
    return `<img class="f-thumb ${isSvg ? "f-thumb-svg" : ""}" loading="lazy" src="${tu}" alt="" data-thumb-fallback="list">`;
  }
  const [cls, ico] = fallbackIconClass(it);
  return `<div class="f-icon ${cls}">${ico}</div>`;
}

function fmtSize(n, partial) {
  if (n == null) return "";
  let s;
  if (n < 1024) s = n + " B";
  else if (n < 1048576) s = (n / 1024).toFixed(1) + " KB";
  else if (n < 1073741824) s = (n / 1048576).toFixed(1) + " MB";
  else if (n < 1099511627776) s = (n / 1073741824).toFixed(2) + " GB";
  else s = (n / 1099511627776).toFixed(2) + " TB";
  return partial ? s + "+" : s;
}

function fmtItemSize(it) {
  if (it.offline) return "已失效";
  if (it.size == null) {
    if (it.is_dir && it.item_count != null) return `${it.item_count} 项`;
    return "—";
  }
  return fmtSize(it.size, it.size_partial);
}

function fmtTime(t) {
  if (!t) return "";
  const d = new Date(t * 1000);
  const now = new Date();
  const pad = v => String(v).padStart(2, "0");
  const hm = `${pad(d.getHours())}:${pad(d.getMinutes())}`;
  const dayStart = dt => new Date(dt.getFullYear(), dt.getMonth(), dt.getDate()).getTime();
  const diffDays = Math.round((dayStart(now) - dayStart(d)) / 86400000);
  if (diffDays === 0) return "今天 " + hm;
  if (diffDays === 1) return "昨天 " + hm;
  if (d.getFullYear() === now.getFullYear()) return `${pad(d.getMonth() + 1)}-${pad(d.getDate())} ${hm}`;
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`;
}

function fmtEta(sec) {
  if (!isFinite(sec) || sec <= 0) return "";
  if (sec < 60) return `剩余 ${Math.max(1, Math.ceil(sec))} 秒`;
  const m = Math.floor(sec / 60), s = Math.ceil(sec % 60);
  if (m < 60) return `剩余 ${m} 分 ${s} 秒`;
  const h = Math.floor(m / 60), rm = m % 60;
  return `剩余 ${h} 小时 ${rm} 分`;
}

function triggerDownload(url) {
  const a = document.createElement("a");
  a.href = url;
  a.download = "";
  a.style.display = "none";
  document.body.appendChild(a);
  a.click();
  a.remove();
}

/* ============================================================================
 * 3. 全局状态、主题与通知
 * ============================================================================ */
let cur = "";
let curIsShare = false;
let curMountSource = null;
let sortKey = "name";
let sortAsc = true;
let filterCat = "all";
let searchQuery = "";
let isRecursiveSearch = false;
let searchTruncated = false;
let searchItems = [];
let lastItems = [];
let viewItems = [];
let viewMode = localStorage.getItem("sharedock_view") === "grid" ? "grid" : "list";
let isHost = ["localhost", "127.0.0.1", "::1", "[::1]"].includes(location.hostname);
let guestMode = "full";
let guestReadonly = false;
let guestNoDelete = false;
let authLocked = false;
let lanData = null;
let selectedLanOrigin = "";
let shareLinkShortPath = "";
let shareLinkItem = null;
let shareLinkDownload = false;
let shareLinkReqId = 0;
let moveTargetItems = [];
let moveValidDirs = [];
let moveSelectedDir = "";
let moveFilterQuery = "";
let moveReqId = 0;
let busy = false;
let mobileSelectMode = false;
let renamingPath = null;
let lastCheckedPath = null;
let loadReqId = 0;
let searchReqId = 0;
let searchDebounceTimer = null;
let previewList = [];
let previewIdx = -1;
let previewRawText = "";
let previewReqId = 0;
let previewAbort = null;
let notesData = [];
let notesUnread = false;
let sseSource = null;
let sseRetryTimer = null;
let sseRetryMs = 2000;
let sseFilesTimer = null;
let lastEventVer = -1;
let pendingConfirmFn = null;
let activeMenuContext = null;
let pendingShareDir = "";
const sel = new Set();

function isWriteDisabled() {
  return curIsShare || (!isHost && (guestReadonly || guestMode === "readonly"));
}

function canDeleteOrRename() {
  return isHost || (!guestReadonly && !guestNoDelete && guestMode === "full");
}

window.addEventListener("beforeunload", e => {
  if (busy) { e.preventDefault(); e.returnValue = ""; }
});

function applyTheme(theme) {
  document.documentElement.setAttribute("data-theme", theme);
  $("#themeBtn").innerHTML = theme === "dark" ? ICONS.sun : ICONS.moon;
  $("#themeBtn").title = theme === "dark" ? "切换到浅色模式" : "切换到深色模式";
}
(() => {
  const saved = localStorage.getItem("sharedock_theme");
  const preferDark = window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches;
  applyTheme(saved || (preferDark ? "dark" : "light"));
})();
$("#themeBtn").onclick = () => {
  const next = document.documentElement.getAttribute("data-theme") === "dark" ? "light" : "dark";
  localStorage.setItem("sharedock_theme", next);
  applyTheme(next);
};

function toast(msg, kind = "info", opts = {}) {
  const t = $("#toast");
  clearTimeout(t._h);
  t.innerHTML = "";
  const span = document.createElement("span");
  span.textContent = msg;
  t.appendChild(span);
  if (opts.actionLabel && typeof opts.onAction === "function") {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "toast-act-btn";
    btn.textContent = opts.actionLabel;
    btn.onclick = async () => {
      btn.disabled = true;
      clearTimeout(t._h);
      t.classList.remove("show");
      await opts.onAction();
    };
    t.appendChild(btn);
  }
  t.classList.remove("error", "ok");
  if (kind === true || kind === "error") t.classList.add("error");
  else if (kind === "ok") t.classList.add("ok");
  t.classList.add("show");
  const dur = opts.duration || (opts.actionLabel ? 6000 : 2800);
  t._h = setTimeout(() => t.classList.remove("show"), dur);
}

async function errToast(r) {
  let m = `请求失败 (${r.status})`;
  try { m = (await r.json()).detail || m; } catch {}
  toast(m, "error");
}

function copyText(text, okMsg) {
  const done = () => toast(okMsg || "已复制到剪贴板", "ok");
  if (navigator.clipboard && navigator.clipboard.writeText) {
    navigator.clipboard.writeText(text).then(done).catch(() => fallbackCopy(text, okMsg));
  } else {
    fallbackCopy(text, okMsg);
  }
}
function fallbackCopy(text, okMsg) {
  const ta = document.createElement("textarea");
  ta.value = text; ta.style.position = "fixed"; ta.style.opacity = "0";
  document.body.appendChild(ta); ta.select();
  try { document.execCommand("copy"); toast(okMsg || "已复制到剪贴板", "ok"); }
  catch { toast(text); }
  ta.remove();
}

// 图片缩略图加载失败优雅回退图标
document.addEventListener("error", e => {
  const img = e.target;
  if (!img || img.tagName !== "IMG" || !img.dataset.thumbFallback) return;
  const mode = img.dataset.thumbFallback;
  const fallback = document.createElement("div");
  if (mode === "grid") {
    fallback.className = "g-icon-lg fi-img";
    fallback.innerHTML = ICONS.img;
  } else {
    fallback.className = "f-icon fi-img";
    fallback.innerHTML = ICONS.img;
  }
  img.replaceWith(fallback);
}, true);

/* ============================================================================
 * 4. 访客访问码门禁 & 局域网连接信息
 * ============================================================================ */
function showAuthGate() {
  authLocked = true;
  closeSSE();
  $("#topbar").hidden = true;
  $("#appMain").hidden = true;
  $("#batchbar").hidden = true;
  $("#authGate").hidden = false;
  $("#authErr").textContent = "";
  setTimeout(() => $("#authPinInput").focus(), 40);
}

function hideAuthGate() {
  authLocked = false;
  $("#authGate").hidden = true;
  $("#topbar").hidden = false;
  $("#appMain").hidden = false;
}

$("#authForm").onsubmit = async e => {
  e.preventDefault();
  const pin = $("#authPinInput").value.trim();
  if (!pin) return;
  const btn = $("#authSubmitBtn");
  btn.disabled = true;
  $("#authErr").textContent = "";
  try {
    const r = await apiFetch("/api/auth", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ pin }),
    });
    if (r.ok) {
      $("#authPinInput").value = "";
      hideAuthGate();
      await initApp();
    } else {
      let msg = "访问码不正确，请重试";
      try { msg = (await r.json()).detail || msg; } catch {}
      $("#authErr").textContent = msg;
      $("#authPinInput").select();
    }
  } catch {
    $("#authErr").textContent = "网络异常，无法验证";
  } finally {
    btn.disabled = false;
  }
};

function updateLanOrigin(origin) {
  selectedLanOrigin = origin;
  const shortAddr = origin.replace(/^https?:\/\//, "");
  $("#lanAddrBtn").textContent = shortAddr;
  $("#qrModalUrl").textContent = origin;
  $("#qrModalSvg").innerHTML = QR.toSVG(origin);
  if ($("#qrIpSelect").value !== origin) $("#qrIpSelect").value = origin;
  if ($("#shareIpSelect").value !== origin) $("#shareIpSelect").value = origin;
  if (shareLinkShortPath && !$("#shareLinkModal").hidden) {
    renderShareLinkQR();
  }
}

async function fetchLanInfo() {
  try {
    const r = await apiFetch("/api/lan");
    if (!r.ok) return null;
    lanData = await r.json();
    isHost = !!lanData.is_local;
    guestReadonly = !!lanData.guest_readonly;
    guestMode = lanData.guest_mode || (guestReadonly ? "readonly" : "full");
    if (guestMode === "readonly") guestReadonly = true;
    guestNoDelete = lanData.guest_no_delete != null ? !!lanData.guest_no_delete : (guestMode !== "full");

    $("#settingsBtn").hidden = !isHost;
    $("#shutdownBtn").hidden = !isHost;
    const gBadge = $("#guestRoBadge");
    if (!isHost && guestReadonly) {
      gBadge.textContent = "仅下载模式";
      gBadge.className = "pill pill-warn";
      gBadge.title = "主机已开启仅下载模式，访客仅可浏览与下载";
      gBadge.hidden = false;
    } else if (!isHost && guestMode === "upload_download") {
      gBadge.textContent = "防误删模式";
      gBadge.className = "pill pill-accent";
      gBadge.title = "允许上传文件、新建文件夹与发文字，禁止删除或改名已有文件";
      gBadge.hidden = false;
    } else {
      gBadge.hidden = true;
    }

    if (isHost) {
      $("#statusText").textContent = "本机";
      $("#statusChip").title = lanData.hostname ? `本机 · ${lanData.hostname}` : "本机控制台";
    } else {
      $("#statusText").textContent = lanData.hostname || "已连接";
      $("#statusChip").title = `已连接到 ${lanData.hostname || "局域网主机"}`;
    }

    if (isHost && lanData.ips && lanData.ips.length) {
      const origins = lanData.ips.map(ip => `http://${ip}:${lanData.port}`);
      const optsHtml = lanData.ips.map((ip, i) => `<option value="${esc(origins[i])}">${esc(ip)}:${lanData.port}${i === 0 ? "（推荐）" : ""}</option>`).join("");
      const qrSel = $("#qrIpSelect");
      const shSel = $("#shareIpSelect");
      qrSel.innerHTML = optsHtml;
      shSel.innerHTML = optsHtml;
      qrSel.hidden = origins.length <= 1;
      shSel.hidden = origins.length <= 1;
      const keep = selectedLanOrigin && origins.includes(selectedLanOrigin) ? selectedLanOrigin : origins[0];
      updateLanOrigin(keep);
      $("#lanCapsule").hidden = false;
    } else {
      selectedLanOrigin = location.origin;
      $("#lanCapsule").hidden = true;
    }

    updateModeUI();
    updateNotesComposerUI();
    if (!$("#notesDrawer").hidden) renderNotesList();
    updateBatch();
    return lanData;
  } catch {
    return null;
  }
}

$("#qrIpSelect").onchange = e => updateLanOrigin(e.target.value);
$("#shareIpSelect").onchange = e => updateLanOrigin(e.target.value);
$("#lanAddrBtn").onclick = () => { $("#qrModal").hidden = false; };
$("#lanQrBtn").onclick = () => { $("#qrModal").hidden = false; };
$("#lanCopyBtn").onclick = () => copyText(selectedLanOrigin || location.origin, "局域网地址已复制");
$("#qrModalCopyBtn").onclick = () => copyText(selectedLanOrigin || location.origin, "局域网地址已复制");
$("#qrModalClose").onclick = () => { $("#qrModal").hidden = true; };
$("#qrModalBack").onclick = () => { $("#qrModal").hidden = true; };

/* ============================================================================
 * 5. 目录加载、竞态保护、状态保持与视图切换
 * ============================================================================ */
function pathFromHash() {
  const m = location.hash.match(/^#path=(.*)$/);
  return m ? decodeURIComponent(m[1]) : "";
}
function syncHash(path) {
  const target = path ? "#path=" + encodeURIComponent(path) : "";
  if (location.hash !== target) {
    history.replaceState(null, "", target || location.pathname + location.search);
  }
}

function setViewMode(mode) {
  viewMode = mode === "grid" ? "grid" : "list";
  localStorage.setItem("sharedock_view", viewMode);
  $("#viewListBtn").classList.toggle("active", viewMode === "list");
  $("#viewGridBtn").classList.toggle("active", viewMode === "grid");
  $("#lhead").hidden = viewMode === "grid" || viewItems.length === 0;
  renderVisible();
}
$("#viewListBtn").onclick = () => setViewMode("list");
$("#viewGridBtn").onclick = () => setViewMode("grid");

async function load(path, opts = {}) {
  if (typeof opts === "boolean") opts = { pushHash: opts };
  const { pushHash = true, preserveState = false, silent = false } = opts;
  if (authLocked) return;

  const reqId = ++loadReqId;
  const savedScrollY = preserveState ? window.scrollY : 0;
  const prevPath = cur;
  const nextPath = path || "";

  if (!preserveState) {
    sel.clear();
    lastCheckedPath = null;
    renamingPath = null;
    exitMobileSelect(false);
    searchQuery = "";
    filterCat = "all";
    isRecursiveSearch = false;
    searchItems = [];
    searchTruncated = false;
    $("#searchInput").value = "";
    $("#searchClearBtn").hidden = true;
    $("#searchKbd").hidden = false;
    updateSearchScopeUI();
    $("#mkdirBar").hidden = true;
  }

  cur = nextPath;
  if (pushHash) {
    const target = cur ? "#path=" + encodeURIComponent(cur) : "";
    if (location.hash !== target) history.pushState(null, "", target || location.pathname + location.search);
  }

  let loadBarTimer = null;
  if (!silent) {
    loadBarTimer = setTimeout(() => {
      if (reqId === loadReqId) $("#loadingBar").hidden = false;
    }, 150);
  }

  let r;
  try {
    r = await apiFetch("/api/list?path=" + encodeURIComponent(cur));
  } catch {
    clearTimeout(loadBarTimer);
    $("#loadingBar").hidden = true;
    if (!silent) toast("网络连接失败，请稍后重试", "error");
    return;
  }

  clearTimeout(loadBarTimer);
  if (reqId !== loadReqId) return;
  $("#loadingBar").hidden = true;

  if (r.status === 401) return;
  if (!r.ok) {
    if (!silent) errToast(r);
    if (cur && cur !== prevPath) { cur = prevPath; syncHash(cur); }
    return;
  }

  const data = await r.json();
  if (reqId !== loadReqId) return;

  cur = data.path || "";
  curIsShare = !!data.is_share;
  curMountSource = data.mount_source || null;
  lastItems = data.items || [];

  // 清理已不存在的选中项
  const validPaths = new Set(lastItems.map(x => x.path));
  for (const p of [...sel]) {
    if (!validPaths.has(p) && !(isRecursiveSearch && searchItems.some(x => x.path === p))) {
      sel.delete(p);
    }
  }

  renderBreadcrumb();
  updateModeUI();

  if (preserveState && isRecursiveSearch && searchQuery.trim()) {
    await runRecursiveSearch(true);
    window.scrollTo({ top: savedScrollY, behavior: "instant" });
    return;
  }

  renderFilterChips();
  renderList();
  if (preserveState) {
    window.scrollTo({ top: savedScrollY, behavior: "instant" });
  } else {
    window.scrollTo({ top: 0, behavior: "instant" });
  }
}

window.addEventListener("popstate", () => {
  if (!authLocked) load(pathFromHash(), { pushHash: false });
});

function renderBreadcrumb() {
  const parts = cur.split("/").filter(p => p && p !== "shares");
  let html = `<a href="#" class="crumb-link ${parts.length === 0 ? "current" : ""}" data-go="">${ICONS.home}<span>全部文件</span></a>`;
  let acc = curIsShare ? "shares" : "";
  parts.forEach((part, idx) => {
    acc += (acc ? "/" : "") + part;
    const isLast = idx === parts.length - 1;
    html += `${ICONS.chev}<a href="#" class="crumb-link ${isLast ? "current" : ""}" data-go="${esc(acc)}">${esc(part)}</a>`;
  });
  $("#breadcrumb").innerHTML = html;
}

function updateModeUI() {
  const roShare = curIsShare;
  const roGuest = !isHost && guestReadonly;

  $("#readonlyTag").hidden = !roShare;
  $("#uploadSplit").hidden = roShare || roGuest;
  $("#shareActions").hidden = !roShare;
  $("#openOriginBtn").hidden = !(roShare && isHost);

  $("#viewListBtn").classList.toggle("active", viewMode === "list");
  $("#viewGridBtn").classList.toggle("active", viewMode === "grid");
}

function updateSearchScopeUI() {
  const btn = $("#searchScopeBtn");
  btn.classList.toggle("active", isRecursiveSearch);
  btn.setAttribute("aria-pressed", String(isRecursiveSearch));
  $("#searchInput").placeholder = isRecursiveSearch ? "搜索全部子目录…" : "搜索当前目录…";
}

function renderFilterChips() {
  const bar = $("#filterBar");
  if ((isRecursiveSearch && searchQuery.trim()) || lastItems.length < 10) {
    bar.hidden = true;
    filterCat = "all";
    return;
  }
  const counts = { all: lastItems.length, dir: 0, img: 0, media: 0, doc: 0, other: 0 };
  for (const it of lastItems) counts[categoryOf(it)]++;
  const nonEmptyCats = ["dir", "img", "media", "doc", "other"].filter(k => counts[k] > 0);
  if (nonEmptyCats.length < 2) {
    bar.hidden = true;
    filterCat = "all";
    return;
  }
  const defs = [
    ["all", "全部"],
    ["dir", "文件夹"],
    ["img", "图片"],
    ["media", "音视频"],
    ["doc", "文档"],
    ["other", "其他"],
  ];
  const visible = defs.filter(([k]) => k === "all" || counts[k] > 0);
  bar.hidden = false;
  bar.innerHTML = visible.map(([k, label]) =>
    `<button type="button" class="chip ${filterCat === k ? "active" : ""}" data-cat="${k}">${label}<span class="cnt">${counts[k]}</span></button>`
  ).join("");
}

function sortItems(arr) {
  const k = sortKey, mul = sortAsc ? 1 : -1;
  return arr.slice().sort((a, b) => {
    if (!!a.offline !== !!b.offline) return a.offline ? 1 : -1;
    if (a.is_dir !== b.is_dir) return a.is_dir ? -1 : 1;
    let va = a[k], vb = b[k];
    if (k !== "name") { va = va ?? -1; vb = vb ?? -1; }
    return (typeof va === "string" ? va.localeCompare(vb, "zh-CN") : va - vb) * mul;
  });
}

let renderUnits = [];

function buildRenderUnits() {
  const activeSearch = isRecursiveSearch && searchQuery.trim().length > 0;
  if (!activeSearch && cur === "") {
    const mounts = viewItems.filter(it => it.mount);
    const regulars = viewItems.filter(it => !it.mount);
    if (mounts.length > 0 && regulars.length > 0) {
      const units = [];
      units.push({ type: "group", label: "本机共享 · 仅下载", count: mounts.length, kind: "mount" });
      for (const it of mounts) units.push({ type: "item", item: it, inMountGroup: true });
      units.push({ type: "group", label: "互传文件", count: regulars.length, kind: "regular" });
      for (const it of regulars) units.push({ type: "item", item: it, inMountGroup: false });
      return units;
    }
  }
  return viewItems.map(it => ({ type: "item", item: it, inMountGroup: false }));
}

function renderList() {
  const labels = { name: "名称", size: "大小", mtime: "修改时间" };
  document.querySelectorAll(".lhead .sortable").forEach(el => {
    const k = el.dataset.key;
    const active = k === sortKey;
    el.classList.toggle("active", active);
    el.innerHTML = `${labels[k]}${active ? (sortAsc ? ICONS.sortAsc : ICONS.sortDesc) : ICONS.sortNone}`;
  });

  const activeGlobalSearch = isRecursiveSearch && searchQuery.trim().length > 0;
  $("#searchBanner").hidden = !activeGlobalSearch;
  if (activeGlobalSearch) {
    const truncNote = searchTruncated ? "（结果较多，仅展示前 200 项）" : "";
    $("#searchBannerText").textContent = `全子目录搜索 “${searchQuery.trim()}” · 找到 ${searchItems.length} 项${truncNote}`;
    viewItems = sortItems(searchItems);
  } else {
    const q = searchQuery.trim().toLowerCase();
    const filtered = lastItems.filter(it => {
      if (filterCat !== "all" && categoryOf(it) !== filterCat) return false;
      if (q && !it.name.toLowerCase().includes(q)) return false;
      return true;
    });
    viewItems = sortItems(filtered);
  }

  renderUnits = buildRenderUnits();

  // 顶部简洁统计
  if (activeGlobalSearch) {
    $("#itemSummary").textContent = `${viewItems.length} 项结果`;
  } else if (viewItems.length !== lastItems.length) {
    $("#itemSummary").textContent = `${viewItems.length} / ${lastItems.length} 项`;
  } else if (lastItems.length > 0) {
    $("#itemSummary").textContent = `${lastItems.length} 项`;
  } else {
    $("#itemSummary").textContent = "";
  }

  $("#lhead").hidden = viewMode === "grid" || viewItems.length === 0;
  updateBatch();
  renderVisible();
}

/* ============================================================================
 * 6. 列表与网格渲染（含大目录平滑虚拟滚动）
 * ============================================================================ */
let listTop = 0;
function getRowHeight() { return isMobileViewport() ? 64 : 52; }

function itemPrimaryActionAttrs(it) {
  if (it.offline) return `data-hit="offline"`;
  if (it.is_dir) return `data-hit="dir"`;
  if (kindOf(it.name)) return `data-hit="preview"`;
  return `data-hit="download"`;
}

function rowHTML(it, inMountGroup) {
  const kind = kindOf(it.name);
  const selected = sel.has(it.path);
  const sizeText = fmtItemSize(it);
  const timeText = fmtTime(it.mtime);
  const activeGlobal = isRecursiveSearch && searchQuery.trim().length > 0;

  let badge = "";
  if (it.offline) {
    badge = `<span class="pill pill-neutral" style="height:20px;font-size:11px;">路径已失效</span>`;
  } else if (it.mount && !inMountGroup && !curIsShare) {
    badge = `<span class="pill pill-accent" style="height:20px;font-size:11px;">本机共享</span>`;
  }

  let nameNode;
  if (renamingPath === it.path && !isMobileViewport() && viewMode === "list") {
    nameNode = `<div class="rename-wrap">
      <input class="rename-input" id="renameInput" value="${esc(it.name)}" data-orig="${esc(it.name)}" data-path="${esc(it.path)}">
      <button class="btn btn-primary btn-sm" id="renameOkBtn" type="button">保存</button>
      <button class="btn btn-ghost btn-sm" id="renameCancelBtn" type="button">取消</button>
    </div>`;
  } else {
    const isDirectDl = !it.offline && !it.is_dir && !kind;
    const href = isDirectDl ? `/api/download?path=${enc(it.path)}` : "#";
    const dlAttr = isDirectDl ? "download" : "";
    const tip = it.offline ? (it.mount_source || it.name)
      : it.is_dir ? `打开文件夹 ${it.name}`
      : kind ? `在线预览 ${it.name}`
      : `点击下载 ${it.name}`;
    nameNode = `<div class="name-line">
      <a class="name-link" href="${href}" ${dlAttr} title="${esc(tip)}" data-primary-link="1">${esc(it.name)}</a>${badge}
    </div>`;
  }

  let subMetaHtml = "";
  if (it.offline && it.mount_source) {
    subMetaHtml = `<div class="sub-meta always-show">${esc(it.mount_source)}</div>`;
  } else if (activeGlobal && it.parent_rel !== undefined) {
    const loc = it.parent_rel ? `/${it.parent_rel}` : "/根目录";
    subMetaHtml = `<div class="sub-meta always-show">${esc([loc, sizeText].filter(Boolean).join(" · "))}</div>`;
  } else {
    const parts = [sizeText, timeText].filter(Boolean);
    subMetaHtml = `<div class="sub-meta">${esc(parts.join(" · "))}</div>`;
  }

  let ops = "";
  if (it.offline) {
    if (isHost) {
      ops = `<button type="button" class="row-btn remove-offline" data-act="unmount" data-name="${esc(it.name)}">移除</button>`;
    }
  } else if (it.is_dir) {
    ops = `<button type="button" class="row-btn" data-act="zip" data-path="${esc(it.path)}" data-name="${esc(it.name)}" title="打包下载 ZIP" aria-label="打包下载 ZIP">${ICONS.dl}<span class="row-dl-lbl">打包</span></button>
      <button type="button" class="row-btn more-btn" data-act="more" data-path="${esc(it.path)}" title="更多操作" aria-label="更多操作">${ICONS.more}</button>`;
  } else {
    ops = `<a class="row-btn" href="/api/download?path=${enc(it.path)}" download title="下载文件" aria-label="下载文件">${ICONS.dl}<span class="row-dl-lbl">下载</span></a>
      <button type="button" class="row-btn more-btn" data-act="more" data-path="${esc(it.path)}" title="更多操作" aria-label="更多操作">${ICONS.more}</button>`;
  }

  const selCol = it.offline
    ? `<div class="c-sel"></div>`
    : `<div class="c-sel">
        <label class="sel-hit"><input type="checkbox" class="selbox" data-sel="${esc(it.path)}" ${selected ? "checked" : ""}></label>
        <span class="mobile-check">${selected ? ICONS.check : ""}</span>
      </div>`;

  return `<div class="lrow ${selected ? "selected" : ""} ${it.offline ? "offline" : ""}" data-row-path="${esc(it.path)}">
    ${selCol}
    <div class="c-name" ${itemPrimaryActionAttrs(it)} data-path="${esc(it.path)}">
      ${listIconHTML(it)}
      <div class="name-box">${nameNode}${renamingPath === it.path && viewMode === "list" && !isMobileViewport() ? "" : subMetaHtml}</div>
    </div>
    <div class="c-size" title="${it.size_partial ? "大目录采样统计" : ""}">${esc(sizeText)}</div>
    <div class="c-time">${esc(timeText)}</div>
    <div class="c-ops">${ops}</div>
  </div>`;
}

function cardHTML(it) {
  const kind = kindOf(it.name);
  const selected = sel.has(it.path);
  const sizeText = fmtItemSize(it);
  const tu = thumbUrlOf(it, 320);
  const e = ext(it.name);
  let stageInner;
  if (tu) {
    const isSvg = e === "svg";
    stageInner = `<img class="g-thumb ${isSvg ? "g-thumb-svg" : ""}" loading="lazy" src="${tu}" alt="${esc(it.name)}" data-thumb-fallback="grid">`;
  } else {
    const [cls, ico] = fallbackIconClass(it);
    const tag = it.offline ? "已失效" : it.is_dir ? (it.mount ? "共享" : "文件夹") : (e || "文件");
    stageInner = `<div class="g-icon-lg ${cls}">${ico}</div><span class="g-ext-tag">${esc(tag)}</span>`;
  }

  const selOverlay = it.offline ? "" : `<div class="g-sel-wrap" data-sel-stop="1">
    <input type="checkbox" class="selbox" data-sel="${esc(it.path)}" ${selected ? "checked" : ""}>
    <span class="mobile-check">${selected ? ICONS.check : ""}</span>
  </div>`;

  const topRightBtn = it.offline
    ? ""
    : `<button type="button" class="g-more-btn" data-act="more" data-path="${esc(it.path)}" title="更多操作" aria-label="更多操作">${ICONS.more}</button>`;

  const footRight = it.offline
    ? (isHost ? `<button type="button" class="btn btn-sm" style="height:24px;padding:0 8px;font-size:11.5px;" data-act="unmount" data-name="${esc(it.name)}">移除</button>` : "")
    : it.is_dir
      ? `<button type="button" class="g-dl-btn" data-act="zip" data-path="${esc(it.path)}" data-name="${esc(it.name)}" title="打包下载 ZIP" aria-label="打包下载">${ICONS.dl}</button>`
      : `<a class="g-dl-btn" href="/api/download?path=${enc(it.path)}" download title="下载" aria-label="下载">${ICONS.dl}</a>`;

  return `<div class="gcard ${selected ? "selected" : ""} ${it.offline ? "offline" : ""}" data-row-path="${esc(it.path)}" ${itemPrimaryActionAttrs(it)} data-path="${esc(it.path)}">
    <div class="g-stage">
      ${stageInner}
      ${selOverlay}
      ${topRightBtn}
    </div>
    <div class="g-foot">
      <div class="g-name" title="${esc(it.name)}">${esc(it.name)}</div>
      <div class="g-meta-row">
        <span class="g-meta">${esc(sizeText)}</span>
        ${footRight}
      </div>
    </div>
  </div>`;
}

function renderEmpty() {
  if (searchQuery.trim() || filterCat !== "all") {
    return `<div class="emptybox">
      <div class="empty-icon"><svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/></svg></div>
      <p class="empty-title">没有找到匹配的文件</p>
      <p class="empty-desc">可以调整关键词、开启“子目录”全局搜索，或清除当前筛选条件。</p>
      <div class="empty-actions"><button type="button" class="btn btn-sm" id="resetFilterBtn">清除筛选</button></div>
    </div>`;
  }
  if (isWriteDisabled()) {
    return `<div class="emptybox">
      <div class="empty-icon">${ICONS.dir}</div>
      <p class="empty-title">当前目录为空</p>
      <p class="empty-desc">${curIsShare ? "主机在此本机文件夹放入文件后，页面会自动同步显示。" : "主机已开启仅下载模式，暂无可浏览文件。"}</p>
    </div>`;
  }
  return `<div class="emptybox">
    <div class="empty-card">
      <div class="empty-icon"><svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="17 8 12 3 7 8"/><line x1="12" y1="3" x2="12" y2="15"/></svg></div>
      <p class="empty-title">这里还没有文件</p>
      <p class="empty-desc">
        <span class="empty-desktop-hint">把文件或文件夹拖到窗口任意位置、按 Ctrl+V 粘贴截图，或点下方按钮上传</span>
        <span class="empty-mobile-hint">点击下方按钮选择照片或文件，即可快速传到电脑</span>
      </p>
      <div class="empty-actions">
        <button type="button" class="btn btn-primary" id="emptyUploadBtn">${ICONS.upload}<span>上传文件</span></button>
        ${isHost && cur === "" ? `<button type="button" class="btn" id="emptyMountBtn">${ICONS.mount}<span>共享本机文件夹</span></button>` : ""}
      </div>
    </div>
  </div>`;
}

function renderVisible() {
  const list = $("#list");
  if (!viewItems.length) {
    list.innerHTML = renderEmpty();
    return;
  }
  if (renamingPath && $("#renameInput") && document.activeElement === $("#renameInput")) return;

  if (viewMode === "grid") {
    let html = "";
    let gridOpen = false;
    for (const u of renderUnits) {
      if (u.type === "group") {
        if (gridOpen) { html += `</div>`; gridOpen = false; }
        html += `<div class="group-head"><span class="group-head-left">${esc(u.label)}<span class="g-cnt">(${u.count})</span></span></div><div class="grid-section">`;
        gridOpen = true;
      } else {
        if (!gridOpen) { html += `<div class="grid-section">`; gridOpen = true; }
        html += cardHTML(u.item);
      }
    }
    if (gridOpen) html += `</div>`;
    list.innerHTML = html;
    return;
  }

  // 列表视图：<= 400 项直接渲染，> 400 项使用前缀和虚拟滚动
  const totalUnits = renderUnits.length;
  if (totalUnits <= 400) {
    let html = "";
    for (const u of renderUnits) {
      if (u.type === "group") {
        html += `<div class="group-head"><span class="group-head-left">${esc(u.label)}<span class="g-cnt">(${u.count})</span></span></div>`;
      } else {
        html += rowHTML(u.item, u.inMountGroup);
      }
    }
    list.innerHTML = html;
  } else {
    const rect = list.getBoundingClientRect();
    listTop = rect.top + window.scrollY;
    const rowH = getRowHeight();
    const grpH = 34;
    const offsets = new Array(totalUnits + 1);
    offsets[0] = 0;
    for (let i = 0; i < totalUnits; i++) {
      offsets[i + 1] = offsets[i] + (renderUnits[i].type === "group" ? grpH : rowH);
    }
    const totalH = offsets[totalUnits];
    const viewTop = Math.max(0, window.scrollY - listTop - rowH * 6);
    const viewBot = Math.min(totalH, window.scrollY - listTop + window.innerHeight + rowH * 6);
    let st = 0;
    while (st < totalUnits && offsets[st + 1] < viewTop) st++;
    let en = st;
    while (en < totalUnits && offsets[en] < viewBot) en++;

    let html = offsets[st] > 0 ? `<div style="height:${offsets[st]}px"></div>` : "";
    for (let i = st; i < en; i++) {
      const u = renderUnits[i];
      if (u.type === "group") {
        html += `<div class="group-head"><span class="group-head-left">${esc(u.label)}<span class="g-cnt">(${u.count})</span></span></div>`;
      } else {
        html += rowHTML(u.item, u.inMountGroup);
      }
    }
    const tail = totalH - offsets[en];
    if (tail > 0) html += `<div style="height:${tail}px"></div>`;
    list.innerHTML = html;
  }

  if (renamingPath && viewMode === "list" && !isMobileViewport()) {
    const inp = $("#renameInput");
    if (inp) {
      inp.focus();
      const dot = inp.value.lastIndexOf(".");
      inp.setSelectionRange(0, dot > 0 ? dot : inp.value.length);
    }
  }
}

let _scrollTick = false;
window.addEventListener("scroll", () => {
  if (viewMode === "list" && renderUnits.length > 400 && !_scrollTick) {
    _scrollTick = true;
    requestAnimationFrame(() => { _scrollTick = false; renderVisible(); });
  }
}, { passive: true });
window.addEventListener("resize", () => {
  updateModeUI();
  if (!isMobileViewport() && mobileSelectMode) exitMobileSelect(false);
  if (!$("#actionMenuWrap").hidden) closeActionMenu();
});

/* ============================================================================
 * 7. 悬浮操作菜单 / 移动端 Bottom Sheet（上传菜单 & 行内 ⋯ 菜单）
 * ============================================================================ */
function openActionMenu(anchorEl, { sheetHeader = null, items = [] }) {
  const wrap = $("#actionMenuWrap");
  const menu = $("#actionMenu");
  let html = `<div class="sheet-handle"></div>`;
  if (sheetHeader) {
    html += `<div class="sheet-head">${sheetHeader}</div>`;
  }
  for (const it of items) {
    if (it.sep) { html += `<div class="menu-sep"></div>`; continue; }
    const cls = `menu-item ${it.danger ? "danger" : ""}`;
    const sub = it.sub ? `<span class="menu-item-sub">${esc(it.sub)}</span>` : "";
    if (it.href) {
      html += `<a class="${cls}" href="${it.href}" ${it.download ? "download" : ""} data-menu-idx="${it.id}">
        <span class="menu-item-ico">${it.icon}</span>
        <span class="menu-item-txt"><span class="menu-item-title">${esc(it.title)}</span>${sub}</span>
      </a>`;
    } else {
      html += `<button type="button" class="${cls}" data-menu-idx="${it.id}">
        <span class="menu-item-ico">${it.icon}</span>
        <span class="menu-item-txt"><span class="menu-item-title">${esc(it.title)}</span>${sub}</span>
      </button>`;
    }
  }
  menu.innerHTML = html;
  activeMenuContext = { items };
  wrap.hidden = false;

  if (!isMobileViewport() && anchorEl) {
    menu.style.visibility = "hidden";
    menu.style.left = "0px";
    menu.style.top = "0px";
    const rect = anchorEl.getBoundingClientRect();
    const mw = menu.offsetWidth;
    const mh = menu.offsetHeight;
    let left = rect.right - mw;
    if (left < 10) left = Math.max(10, rect.left);
    if (left + mw > window.innerWidth - 10) left = window.innerWidth - mw - 10;
    let top = rect.bottom + 6;
    if (top + mh > window.innerHeight - 10) {
      top = Math.max(10, rect.top - mh - 6);
    }
    menu.style.left = left + "px";
    menu.style.top = top + "px";
    menu.style.visibility = "visible";
  } else {
    menu.style.left = "";
    menu.style.top = "";
    menu.style.visibility = "";
  }
}

function closeActionMenu() {
  $("#actionMenuWrap").hidden = true;
  activeMenuContext = null;
}

$("#actionMenuBack").onclick = closeActionMenu;
$("#actionMenu").onclick = e => {
  const btn = e.target.closest("[data-menu-idx]");
  if (!btn || !activeMenuContext) return;
  const id = btn.dataset.menuIdx;
  const entry = activeMenuContext.items.find(x => String(x.id) === id);
  closeActionMenu();
  if (entry && typeof entry.onClick === "function") {
    e.preventDefault();
    entry.onClick();
  }
};

// 蓝色「上传 ▾」下拉菜单
function openUploadMenu(anchorEl) {
  const items = [];
  items.push({
    id: "up-file",
    icon: ICONS.upload,
    title: "上传文件",
    sub: "传到互传区，大家都能下载",
    onClick: () => $("#fileInput").click(),
  });
  if (supportsDirUpload) {
    items.push({
      id: "up-dir",
      icon: ICONS.folderUp,
      title: "上传文件夹",
      sub: "保留目录结构",
      onClick: () => $("#dirInput").click(),
    });
  }
  if (isHost && cur === "") {
    items.push({ sep: true });
    items.push({
      id: "mount-dir",
      icon: ICONS.mount,
      title: "共享本机文件夹",
      sub: "不复制文件，对方仅可查看与下载",
      onClick: () => mountPickAndAdd("dir"),
    });
    items.push({
      id: "mount-file",
      icon: ICONS.filePlus,
      title: "共享本机单文件",
      sub: "不复制，直接给对方下载",
      onClick: () => mountPickAndAdd("file"),
    });
  }
  items.push({ sep: true });
  items.push({
    id: "mkdir",
    icon: ICONS.folderPlus,
    title: "新建文件夹",
    sub: "在当前目录创建空文件夹",
    onClick: () => {
      $("#mkdirBar").hidden = false;
      $("#dirname").value = "";
      $("#dirname").focus();
    },
  });

  const sheetHeader = `<div class="f-icon fi-dir">${ICONS.upload}</div><div class="sheet-head-info"><div class="sheet-head-name">添加内容</div><div class="sheet-head-meta">${cur ? "/" + esc(cur) : "全部文件"}</div></div>`;
  openActionMenu(anchorEl, { sheetHeader, items });
}

// 行内 `⋯` 更多菜单
function openItemMoreMenu(anchorEl, itemPath) {
  const it = viewItems.find(x => x.path === itemPath) || lastItems.find(x => x.path === itemPath);
  if (!it) return;
  const kind = kindOf(it.name);
  const shared = it.path.startsWith("shares/");
  const canManageItem = !shared && canDeleteOrRename();
  const items = [];

  if (!it.is_dir && kind && !it.offline) {
    items.push({
      id: "preview",
      icon: ICONS.eye,
      title: "在线预览",
      onClick: () => openPreview(it.path, it.name),
    });
  }
  if (!it.offline) {
    items.push({
      id: "share-qr",
      icon: ICONS.qr,
      title: "扫码直下 / 分享链接",
      sub: it.is_dir ? "支持扫码浏览或直接打包下载" : "手机扫码免登直接下载",
      onClick: () => openShareLinkModal(it),
    });
    items.push({
      id: "copy-link",
      icon: ICONS.link,
      title: "复制下载直链",
      onClick: () => {
        const origin = selectedLanOrigin || location.origin;
        copyText(`${origin}/api/download?path=${enc(it.path)}`, "下载直链已复制");
      },
    });
  }
  if (it.is_dir && !it.offline && canSaveLocal) {
    items.push({
      id: "save-local",
      icon: ICONS.save,
      title: "存到本机文件夹",
      sub: "直接写入独立子文件夹，免解压",
      onClick: () => saveToLocal(it.path),
    });
  }
  if (isHost && !it.offline) {
    items.push({
      id: "open-local",
      icon: ICONS.openExt,
      title: "在电脑打开",
      onClick: () => openLocalPath(it.path),
    });
  }
  if (canManageItem) {
    items.push({
      id: "rename",
      icon: ICONS.edit,
      title: "重命名",
      onClick: () => startRename(it),
    });
    items.push({
      id: "move",
      icon: ICONS.folderMove,
      title: "移动到…",
      onClick: () => openMoveModal([it]),
    });
  }
  if (it.mount && it.path === "shares/" + it.name && isHost) {
    items.push({ sep: true });
    items.push({
      id: "unmount",
      icon: ICONS.unlink,
      title: "停止共享",
      sub: "仅移除入口，不删原文件",
      onClick: () => doUnmount(it.name),
    });
  } else if (canManageItem) {
    items.push({ sep: true });
    items.push({
      id: "delete",
      icon: ICONS.trash,
      title: "删除",
      sub: "移入回收站，可撤销",
      danger: true,
      onClick: () => requestDeleteItem(it),
    });
  }

  const sheetHeader = `${listIconHTML(it)}<div class="sheet-head-info"><div class="sheet-head-name">${esc(it.name)}</div><div class="sheet-head-meta">${esc([fmtItemSize(it), fmtTime(it.mtime)].filter(Boolean).join(" · "))}</div></div>`;
  openActionMenu(anchorEl, { sheetHeader, items });
}

$("#uploadPrimaryBtn").onclick = () => $("#fileInput").click();
$("#uploadMenuBtn").onclick = e => openUploadMenu(e.currentTarget);
$("#backRootBtn").onclick = () => load("");
$("#openOriginBtn").onclick = () => openLocalPath(cur);

/* ============================================================================
 * 8. 居中确认弹窗、重命名、删除与撤销（零跳动）
 * ============================================================================ */
function showConfirm({ title, desc, okText = "确定", danger = true, onConfirm }) {
  $("#confirmTitle").textContent = title;
  $("#confirmDesc").textContent = desc;
  const okBtn = $("#confirmOkBtn");
  okBtn.textContent = okText;
  okBtn.className = danger ? "btn btn-danger" : "btn btn-primary";
  pendingConfirmFn = onConfirm;
  $("#confirmModal").hidden = false;
  setTimeout(() => okBtn.focus(), 30);
}
function closeConfirm() {
  $("#confirmModal").hidden = true;
  pendingConfirmFn = null;
}
$("#confirmCancelBtn").onclick = closeConfirm;
$("#confirmBack").onclick = closeConfirm;
$("#confirmOkBtn").onclick = async () => {
  const fn = pendingConfirmFn;
  closeConfirm();
  if (fn) await fn();
};

async function restoreTrashIds(ids, label) {
  let ok = 0;
  for (const id of ids) {
    const r = await apiFetch("/api/trash/restore", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ trash_id: id }),
    });
    if (r.ok) ok++;
  }
  if (ok > 0) {
    toast(label ? `已恢复「${label}」` : `已恢复 ${ok} 项`, "ok");
    load(cur, { pushHash: false, preserveState: true });
  } else {
    toast("恢复失败，回收站条目可能已过期", "error");
  }
}

async function executeDeleteItem(it) {
  const fd = new FormData();
  fd.append("path", it.path);
  const r = await apiFetch("/api/delete", { method: "POST", body: fd });
  if (!r.ok) { errToast(r); return; }
  const data = await r.json().catch(() => ({}));
  sel.delete(it.path);
  await load(cur, { pushHash: false, preserveState: true });
  const tid = data.trash_id;
  if (tid) {
    toast(`已删除「${it.name}」`, "info", {
      duration: 6000,
      actionLabel: "撤销",
      onAction: () => restoreTrashIds([tid], it.name),
    });
  } else {
    toast(`已删除「${it.name}」`, "ok");
  }
}

function requestDeleteItem(it) {
  const isNonEmptyDir = it.is_dir && (it.item_count == null || it.item_count > 0);
  if (isNonEmptyDir) {
    const cntDesc = it.item_count != null ? `该文件夹包含 ${it.item_count} 项内容。` : "该文件夹内可能包含子文件。";
    showConfirm({
      title: `删除文件夹「${it.name}」？`,
      desc: `${cntDesc}删除后会移入回收站，可在 6 秒内一键撤销。`,
      okText: "删除文件夹",
      danger: true,
      onConfirm: () => executeDeleteItem(it),
    });
  } else {
    executeDeleteItem(it);
  }
}

async function doUnmount(name) {
  const fd = new FormData();
  fd.append("name", name);
  const r = await apiFetch("/api/mount-remove", { method: "POST", body: fd });
  if (r.ok) {
    toast(`已停止共享「${name}」（本机原文件未受影响）`, "ok");
    load(cur, { pushHash: false, preserveState: true });
  } else {
    errToast(r);
  }
}

function startRename(it) {
  renamingPath = it.path;
  if (viewMode === "list" && !isMobileViewport()) {
    renderVisible();
  } else {
    const inp = $("#renameModalInput");
    inp.value = it.name;
    inp.dataset.orig = it.name;
    inp.dataset.path = it.path;
    $("#renameModal").hidden = false;
    setTimeout(() => {
      inp.focus();
      const dot = inp.value.lastIndexOf(".");
      inp.setSelectionRange(0, dot > 0 ? dot : inp.value.length);
    }, 30);
  }
}

async function commitRenameValue(p, orig, rawVal) {
  const newName = rawVal.trim();
  renamingPath = null;
  $("#renameModal").hidden = true;
  if (!newName || newName === orig) { renderVisible(); return; }
  const fd = new FormData();
  fd.append("path", p);
  fd.append("name", newName);
  const r = await apiFetch("/api/rename", { method: "POST", body: fd });
  if (r.ok) {
    toast("重命名成功", "ok");
    load(cur, { pushHash: false, preserveState: true });
  } else {
    errToast(r);
    renderVisible();
  }
}

$("#renameModalCancel").onclick = () => { renamingPath = null; $("#renameModal").hidden = true; };
$("#renameModalBack").onclick = () => { renamingPath = null; $("#renameModal").hidden = true; };
$("#renameModalOk").onclick = () => {
  const inp = $("#renameModalInput");
  commitRenameValue(inp.dataset.path, inp.dataset.orig, inp.value);
};
$("#renameModalInput").onkeydown = e => {
  if (e.key === "Enter") { e.preventDefault(); $("#renameModalOk").click(); }
  if (e.key === "Escape") { e.preventDefault(); $("#renameModalCancel").click(); }
};

function parentDirOf(vpath) {
  const idx = vpath.lastIndexOf("/");
  return idx < 0 ? "" : vpath.slice(0, idx);
}

function isAllAlreadyInDir(items, targetDir) {
  return items.length > 0 && items.every(it => parentDirOf(it.path) === targetDir);
}

function renderMoveDirList() {
  const box = $("#moveDirList");
  const q = moveFilterQuery.trim().toLowerCase();
  const filtered = q
    ? moveValidDirs.filter(d => (d ? `/${d}` : "互传区根目录 /").toLowerCase().includes(q))
    : moveValidDirs;

  if (!filtered.length) {
    box.innerHTML = `<div style="padding:24px 12px;text-align:center;color:var(--muted);font-size:13px;">没有匹配的文件夹</div>`;
    $("#moveConfirmBtn").disabled = true;
    return;
  }

  box.innerHTML = filtered.map(d => {
    const active = d === moveSelectedDir;
    const sameAll = isAllAlreadyInDir(moveTargetItems, d);
    const depth = d ? Math.min(6, d.split("/").length) : 0;
    const indent = !q && depth > 1 ? (depth - 1) * 14 : 0;
    const label = d === "" ? "互传区根目录 (/)" : `/${d}`;
    const ico = d === "" ? ICONS.home : ICONS.dir;
    const tag = sameAll ? `<span class="pill pill-neutral" style="height:20px;font-size:11px;">当前所在</span>` : "";
    return `<button type="button" role="option" aria-selected="${active}" class="move-dir-item ${active ? "active" : ""}" data-move-dir="${esc(d)}" style="padding-left:${10 + indent}px;">
      <span class="move-dir-left">${ico}<span class="move-dir-path" title="${esc(label)}">${esc(label)}</span></span>
      ${tag}
    </button>`;
  }).join("");

  const canSubmit = moveValidDirs.includes(moveSelectedDir) && !isAllAlreadyInDir(moveTargetItems, moveSelectedDir);
  $("#moveConfirmBtn").disabled = !canSubmit;
}

async function openMoveModal(items) {
  const writable = (items || []).filter(it => it && !it.offline && !it.path.startsWith("shares/"));
  if (!writable.length || !canDeleteOrRename()) return;

  const reqId = ++moveReqId;
  moveTargetItems = writable;
  moveValidDirs = [];
  moveSelectedDir = "";
  moveFilterQuery = "";
  const filterInp = $("#moveFilterInput");
  filterInp.value = "";
  filterInp.hidden = true;
  $("#moveEmptyHint").hidden = true;
  $("#moveModalTitle").textContent = writable.length === 1
    ? `移动「${writable[0].name}」`
    : `移动选中的 ${writable.length} 个项目`;
  $("#moveModalSub").textContent = "选择目标文件夹（同名项目会自动添加序号后缀，不会覆盖）";
  $("#moveDirList").innerHTML = `<div style="padding:28px 12px;text-align:center;color:var(--muted);font-size:13px;">正在读取目录列表…</div>`;
  $("#moveConfirmBtn").disabled = true;
  $("#moveModal").hidden = false;

  try {
    const r = await apiFetch("/api/dirs");
    if (reqId !== moveReqId) return;
    if (!r.ok) {
      closeMoveModal();
      errToast(r);
      return;
    }
    const data = await r.json();
    if (reqId !== moveReqId) return;
    const allDirs = Array.isArray(data.dirs) ? data.dirs : [""];
    const srcDirs = writable.filter(it => it.is_dir).map(it => it.path);
    moveValidDirs = allDirs.filter(d => !srcDirs.some(sd => d === sd || d.startsWith(sd + "/")));
    if (!moveValidDirs.length) moveValidDirs = [""];

    const firstOther = moveValidDirs.find(d => !isAllAlreadyInDir(writable, d));
    moveSelectedDir = firstOther !== undefined ? firstOther : moveValidDirs[0];
    filterInp.hidden = moveValidDirs.length <= 8;
    $("#moveEmptyHint").hidden = firstOther !== undefined;
    renderMoveDirList();
  } catch {
    if (reqId === moveReqId) {
      closeMoveModal();
      toast("无法读取目录列表，请检查网络", "error");
    }
  }
}

function closeMoveModal() {
  moveReqId++;
  $("#moveModal").hidden = true;
  moveTargetItems = [];
}

async function submitMove() {
  if (!moveTargetItems.length || !moveValidDirs.includes(moveSelectedDir)) return;
  if (isAllAlreadyInDir(moveTargetItems, moveSelectedDir)) return;
  const btn = $("#moveConfirmBtn");
  btn.disabled = true;
  const targetDir = moveSelectedDir;
  const paths = moveTargetItems.map(it => it.path);
  try {
    const r = await apiFetch("/api/move", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ paths, target_dir: targetDir }),
    });
    if (!r.ok) {
      errToast(r);
      btn.disabled = false;
      return;
    }
    const res = await r.json().catch(() => ({}));
    for (const p of paths) sel.delete(p);
    closeMoveModal();
    if (mobileSelectMode) exitMobileSelect(false);
    await load(cur, { pushHash: false, preserveState: true });
    const destLabel = targetDir ? `/${targetDir}` : "互传区根目录";
    const movedCnt = res.moved != null ? res.moved : paths.length;
    let msg = `已移动 ${movedCnt} 项到「${destLabel}」`;
    if (res.renamed > 0) msg += `（${res.renamed} 项同名已自动改名）`;
    toast(msg, "ok");
  } catch {
    toast("移动请求失败，请检查网络", "error");
    btn.disabled = false;
  }
}

$("#moveDirList").onclick = e => {
  const btn = e.target.closest("[data-move-dir]");
  if (!btn) return;
  moveSelectedDir = btn.dataset.moveDir;
  renderMoveDirList();
};
$("#moveDirList").ondblclick = e => {
  const btn = e.target.closest("[data-move-dir]");
  if (!btn) return;
  moveSelectedDir = btn.dataset.moveDir;
  renderMoveDirList();
  if (!$("#moveConfirmBtn").disabled) submitMove();
};
$("#moveFilterInput").oninput = e => {
  moveFilterQuery = e.target.value;
  renderMoveDirList();
};
$("#moveModalClose").onclick = closeMoveModal;
$("#moveModalCancel").onclick = closeMoveModal;
$("#moveModalBack").onclick = closeMoveModal;
$("#moveConfirmBtn").onclick = submitMove;

/* ============================================================================
 * 9. 统一点击、排序、筛选、递归搜索与键盘快捷键
 * ============================================================================ */
function toggleSelectPath(path, checked, shiftKey = false) {
  if (shiftKey && lastCheckedPath && lastCheckedPath !== path) {
    const selectable = viewItems.filter(x => !x.offline);
    const i1 = selectable.findIndex(x => x.path === lastCheckedPath);
    const i2 = selectable.findIndex(x => x.path === path);
    if (i1 >= 0 && i2 >= 0) {
      const [lo, hi] = i1 < i2 ? [i1, i2] : [i2, i1];
      for (let i = lo; i <= hi; i++) {
        if (checked) sel.add(selectable[i].path);
        else sel.delete(selectable[i].path);
      }
      lastCheckedPath = path;
      renderVisible();
      updateBatch();
      return;
    }
  }
  if (checked) sel.add(path);
  else sel.delete(path);
  lastCheckedPath = path;
  const row = document.querySelector(`[data-row-path="${CSS.escape(path)}"]`);
  if (row) {
    row.classList.toggle("selected", checked);
    const cb = row.querySelector(".selbox");
    if (cb) cb.checked = checked;
    const mc = row.querySelector(".mobile-check");
    if (mc) mc.innerHTML = checked ? ICONS.check : "";
  }
  updateBatch();
}

function exitMobileSelect(shouldRender = true) {
  mobileSelectMode = false;
  document.body.classList.remove("mobile-selecting");
  $("#mobileSelectBtn").classList.remove("active");
  $("#mobileSelectBtn").textContent = "多选";
  sel.clear();
  updateBatch();
  if (shouldRender) renderVisible();
}

$("#mobileSelectBtn").onclick = () => {
  if (mobileSelectMode) {
    exitMobileSelect(true);
  } else {
    mobileSelectMode = true;
    document.body.classList.add("mobile-selecting");
    $("#mobileSelectBtn").classList.add("active");
    $("#mobileSelectBtn").textContent = "完成";
    renderVisible();
  }
};

document.addEventListener("click", async e => {
  // 复选框支持 Shift 连选
  const cb = e.target.closest(".selbox[data-sel]");
  if (cb) {
    toggleSelectPath(cb.dataset.sel, cb.checked, e.shiftKey);
    return;
  }
  if (mobileSelectMode) {
    const rowEl = e.target.closest("[data-row-path]");
    if (rowEl && (e.target.closest("[data-sel-stop]") || e.target.closest(".c-sel") || e.target.closest(".mobile-check"))) {
      e.preventDefault();
      const rp = rowEl.dataset.rowPath;
      const item = viewItems.find(x => x.path === rp) || lastItems.find(x => x.path === rp);
      if (item && !item.offline) toggleSelectPath(rp, !sel.has(rp), false);
      return;
    }
  } else if (e.target.closest("[data-sel-stop]") || e.target.closest(".sel-hit")) {
    return;
  }

  const sortEl = e.target.closest(".sortable");
  if (sortEl) {
    const k = sortEl.dataset.key;
    if (sortKey === k) sortAsc = !sortAsc; else { sortKey = k; sortAsc = true; }
    renderList();
    return;
  }

  const chip = e.target.closest(".chip");
  if (chip) {
    filterCat = chip.dataset.cat;
    renderFilterChips();
    renderList();
    return;
  }

  if (e.target.closest("#resetFilterBtn")) {
    clearSearchAndFilters();
    return;
  }
  if (e.target.closest("#emptyUploadBtn")) { $("#fileInput").click(); return; }
  if (e.target.closest("#emptyMountBtn")) { mountPickAndAdd("dir"); return; }
  if (e.target.closest("#renameOkBtn")) {
    const inp = $("#renameInput");
    if (inp) commitRenameValue(inp.dataset.path, inp.dataset.orig, inp.value);
    return;
  }
  if (e.target.closest("#renameCancelBtn")) { renamingPath = null; renderVisible(); return; }

  const goEl = e.target.closest("[data-go]");
  if (goEl) {
    e.preventDefault();
    load(goEl.dataset.go);
    return;
  }

  const actEl = e.target.closest("[data-act]");
  if (actEl) {
    e.preventDefault();
    e.stopPropagation();
    const act = actEl.dataset.act;
    if (act === "more") { openItemMoreMenu(actEl, actEl.dataset.path); return; }
    if (act === "unmount") { doUnmount(actEl.dataset.name); return; }
    if (act === "zip") { startZipDownload([actEl.dataset.path], actEl.dataset.name || actEl.dataset.path); return; }
    return;
  }

  // 下载链接按钮放行原生下载
  if (e.target.closest(".row-btn") || e.target.closest(".g-dl-btn")) return;

  // 点击行/卡片主体区域
  const hitEl = e.target.closest("[data-hit]");
  if (!hitEl) return;
  if (e.target.closest(".rename-wrap")) return;
  const p = hitEl.dataset.path;
  const it = viewItems.find(x => x.path === p) || lastItems.find(x => x.path === p);
  if (!it) return;

  if (mobileSelectMode) {
    e.preventDefault();
    if (!it.offline) toggleSelectPath(p, !sel.has(p), false);
    return;
  }

  const hit = hitEl.dataset.hit;
  if (hit === "offline") {
    e.preventDefault();
    toast(`路径已失效：${it.mount_source || it.name}`, "error");
  } else if (hit === "dir") {
    e.preventDefault();
    load(it.path);
  } else if (hit === "preview") {
    e.preventDefault();
    openPreview(it.path, it.name);
  } else if (hit === "download") {
    if (!e.target.closest("a[download]")) {
      e.preventDefault();
      triggerDownload("/api/download?path=" + enc(it.path));
    }
  }
});

$("#selall").onchange = e => {
  const checked = e.target.checked;
  for (const it of viewItems) {
    if (it.offline) continue;
    if (checked) sel.add(it.path);
    else sel.delete(it.path);
  }
  renderVisible();
  updateBatch();
};

function clearSearchAndFilters() {
  searchQuery = "";
  filterCat = "all";
  isRecursiveSearch = false;
  searchItems = [];
  searchTruncated = false;
  $("#searchInput").value = "";
  $("#searchClearBtn").hidden = true;
  $("#searchKbd").hidden = false;
  updateSearchScopeUI();
  renderFilterChips();
  renderList();
}

async function runRecursiveSearch(silent = false) {
  const q = searchQuery.trim();
  if (!q) {
    searchItems = [];
    searchTruncated = false;
    renderFilterChips();
    renderList();
    return;
  }
  const reqId = ++searchReqId;
  if (!silent) $("#loadingBar").hidden = false;
  try {
    const r = await apiFetch(`/api/search?q=${encodeURIComponent(q)}&path=${encodeURIComponent(cur)}`);
    if (reqId !== searchReqId) return;
    $("#loadingBar").hidden = true;
    if (!r.ok) { if (!silent) errToast(r); return; }
    const data = await r.json();
    if (reqId !== searchReqId) return;
    searchItems = data.items || [];
    searchTruncated = !!data.truncated;
    renderFilterChips();
    renderList();
  } catch {
    if (reqId === searchReqId) $("#loadingBar").hidden = true;
  }
}

$("#searchInput").oninput = e => {
  searchQuery = e.target.value;
  $("#searchClearBtn").hidden = !searchQuery;
  $("#searchKbd").hidden = !!searchQuery;
  if (isRecursiveSearch) {
    clearTimeout(searchDebounceTimer);
    searchDebounceTimer = setTimeout(() => runRecursiveSearch(false), 240);
  } else {
    renderList();
  }
};
$("#searchInput").onfocus = () => { $("#searchKbd").hidden = true; };
$("#searchInput").onblur = () => { if (!searchQuery) $("#searchKbd").hidden = false; };
$("#searchClearBtn").onclick = () => {
  searchQuery = "";
  searchItems = [];
  $("#searchInput").value = "";
  $("#searchClearBtn").hidden = true;
  $("#searchKbd").hidden = false;
  renderFilterChips();
  renderList();
  $("#searchInput").focus();
};
$("#searchScopeBtn").onclick = () => {
  isRecursiveSearch = !isRecursiveSearch;
  updateSearchScopeUI();
  if (isRecursiveSearch && searchQuery.trim()) {
    runRecursiveSearch(false);
  } else {
    searchItems = [];
    renderFilterChips();
    renderList();
  }
};
$("#exitGlobalSearchBtn").onclick = clearSearchAndFilters;

// 新建文件夹
$("#mkdirCancelBtn").onclick = () => { $("#mkdirBar").hidden = true; };
async function mkdirGo() {
  const input = $("#dirname");
  const name = input.value.trim();
  if (!name) { toast("请输入文件夹名称", "error"); input.focus(); return; }
  const fd = new FormData();
  fd.append("path", cur ? cur + "/" + name : name);
  const r = await apiFetch("/api/mkdir", { method: "POST", body: fd });
  if (r.ok) {
    input.value = "";
    $("#mkdirBar").hidden = true;
    toast(`已创建文件夹「${name}」`, "ok");
    load(cur, { pushHash: false, preserveState: true });
  } else {
    errToast(r);
  }
}
$("#mkdirConfirmBtn").onclick = mkdirGo;
$("#dirname").onkeydown = e => {
  if (e.key === "Enter") { e.preventDefault(); mkdirGo(); }
  if (e.key === "Escape") { e.preventDefault(); $("#mkdirBar").hidden = true; }
};

document.addEventListener("keydown", e => {
  if (e.target && e.target.id === "renameInput") {
    if (e.key === "Enter") { e.preventDefault(); commitRenameValue(e.target.dataset.path, e.target.dataset.orig, e.target.value); }
    if (e.key === "Escape") { e.preventDefault(); renamingPath = null; renderVisible(); }
    return;
  }
  if (e.key === "Escape") {
    if (!$("#confirmModal").hidden) { closeConfirm(); return; }
    if (!$("#actionMenuWrap").hidden) { closeActionMenu(); return; }
    if (!$("#moveModal").hidden) { closeMoveModal(); return; }
    if (!$("#renameModal").hidden) { renamingPath = null; $("#renameModal").hidden = true; return; }
    if (!$("#modal").hidden) { closeModal(); return; }
    if (!$("#shareLinkModal").hidden) { $("#shareLinkModal").hidden = true; return; }
    if (!$("#qrModal").hidden) { $("#qrModal").hidden = true; return; }
    if (!$("#settingsModal").hidden) { $("#settingsModal").hidden = true; return; }
    if (!$("#notesDrawer").hidden) { closeNotesDrawer(); return; }
    if (!$("#mkdirBar").hidden) { $("#mkdirBar").hidden = true; return; }
    if (document.activeElement === $("#searchInput") || searchQuery) {
      clearSearchAndFilters();
      $("#searchInput").blur();
    }
    return;
  }
  if (!$("#modal").hidden) {
    if (e.key === "ArrowLeft") { e.preventDefault(); stepPreview(-1); }
    if (e.key === "ArrowRight") { e.preventDefault(); stepPreview(1); }
    return;
  }
  const anyOverlay = !$("#confirmModal").hidden || !$("#moveModal").hidden || !$("#settingsModal").hidden || !$("#notesDrawer").hidden || !$("#qrModal").hidden || !$("#shareLinkModal").hidden || !$("#renameModal").hidden || authLocked;
  if (anyOverlay) return;
  const tag = (document.activeElement && document.activeElement.tagName) || "";
  if (e.key === "/" && !["INPUT", "TEXTAREA", "SELECT"].includes(tag) && !isMobileViewport()) {
    e.preventDefault();
    $("#searchInput").focus();
  }
});

/* ============================================================================
 * 10. 批量操作（仅作用于当前可见选中项 + /api/zip-ticket 票据下载 + 撤销批量删）
 * ============================================================================ */
function visibleSelectedItems() {
  return viewItems.filter(it => !it.offline && sel.has(it.path));
}

function updateBatch() {
  const visSel = visibleSelectedItems();
  const count = visSel.length;
  $("#batchbar").hidden = count === 0;
  $("#batchInfo").textContent = `已选 ${count} 项`;
  const writable = visSel.filter(it => !it.path.startsWith("shares/"));
  const canManage = canDeleteOrRename() && writable.length > 0;
  const moveBtn = $("#batchMoveBtn");
  const delBtn = $("#batchDelBtn");
  moveBtn.hidden = !canManage;
  delBtn.hidden = !canManage;
  $("#batchMoveText").textContent = writable.length < count ? `移动 (${writable.length})` : "移动到…";
  $("#batchDelText").textContent = writable.length < count ? `删除可写 (${writable.length})` : "删除";

  const selectable = viewItems.filter(it => !it.offline);
  $("#selall").checked = selectable.length > 0 && selectable.every(it => sel.has(it.path));
}

$("#batchClearBtn").onclick = () => {
  sel.clear();
  if (mobileSelectMode) exitMobileSelect(false);
  renderVisible();
  updateBatch();
};

$("#batchMoveBtn").onclick = () => {
  const targets = visibleSelectedItems().filter(it => !it.path.startsWith("shares/"));
  if (!targets.length) return;
  openMoveModal(targets);
};

$("#batchDelBtn").onclick = () => {
  const targets = visibleSelectedItems().filter(it => !it.path.startsWith("shares/"));
  if (!targets.length) return;
  const totalSel = visibleSelectedItems().length;
  const skipNote = targets.length < totalSel ? `（将自动跳过 ${totalSel - targets.length} 个只读共享项）` : "";
  showConfirm({
    title: `删除选中的 ${targets.length} 个项目？`,
    desc: `删除后会移入回收站，可在 6 秒内一键撤销。${skipNote}`,
    okText: `删除 ${targets.length} 项`,
    danger: true,
    onConfirm: async () => {
      const trashIds = [];
      let fail = 0;
      for (const it of targets) {
        const fd = new FormData();
        fd.append("path", it.path);
        const r = await apiFetch("/api/delete", { method: "POST", body: fd });
        if (r.ok) {
          const j = await r.json().catch(() => ({}));
          if (j.trash_id) trashIds.push(j.trash_id);
          sel.delete(it.path);
        } else {
          fail++;
        }
      }
      if (mobileSelectMode) exitMobileSelect(false);
      await load(cur, { pushHash: false, preserveState: true });
      const ok = targets.length - fail;
      if (trashIds.length > 0) {
        toast(fail ? `已删除 ${ok} 项，${fail} 项失败` : `已删除 ${ok} 项`, fail ? "error" : "info", {
          duration: 6000,
          actionLabel: "撤销",
          onAction: () => restoreTrashIds(trashIds),
        });
      } else if (fail) {
        toast(`删除失败 (${fail} 项)`, "error");
      }
    },
  });
};

$("#batchZipBtn").onclick = async () => {
  const targets = visibleSelectedItems();
  if (!targets.length) return;
  const btn = $("#batchZipBtn");
  btn.disabled = true;
  const label = targets.length === 1 ? targets[0].name : `${targets.length} 个项目`;
  try {
    await startZipDownload(targets.map(x => x.path), label);
  } finally {
    btn.disabled = false;
  }
};

/* ============================================================================
 * 11. 预览弹窗（防文本竞态 + 音视频降级 + 移动端滑切 & PDF 提示卡）
 * ============================================================================ */
function openPreview(p, name) {
  previewList = viewItems.filter(it => !it.is_dir && !it.offline && kindOf(it.name));
  previewIdx = previewList.findIndex(it => it.path === p);
  const item = previewIdx >= 0 ? previewList[previewIdx] : { path: p, name };
  showPreviewItem(item);
}

function stepPreview(delta) {
  if (previewList.length <= 1) return;
  previewIdx = (previewIdx + delta + previewList.length) % previewList.length;
  showPreviewItem(previewList[previewIdx]);
}

function showPreviewItem(it) {
  const kind = kindOf(it.name);
  if (!kind) return;
  if (previewAbort) { previewAbort.abort(); previewAbort = null; }
  const reqId = ++previewReqId;

  const url = "/api/preview?path=" + enc(it.path);
  const dlUrl = "/api/download?path=" + enc(it.path);
  const body = $("#modalBody");

  $("#modalTitle").textContent = it.name;
  const metaParts = [];
  if (it.size != null) metaParts.push(fmtSize(it.size));
  if (it.mtime) metaParts.push(fmtTime(it.mtime));
  $("#modalMeta").textContent = metaParts.join(" · ");
  $("#modalOpenRaw").href = url;
  $("#modalDlBtn").href = dlUrl;

  const copyBtn = $("#modalCopyBtn");
  copyBtn.hidden = kind !== "text";
  copyBtn.disabled = true;
  $("#modalCopyLbl").textContent = "加载中…";
  previewRawText = "";

  const foot = $("#modalFoot");
  if (previewList.length > 1 && previewIdx >= 0) {
    foot.hidden = false;
    $("#modalCounter").textContent = isMobileViewport()
      ? `${previewIdx + 1} / ${previewList.length}（左右滑动切换）`
      : `${previewIdx + 1} / ${previewList.length}（← → 切换）`;
  } else {
    foot.hidden = true;
  }

  const renderMediaFallback = (tipText) => {
    body.innerHTML = `<div class="media-fallback">
      <div class="f-icon fi-${kind}" style="width:52px;height:52px;border-radius:14px;">${ICONS[kind]}</div>
      <div style="font-weight:600;word-break:break-all;">${esc(it.name)}</div>
      <div style="font-size:13px;color:var(--muted);">${esc(tipText)}</div>
      <a class="btn btn-primary" href="${dlUrl}" download>${ICONS.dl}<span>直接下载</span></a>
    </div>`;
  };

  if (kind === "img") {
    body.innerHTML = `<img src="${url}" alt="${esc(it.name)}" title="点击放大 / 还原">`;
    const imgEl = body.querySelector("img");
    imgEl.onclick = e => e.target.classList.toggle("zoomed");
    imgEl.onerror = () => renderMediaFallback("浏览器暂不支持预览此图片格式，请直接下载查看。");
  } else if (kind === "video") {
    body.innerHTML = `<video src="${url}" controls autoplay playsinline></video>`;
    body.querySelector("video").onerror = () => renderMediaFallback("浏览器暂不支持此格式在线播放，请直接下载");
  } else if (kind === "audio") {
    body.innerHTML = `<div class="audio-stage">
      <div class="f-icon fi-audio" style="width:52px;height:52px;border-radius:14px;">${ICONS.audio}</div>
      <div style="font-weight:600;word-break:break-all;">${esc(it.name)}</div>
      <audio src="${url}" controls autoplay></audio>
    </div>`;
    body.querySelector("audio").onerror = () => renderMediaFallback("浏览器暂不支持此格式在线播放，请直接下载");
  } else if (kind === "pdf") {
    if (isMobileViewport() || isMobileUA) {
      body.innerHTML = `<div class="media-fallback">
        <div class="f-icon fi-pdf" style="width:54px;height:54px;border-radius:15px;">${ICONS.pdf}</div>
        <div style="font-weight:650;word-break:break-all;">${esc(it.name)}</div>
        <div style="font-size:13px;color:var(--muted);">移动浏览器内嵌 PDF 体验不佳，建议直接在新窗口打开或下载查看。</div>
        <div style="display:flex;gap:8px;flex-wrap:wrap;justify-content:center;margin-top:4px;">
          <a class="btn" href="${url}" target="_blank" rel="noopener">${ICONS.openExt}<span>新窗口打开</span></a>
          <a class="btn btn-primary" href="${dlUrl}" download>${ICONS.dl}<span>下载 PDF</span></a>
        </div>
      </div>`;
    } else {
      body.innerHTML = `<iframe src="${url}" title="${esc(it.name)}"></iframe>`;
    }
  } else {
    body.innerHTML = `<div class="text-stage"><pre>正在加载文本内容…</pre></div>`;
    const ctrl = new AbortController();
    previewAbort = ctrl;
    apiFetch(url, { signal: ctrl.signal }).then(async r => {
      if (reqId !== previewReqId) return;
      if (!r.ok) {
        let m = `加载失败 (${r.status})`;
        try { m = (await r.json()).detail || m; } catch {}
        body.innerHTML = `<div class="text-stage"><pre>${esc(m)}</pre></div>`;
        return;
      }
      const truncated = r.headers.get("X-Preview-Truncated") === "1";
      const txt = await r.text();
      if (reqId !== previewReqId) return;
      previewRawText = txt;
      copyBtn.disabled = false;
      $("#modalCopyLbl").textContent = "复制内容";
      const stage = document.createElement("div");
      stage.className = "text-stage";
      if (truncated) {
        const note = document.createElement("div");
        note.className = "trunc-note";
        note.textContent = "该文件大于 2 MB，此处仅展示前 2 MB 内容，请点击右上角「下载」查看完整文件。";
        stage.appendChild(note);
      }
      const pre = document.createElement("pre");
      pre.textContent = txt;
      stage.appendChild(pre);
      body.innerHTML = "";
      body.appendChild(stage);
    }).catch(err => {
      if (err && err.name === "AbortError") return;
      if (reqId !== previewReqId) return;
      body.innerHTML = `<div class="text-stage"><pre>网络异常，无法加载预览内容。</pre></div>`;
    });
  }
  $("#modal").hidden = false;
}

function closeModal() {
  if (previewAbort) { previewAbort.abort(); previewAbort = null; }
  previewReqId++;
  $("#modal").hidden = true;
  $("#modalBody").innerHTML = "";
}
$("#modalClose").onclick = closeModal;
$("#modalBack").onclick = closeModal;
$("#modalPrevBtn").onclick = () => stepPreview(-1);
$("#modalNextBtn").onclick = () => stepPreview(1);
$("#modalCopyBtn").onclick = () => {
  if (!$("#modalCopyBtn").disabled) copyText(previewRawText, "文本内容已复制");
};

// 移动端预览手指左右滑动切换
let touchStartX = 0, touchStartY = 0;
$("#modalBody").addEventListener("touchstart", e => {
  if (e.touches.length !== 1) return;
  const img = $("#modalBody img.zoomed");
  if (img) return;
  touchStartX = e.touches[0].clientX;
  touchStartY = e.touches[0].clientY;
}, { passive: true });
$("#modalBody").addEventListener("touchend", e => {
  if (!touchStartX || e.changedTouches.length !== 1 || previewList.length <= 1) return;
  const img = $("#modalBody img.zoomed");
  if (img) return;
  const dx = e.changedTouches[0].clientX - touchStartX;
  const dy = e.changedTouches[0].clientY - touchStartY;
  touchStartX = 0; touchStartY = 0;
  if (Math.abs(dx) > 55 && Math.abs(dx) > Math.abs(dy) * 1.4) {
    stepPreview(dx < 0 ? 1 : -1);
  }
}, { passive: true });

/* ============================================================================
 * 12. 逐文件上传队列（POST /api/upload-raw，并发度 2，ETA，支持追加与空目录）
 * ============================================================================ */
const UPLOAD_CONCURRENCY = 2;
const uploadState = {
  queue: [],
  active: new Set(),
  totalCount: 0,
  doneCount: 0,
  failCount: 0,
  renamedCount: 0,
  skippedHidden: 0,
  totalBytes: 0,
  doneBytes: 0,
  samples: [],
  running: false,
  canceled: false,
};

function showProgress(label, pct, meta, cancellable) {
  const box = $("#progress");
  box.hidden = false;
  $("#progressLabel").textContent = label;
  $("#progressFill").style.width = Math.max(0, Math.min(100, pct)) + "%";
  $("#progressMeta").textContent = meta || "";
  $("#cancelProgBtn").hidden = !cancellable;
}
function hideProgress() {
  $("#progress").hidden = true;
  $("#cancelProgBtn").hidden = true;
}

function updateUploadProgressUI() {
  const st = uploadState;
  let inflightLoaded = 0;
  let activeName = "";
  for (const task of st.active) {
    inflightLoaded += task.loaded || 0;
    if (!activeName) activeName = task.file.name;
  }
  const loaded = Math.min(st.totalBytes, st.doneBytes + inflightLoaded);
  const now = performance.now();
  st.samples.push([now, loaded]);
  while (st.samples.length > 2 && now - st.samples[0][0] > 2500) st.samples.shift();

  let speed = 0;
  if (st.samples.length >= 2) {
    const dt = (now - st.samples[0][0]) / 1000;
    const db = loaded - st.samples[0][1];
    if (dt > 0.08 && db >= 0) speed = db / dt;
  }
  const pct = st.totalBytes > 0
    ? Math.round((loaded / st.totalBytes) * 100)
    : (st.totalCount > 0 ? Math.round((st.doneCount / st.totalCount) * 100) : 0);
  const eta = speed > 100 ? fmtEta(Math.max(0, st.totalBytes - loaded) / speed) : "";
  const title = st.totalCount === 1
    ? `上传中：${activeName || "文件"}`
    : `上传中 (${Math.min(st.doneCount + 1, st.totalCount)}/${st.totalCount})：${activeName || "准备中…"}`;
  const metaParts = [`${fmtSize(loaded)} / ${fmtSize(st.totalBytes)}`];
  if (speed > 0) metaParts.push(`${fmtSize(speed)}/s`);
  if (eta) metaParts.push(eta);
  metaParts.push(`${pct}%`);
  showProgress(title, pct, metaParts.join(" · "), true);
}

function resetUploadState() {
  uploadState.queue = [];
  uploadState.active.clear();
  uploadState.totalCount = 0;
  uploadState.doneCount = 0;
  uploadState.failCount = 0;
  uploadState.renamedCount = 0;
  uploadState.skippedHidden = 0;
  uploadState.totalBytes = 0;
  uploadState.doneBytes = 0;
  uploadState.samples = [];
  uploadState.running = false;
  uploadState.canceled = false;
}

function finishUploadBatch() {
  const { doneCount, failCount, renamedCount, skippedHidden, canceled } = uploadState;
  resetUploadState();
  busy = saveLocalState.active;
  hideProgress();
  if (canceled) {
    toast(doneCount > 0 ? `已取消上传（已完成 ${doneCount} 个文件）` : "已取消上传");
  } else if (failCount > 0) {
    toast(`上传完成：成功 ${doneCount} 个，失败 ${failCount} 个`, "error");
  } else if (doneCount > 0) {
    let msg = `已上传 ${doneCount} 个文件`;
    if (renamedCount) msg += `（${renamedCount} 个同名已自动改名）`;
    if (skippedHidden) msg += `，跳过 ${skippedHidden} 个系统保留项`;
    toast(msg, "ok");
  }
  if (doneCount > 0) load(cur, { pushHash: false, preserveState: true });
}

function pumpUploadQueue() {
  const st = uploadState;
  if (st.canceled) {
    if (st.active.size === 0) finishUploadBatch();
    return;
  }
  while (st.active.size < UPLOAD_CONCURRENCY && st.queue.length > 0) {
    const task = st.queue.shift();
    st.active.add(task);
    runSingleUpload(task);
  }
  if (st.active.size === 0 && st.queue.length === 0 && st.running) {
    finishUploadBatch();
  }
}

function runSingleUpload(task) {
  const url = `/api/upload-raw?dir=${encodeURIComponent(task.dir)}&rel=${encodeURIComponent(task.relPath)}`;
  const xhr = apiXhr("POST", url);
  task.xhr = xhr;

  xhr.upload.onprogress = e => {
    if (e.lengthComputable) {
      task.loaded = e.loaded;
      updateUploadProgressUI();
    }
  };
  xhr.onload = () => {
    uploadState.active.delete(task);
    uploadState.doneBytes += task.size;
    if (xhr.status >= 200 && xhr.status < 300) {
      uploadState.doneCount++;
      try {
        const res = JSON.parse(xhr.responseText);
        if (res.renamed === true || (Array.isArray(res.renamed) && res.renamed.length > 0)) {
          uploadState.renamedCount++;
        }
      } catch {}
    } else if (xhr.status === 401) {
      uploadState.canceled = true;
      uploadState.queue = [];
      for (const a of uploadState.active) if (a.xhr) a.xhr.abort();
      showAuthGate();
      return;
    } else {
      uploadState.failCount++;
    }
    updateUploadProgressUI();
    pumpUploadQueue();
  };
  xhr.onerror = () => {
    uploadState.active.delete(task);
    uploadState.doneBytes += task.size;
    uploadState.failCount++;
    updateUploadProgressUI();
    pumpUploadQueue();
  };
  xhr.onabort = () => {
    uploadState.active.delete(task);
    pumpUploadQueue();
  };
  xhr.send(task.file);
  updateUploadProgressUI();
}

const zipDlState = {
  preparing: false,
  active: false,
  ticket: "",
  name: "",
  prepAbort: null,
  timer: null,
  samples: [],
  lastSentBytes: 0,
  lastAdvanceAt: 0,
  inFlightPoll: false,
};

const saveLocalState = {
  active: false,
  canceled: false,
  abortCtrl: null,
};

function stopZipProgressPolling(hideUi = false) {
  if (zipDlState.timer) {
    clearInterval(zipDlState.timer);
    zipDlState.timer = null;
  }
  zipDlState.preparing = false;
  zipDlState.active = false;
  zipDlState.ticket = "";
  zipDlState.name = "";
  zipDlState.prepAbort = null;
  zipDlState.samples = [];
  zipDlState.inFlightPoll = false;
  if (hideUi && !uploadState.running && !saveLocalState.active) {
    hideProgress();
  }
}

async function cancelActiveZipDownload() {
  const ticket = zipDlState.ticket;
  const prepAbort = zipDlState.prepAbort;
  stopZipProgressPolling(true);
  if (prepAbort) {
    try { prepAbort.abort(); } catch {}
  }
  if (ticket) {
    try {
      await apiFetch(`/api/zip-cancel/${encodeURIComponent(ticket)}`, { method: "POST" });
    } catch {}
  }
  toast("已取消打包下载");
}

async function startZipDownload(paths, labelHint = "") {
  if (!paths || !paths.length) return;
  if (zipDlState.preparing) {
    toast("正在准备打包，请稍候…");
    return;
  }
  const label = labelHint || (paths.length === 1 ? (paths[0].split("/").pop() || "文件夹") : `${paths.length} 个项目`);

  if (uploadState.running || saveLocalState.active) {
    zipDlState.preparing = true;
    toast(uploadState.running ? "正在上传文件，已直接触发浏览器打包下载" : "正在保存文件夹，已直接触发浏览器打包下载");
    try {
      const r = await apiFetch("/api/zip-ticket", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ paths }),
      });
      if (!r.ok) { errToast(r); return; }
      const data = await r.json();
      if (data.single_file_url) {
        triggerDownload(data.single_file_url);
      } else if (data.url) {
        triggerDownload(data.url);
      } else {
        toast("打包链接生成失败", "error");
      }
    } catch {
      toast("打包请求失败，请检查网络", "error");
    } finally {
      zipDlState.preparing = false;
    }
    return;
  }

  stopZipProgressPolling(false);
  const prepAbort = new AbortController();
  zipDlState.preparing = true;
  zipDlState.active = true;
  zipDlState.prepAbort = prepAbort;
  showProgress("正在准备打包：" + label, 0, "统计目录文件中…", true);

  let data;
  try {
    const r = await apiFetch("/api/zip-ticket", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ paths }),
      signal: prepAbort.signal,
    });
    if (!zipDlState.active) return;
    if (!r.ok) {
      stopZipProgressPolling(true);
      errToast(r);
      return;
    }
    data = await r.json();
  } catch (err) {
    if (err && err.name === "AbortError") return;
    stopZipProgressPolling(true);
    toast("打包请求失败，请检查网络", "error");
    return;
  }

  if (!zipDlState.active) {
    if (data && data.ticket) {
      apiFetch(`/api/zip-cancel/${encodeURIComponent(data.ticket)}`, { method: "POST" }).catch(() => {});
    }
    return;
  }

  zipDlState.preparing = false;
  zipDlState.prepAbort = null;

  if (data.single_file_url) {
    stopZipProgressPolling(true);
    triggerDownload(data.single_file_url);
    toast("已开始下载文件", "ok");
    return;
  }

  if (!data.url) {
    stopZipProgressPolling(true);
    toast("打包链接生成失败", "error");
    return;
  }

  if (!data.ticket) {
    stopZipProgressPolling(true);
    triggerDownload(data.url);
    toast(`已开始打包下载 ${data.count || paths.length} 项`, "ok");
    return;
  }

  const ticket = data.ticket;
  const zipName = data.name || (label.endsWith(".zip") ? label : `${label}.zip`);
  const initTotal = Number(data.total_bytes) || 0;
  const now = performance.now();
  zipDlState.ticket = ticket;
  zipDlState.name = zipName;
  zipDlState.samples = [[now, 0]];
  zipDlState.lastSentBytes = 0;
  zipDlState.lastAdvanceAt = now;
  zipDlState.inFlightPoll = false;

  const initMeta = initTotal > 0
    ? `0 B / ${fmtSize(initTotal)} · 0%`
    : (data.file_count != null ? `共 ${data.file_count} 个文件 · 0%` : "0%");
  showProgress(`正在打包下载：${zipName}`, 0, initMeta, true);
  triggerDownload(data.url);

  const pollOnce = async () => {
    if (!zipDlState.active || zipDlState.ticket !== ticket || zipDlState.inFlightPoll) return;
    if (uploadState.running || saveLocalState.active) {
      stopZipProgressPolling(false);
      return;
    }
    zipDlState.inFlightPoll = true;
    try {
      const pr = await apiFetch(`/api/zip-progress/${encodeURIComponent(ticket)}`);
      if (!zipDlState.active || zipDlState.ticket !== ticket) return;
      if (pr.status === 404) {
        stopZipProgressPolling(true);
        return;
      }
      if (!pr.ok) return;
      const p = await pr.json();
      if (!zipDlState.active || zipDlState.ticket !== ticket) return;

      const curName = p.name || zipName;
      const sent = Math.max(0, Number(p.sent_bytes) || 0);
      const total = Math.max(0, Number(p.total_bytes ?? initTotal) || 0);
      const tNow = performance.now();

      if (sent > zipDlState.lastSentBytes) {
        zipDlState.lastSentBytes = sent;
        zipDlState.lastAdvanceAt = tNow;
      }

      zipDlState.samples.push([tNow, sent]);
      while (zipDlState.samples.length > 2 && tNow - zipDlState.samples[0][0] > 2800) {
        zipDlState.samples.shift();
      }

      let speedBytes = 0;
      if (zipDlState.samples.length >= 2) {
        const dt = (tNow - zipDlState.samples[0][0]) / 1000;
        const db = sent - zipDlState.samples[0][1];
        if (dt > 0.08 && db > 0) speedBytes = db / dt;
      }

      if (p.status === "canceled") {
        stopZipProgressPolling(true);
        toast("已取消打包下载");
        return;
      }

      if (p.status === "failed") {
        stopZipProgressPolling(true);
        toast("打包失败：文件无法读取或已发生变化，请重新选择下载。", "error");
        return;
      }

      if (p.status === "done") {
        const doneTotal = total > 0 ? total : sent;
        const doneMeta = doneTotal > 0 ? `${fmtSize(doneTotal)} / ${fmtSize(doneTotal)} · 100%` : "100%";
        showProgress(`正在打包下载：${curName}`, 100, doneMeta, false);
        stopZipProgressPolling(true);
        toast(`打包传输完成：${curName}`, "ok");
        return;
      }

      if (tNow - zipDlState.lastAdvanceAt > 20000) {
        stopZipProgressPolling(true);
        return;
      }

      const pct = total > 0
        ? Math.min(100, Math.round((sent / total) * 100))
        : (p.file_count > 0 ? Math.min(99, Math.round(((p.files_done || 0) / p.file_count) * 100)) : 0);
      const metaParts = total > 0
        ? [`${fmtSize(sent)} / ${fmtSize(total)}`]
        : [sent > 0 ? fmtSize(sent) : "0 B"];
      if (speedBytes > 0) metaParts.push(`${fmtSize(speedBytes)}/s`);
      const eta = (total > sent && speedBytes > 100) ? fmtEta((total - sent) / speedBytes) : "";
      if (eta) metaParts.push(eta);
      metaParts.push(`${pct}%`);
      showProgress(`正在打包下载：${curName}`, pct, metaParts.join(" · "), true);
    } catch {
      // 忽略偶发轮询网络异常
    } finally {
      zipDlState.inFlightPoll = false;
    }
  };

  zipDlState.timer = setInterval(pollOnce, 350);
}

$("#cancelProgBtn").onclick = () => {
  if (uploadState.running) {
    uploadState.canceled = true;
    uploadState.queue = [];
    for (const task of [...uploadState.active]) {
      if (task.xhr) task.xhr.abort();
    }
    if (uploadState.active.size === 0) finishUploadBatch();
    return;
  }
  if (saveLocalState.active) {
    saveLocalState.canceled = true;
    if (saveLocalState.abortCtrl) {
      try { saveLocalState.abortCtrl.abort(); } catch {}
    }
    return;
  }
  if (zipDlState.active) {
    cancelActiveZipDownload();
  }
};

const INTERNAL_NAMES = new Set([".", "..", ".sharedock_trash", ".trash", ".thumbs"]);
function isInternalSegment(seg) {
  if (!seg) return true;
  const s = seg.trim();
  if (!s || INTERNAL_NAMES.has(s)) return true;
  if (s.startsWith(".sdpart_") || s.startsWith(".sharedock_")) return true;
  return false;
}

async function createEmptyDirs(emptyDirs, targetDir) {
  let created = 0;
  for (const rel of emptyDirs) {
    const segs = rel.split("/").filter(Boolean);
    if (!segs.length || segs.some(isInternalSegment)) continue;
    const fullPath = targetDir ? `${targetDir}/${segs.join("/")}` : segs.join("/");
    const fd = new FormData();
    fd.append("path", fullPath);
    try {
      const r = await apiFetch("/api/mkdir", { method: "POST", body: fd });
      if (r.ok) created++;
    } catch {}
  }
  return created;
}

async function enqueueUploads(entries, emptyDirs = []) {
  if (isWriteDisabled()) {
    toast(curIsShare ? "当前为只读共享目录，请先返回全部文件" : "主机已开启仅下载模式，无法上传", "error");
    return;
  }
  let skipped = 0;
  const clean = entries.filter(item => {
    const segs = (item.relPath || item.file.name).split("/").filter(Boolean);
    if (!segs.length || segs.some(isInternalSegment)) { skipped++; return false; }
    return true;
  });
  const targetDir = cur;

  if (emptyDirs.length > 0) {
    const created = await createEmptyDirs(emptyDirs, targetDir);
    if (!clean.length) {
      if (created > 0) {
        toast(`已创建 ${created} 个空文件夹`, "ok");
        load(cur, { pushHash: false, preserveState: true });
      } else if (skipped) {
        toast("所选内容均为系统保留项，已跳过", "error");
      }
      return;
    }
  }

  if (!clean.length) {
    toast(skipped ? "所选文件均为系统保留项，已跳过" : "没有可上传的文件", "error");
    return;
  }

  if (zipDlState.active) {
    stopZipProgressPolling(false);
  }
  const wasRunning = uploadState.running;
  if (!wasRunning) {
    resetUploadState();
    uploadState.running = true;
    uploadState.samples.push([performance.now(), 0]);
  }
  uploadState.skippedHidden += skipped;
  for (const item of clean) {
    const sz = item.file.size || 0;
    uploadState.totalCount++;
    uploadState.totalBytes += sz;
    uploadState.queue.push({
      file: item.file,
      relPath: item.relPath || item.file.name,
      dir: targetDir,
      size: sz,
      loaded: 0,
      xhr: null,
    });
  }
  busy = true;
  if (wasRunning) {
    toast(`已追加 ${clean.length} 个文件到上传队列`, "info");
  }
  updateUploadProgressUI();
  pumpUploadQueue();
  $("#fileInput").value = "";
  $("#dirInput").value = "";
}

$("#fileInput").onchange = e => {
  const files = [...e.target.files].map(file => ({ file, relPath: file.name }));
  if (files.length) enqueueUploads(files);
};
$("#dirInput").onchange = e => {
  const files = [...e.target.files].map(file => ({ file, relPath: file.webkitRelativePath || file.name }));
  if (files.length) enqueueUploads(files);
};

// 递归读取拖拽的文件与空文件夹
async function collectDroppedItems(dataTransfer) {
  const items = [...(dataTransfer.items || [])];
  const entries = items.map(it => it.webkitGetAsEntry && it.webkitGetAsEntry()).filter(Boolean);
  if (!entries.length) {
    return {
      files: [...(dataTransfer.files || [])].map(file => ({ file, relPath: file.name })),
      emptyDirs: [],
    };
  }
  const files = [];
  const emptyDirs = [];
  async function walk(entry, prefix) {
    if (!entry.name || isInternalSegment(entry.name)) return;
    if (entry.isFile) {
      await new Promise(resolve => {
        entry.file(file => {
          files.push({ file, relPath: prefix ? `${prefix}/${entry.name}` : entry.name });
          resolve();
        }, () => resolve());
      });
    } else if (entry.isDirectory) {
      const reader = entry.createReader();
      const nextPrefix = prefix ? `${prefix}/${entry.name}` : entry.name;
      const children = [];
      while (true) {
        const batch = await new Promise(resolve => reader.readEntries(resolve, () => resolve([])));
        if (!batch.length) break;
        for (const ch of batch) children.push(ch);
      }
      const visibleChildren = children.filter(c => c.name && !isInternalSegment(c.name));
      if (!visibleChildren.length) {
        emptyDirs.push(nextPrefix);
      } else {
        for (const child of visibleChildren) await walk(child, nextPrefix);
      }
    }
  }
  for (const en of entries) await walk(en, "");
  return { files, emptyDirs };
}

let dragDepth = 0;
window.addEventListener("dragenter", e => {
  if (authLocked || isWriteDisabled() || !e.dataTransfer || !e.dataTransfer.types.includes("Files")) return;
  e.preventDefault();
  dragDepth++;
  $("#dropOverlayDesc").textContent = cur ? `将上传到目录：/${cur}` : "文件与文件夹将保存到互传区根目录";
  $("#dropOverlay").hidden = false;
});
window.addEventListener("dragover", e => {
  if (authLocked || isWriteDisabled() || !e.dataTransfer || !e.dataTransfer.types.includes("Files")) return;
  e.preventDefault();
});
window.addEventListener("dragleave", () => {
  if (authLocked || isWriteDisabled()) return;
  dragDepth = Math.max(0, dragDepth - 1);
  if (dragDepth === 0) $("#dropOverlay").hidden = true;
});
window.addEventListener("drop", async e => {
  if (!e.dataTransfer || !e.dataTransfer.types.includes("Files")) return;
  e.preventDefault();
  dragDepth = 0;
  $("#dropOverlay").hidden = true;
  if (authLocked || isWriteDisabled()) {
    toast(curIsShare ? "当前为只读共享目录，无法上传" : "主机已开启仅下载模式，无法上传", "error");
    return;
  }
  const { files, emptyDirs } = await collectDroppedItems(e.dataTransfer);
  if (files.length || emptyDirs.length) enqueueUploads(files, emptyDirs);
});

// Ctrl+V：粘贴文件/截图直接上传；粘贴纯文本提示一键发到「传文字」
window.addEventListener("paste", e => {
  if (authLocked || !e.clipboardData) return;
  const el = document.activeElement;
  const tag = (el && el.tagName) || "";
  if (["INPUT", "TEXTAREA", "SELECT"].includes(tag) || (el && el.isContentEditable)) return;

  const files = [...(e.clipboardData.files || [])];
  if (files.length) {
    if (isWriteDisabled()) {
      toast(curIsShare ? "当前为只读共享目录，无法上传" : "仅下载模式下无法上传", "error");
      return;
    }
    e.preventDefault();
    const now = new Date();
    const pad = v => String(v).padStart(2, "0");
    const stamp = `${now.getFullYear()}${pad(now.getMonth() + 1)}${pad(now.getDate())}-${pad(now.getHours())}${pad(now.getMinutes())}${pad(now.getSeconds())}`;
    const prepared = files.map((f, idx) => {
      if (f.name && f.name !== "image.png") return { file: f, relPath: f.name };
      const suf = (f.type && f.type.split("/")[1]) || "png";
      const name = `粘贴截图-${stamp}${files.length > 1 ? "-" + (idx + 1) : ""}.${suf}`;
      return { file: new File([f], name, { type: f.type }), relPath: name };
    });
    enqueueUploads(prepared);
    return;
  }

  const txt = (e.clipboardData.getData("text/plain") || "").trim();
  if (txt && (isHost || !guestReadonly)) {
    e.preventDefault();
    if (!$("#notesDrawer").hidden) {
      $("#noteInput").value = txt;
      $("#noteInput").focus();
      return;
    }
    const preview = txt.length > 26 ? txt.slice(0, 26) + "…" : txt;
    toast(`已检测到剪贴板文字：“${preview}”`, "info", {
      duration: 6000,
      actionLabel: "发到传文字",
      onAction: async () => {
        const ok = await sendNoteText(txt);
        if (ok) toast("已发送到传文字", "ok");
      },
    });
  }
});

/* ============================================================================
 * 13. 单文件/目录扫码直下弹窗（POST /api/share-link）
 * ============================================================================ */
function renderShareLinkQR() {
  const origin = selectedLanOrigin || location.origin;
  const fullUrl = origin + shareLinkShortPath;
  $("#shareLinkUrl").textContent = fullUrl;
  $("#shareLinkQr").innerHTML = QR.toSVG(fullUrl);
}

function updateShareDirToggleUI() {
  document.querySelectorAll("#shareDirModeToggle .seg-btn").forEach(btn => {
    const isDl = btn.dataset.dirDl === "1";
    btn.classList.toggle("active", isDl === shareLinkDownload);
  });
}

async function refreshShareLink(it, downloadMode, openModal = false) {
  const reqId = ++shareLinkReqId;
  try {
    const r = await apiFetch("/api/share-link", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ path: it.path, download: downloadMode }),
    });
    if (reqId !== shareLinkReqId) return;
    if (!r.ok) { errToast(r); return; }
    const data = await r.json();
    if (reqId !== shareLinkReqId) return;
    shareLinkShortPath = data.url_path || `/s/${data.code}`;
    $("#shareLinkTitle").textContent = it.name;
    if (!it.is_dir) {
      $("#shareLinkSub").textContent = "扫码下载；启用访问码时需先验证，短链重启失效";
    } else if (downloadMode) {
      $("#shareLinkSub").textContent = "扫码下载 ZIP；启用访问码时需先验证，短链重启失效";
    } else {
      $("#shareLinkSub").textContent = "扫码浏览文件夹；启用访问码时需先验证，短链重启失效";
    }
    renderShareLinkQR();
    if (openModal) $("#shareLinkModal").hidden = false;
  } catch {
    if (reqId === shareLinkReqId) toast("生成分享链接失败", "error");
  }
}

async function openShareLinkModal(it) {
  shareLinkItem = it;
  shareLinkDownload = !it.is_dir;
  $("#shareDirModeToggle").hidden = !it.is_dir;
  if (it.is_dir) updateShareDirToggleUI();
  await refreshShareLink(it, shareLinkDownload, true);
}

$("#shareDirModeToggle").onclick = e => {
  const btn = e.target.closest(".seg-btn[data-dir-dl]");
  if (!btn || !shareLinkItem || !shareLinkItem.is_dir) return;
  const wantDl = btn.dataset.dirDl === "1";
  if (wantDl === shareLinkDownload) return;
  shareLinkDownload = wantDl;
  updateShareDirToggleUI();
  refreshShareLink(shareLinkItem, shareLinkDownload, false);
};

$("#shareLinkCopyBtn").onclick = () => {
  const url = (selectedLanOrigin || location.origin) + shareLinkShortPath;
  copyText(url, "分享短链已复制");
};
$("#shareLinkClose").onclick = () => { shareLinkReqId++; $("#shareLinkModal").hidden = true; };
$("#shareLinkBack").onclick = () => { shareLinkReqId++; $("#shareLinkModal").hidden = true; };

/* ============================================================================
 * 14. 快捷传文字抽屉（GET/POST /api/notes, POST /api/notes/delete）
 * ============================================================================ */
function updateNotesComposerUI() {
  const ro = !isHost && guestReadonly;
  $("#notesComposeWrap").hidden = ro;
  $("#notesRoBanner").hidden = !ro;
}

function updateNotesBadge() {
  const badge = $("#notesBadge");
  const n = notesData.length;
  if (n > 0) {
    badge.hidden = false;
    badge.textContent = n > 99 ? "99+" : String(n);
    badge.classList.toggle("unread", notesUnread);
  } else {
    badge.hidden = true;
    badge.classList.remove("unread");
  }
}

function renderNoteBody(text) {
  const re = /(https?:\/\/[^\s<>"'`]+)/g;
  let html = "", last = 0, m;
  while ((m = re.exec(text)) !== null) {
    if (m.index > last) html += esc(text.slice(last, m.index));
    let url = m[1];
    let trail = "";
    while (/[.,;:!?)\]}>，。；：！？】）]$/.test(url)) {
      trail = url.slice(-1) + trail;
      url = url.slice(0, -1);
    }
    if (url) {
      html += `<a class="note-link" href="${esc(url)}" target="_blank" rel="noopener noreferrer">${esc(url)}</a>`;
    }
    if (trail) html += esc(trail);
    last = m.index + m[0].length;
  }
  if (last < text.length) html += esc(text.slice(last));
  return html;
}

function renderNotesList() {
  const box = $("#notesList");
  if (!notesData.length) {
    box.innerHTML = `<div class="notes-empty">还没有文字记录<br><span style="font-size:12px;opacity:.8;">在这里输入或粘贴链接、验证码，同一局域网设备实时可见。</span></div>`;
    return;
  }
  const canDel = canDeleteOrRename();
  box.innerHTML = notesData.map(n => {
    const rolePill = n.is_host
      ? `<span class="pill pill-accent" style="height:19px;font-size:10.5px;">本机</span>`
      : `<span class="pill pill-neutral" style="height:19px;font-size:10.5px;">访客</span>`;
    const delBtn = canDel
      ? `<button type="button" class="note-act-btn danger" data-note-del="${esc(n.id)}">删除</button>`
      : "";
    return `<article class="note-item">
      <div class="note-meta">
        <div class="note-meta-left">${rolePill}<span>${esc(fmtTime(n.created_at))}</span></div>
        <div class="note-actions">
          <button type="button" class="note-act-btn" data-note-copy="${esc(n.id)}">复制</button>
          ${delBtn}
        </div>
      </div>
      <p class="note-text">${renderNoteBody(n.text || "")}</p>
    </article>`;
  }).join("");
}

async function fetchNotes(fromSSE = false) {
  if (authLocked) return;
  try {
    const r = await apiFetch("/api/notes");
    if (!r.ok) return;
    const data = await r.json();
    const prevTopId = notesData.length ? notesData[0].id : null;
    const nextNotes = data.notes || [];
    if (fromSSE && $("#notesDrawer").hidden && nextNotes.length && nextNotes[0].id !== prevTopId) {
      notesUnread = true;
    }
    notesData = nextNotes;
    updateNotesBadge();
    if (!$("#notesDrawer").hidden) renderNotesList();
  } catch {}
}

async function sendNoteText(text) {
  const cleaned = text.trim();
  if (!cleaned) return false;
  const r = await apiFetch("/api/notes", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ text: cleaned }),
  });
  if (!r.ok) { errToast(r); return false; }
  await fetchNotes(false);
  return true;
}

function openNotesDrawer() {
  notesUnread = false;
  updateNotesBadge();
  updateNotesComposerUI();
  renderNotesList();
  $("#notesDrawer").hidden = false;
  fetchNotes(false);
  if (isHost || !guestReadonly) setTimeout(() => $("#noteInput").focus(), 40);
}
function closeNotesDrawer() { $("#notesDrawer").hidden = true; }

$("#notesBtn").onclick = openNotesDrawer;
$("#notesClose").onclick = closeNotesDrawer;
$("#notesBack").onclick = closeNotesDrawer;

$("#noteSendBtn").onclick = async () => {
  const inp = $("#noteInput");
  const txt = inp.value.trim();
  if (!txt) { inp.focus(); return; }
  const btn = $("#noteSendBtn");
  btn.disabled = true;
  try {
    if (await sendNoteText(txt)) {
      inp.value = "";
      toast("已发送", "ok");
    }
  } finally {
    btn.disabled = false;
  }
};
$("#noteInput").onkeydown = e => {
  if ((e.ctrlKey || e.metaKey) && e.key === "Enter") {
    e.preventDefault();
    $("#noteSendBtn").click();
  }
};
$("#notesList").onclick = async e => {
  const copyBtn = e.target.closest("[data-note-copy]");
  if (copyBtn) {
    const item = notesData.find(x => x.id === copyBtn.dataset.noteCopy);
    if (item) copyText(item.text, "文字已复制");
    return;
  }
  const delBtn = e.target.closest("[data-note-del]");
  if (delBtn) {
    const id = delBtn.dataset.noteDel;
    const r = await apiFetch("/api/notes/delete", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ id }),
    });
    if (r.ok) {
      notesData = notesData.filter(x => x.id !== id);
      updateNotesBadge();
      renderNotesList();
    } else {
      errToast(r);
    }
  }
};

/* ============================================================================
 * 15. 主机设置弹窗、打开本机目录、挂载共享、存本机、退出服务
 * ============================================================================ */
function setSelectedGuestMode(mode) {
  const valid = ["full", "upload_download", "readonly"].includes(mode) ? mode : "full";
  document.querySelectorAll("#setGuestMode .perm-card").forEach(card => {
    const m = card.dataset.guestMode;
    const active = m === valid;
    card.classList.toggle("active", active);
    const radio = card.querySelector('input[type="radio"]');
    if (radio) radio.checked = active;
  });
}

function getSelectedGuestMode() {
  const checked = document.querySelector('#setGuestMode input[name="guest_mode"]:checked');
  return checked ? checked.value : "full";
}

$("#setGuestMode").addEventListener("change", e => {
  if (e.target && e.target.name === "guest_mode") {
    setSelectedGuestMode(e.target.value);
  }
});

async function loadHostTrash() {
  const items = $("#settingsTrashItems");
  items.textContent = "加载中…";
  try {
    const r = await apiFetch("/api/trash");
    if (!r.ok) { items.textContent = "暂时无法读取回收站。"; return; }
    const data = await r.json();
    items.replaceChildren();
    if (!data.items.length) { items.textContent = "回收站为空。"; return; }
    for (const entry of data.items) {
      const row = document.createElement("p");
      const desc = document.createElement("span");
      desc.textContent = `${entry.orig_rel}（${new Date(entry.deleted_at * 1000).toLocaleString()}） `;
      desc.title = entry.share_dir;
      const restore = document.createElement("button");
      restore.className = "btn btn-sm";
      restore.type = "button";
      restore.textContent = "恢复";
      restore.onclick = async () => {
        restore.disabled = true;
        try {
          const result = await apiFetch("/api/trash/restore", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ trash_id: entry.trash_id }),
          });
          if (!result.ok) { await errToast(result); return; }
          const restored = await result.json();
          toast(`已恢复「${restored.name}」到原接收目录`, "ok");
          await loadHostTrash();
          await load(cur, { pushHash: false, preserveState: true });
        } catch { toast("无法恢复，请检查连接并重试。", "error"); }
        finally { restore.disabled = false; }
      };
      row.append(desc, restore);
      items.append(row);
    }
  } catch { items.textContent = "暂时无法读取回收站。"; }
}

$("#settingsTrashBtn").onclick = async () => {
  const items = $("#settingsTrashItems");
  items.hidden = !items.hidden;
  $("#settingsTrashBtn").setAttribute("aria-expanded", String(!items.hidden));
  if (!items.hidden) await loadHostTrash();
};

async function openSettingsModal() {
  if (!isHost) return;
  const r = await apiFetch("/api/settings");
  if (!r.ok) { errToast(r); return; }
  const cfg = await r.json();
  const mode = cfg.guest_mode || (cfg.guest_readonly ? "readonly" : "full");
  setSelectedGuestMode(mode);
  $("#setAccessPin").value = cfg.access_pin || "";
  pendingShareDir = cfg.share_dir || "";
  $("#setShareDirText").textContent = pendingShareDir || "默认目录 (~/.sharedock/files)";
  $("#settingsTrashItems").hidden = true;
  $("#settingsTrashBtn").setAttribute("aria-expanded", "false");
  $("#settingsModal").hidden = false;
}

$("#settingsBtn").onclick = openSettingsModal;
$("#settingsClose").onclick = () => { $("#settingsModal").hidden = true; };
$("#settingsBack").onclick = () => { $("#settingsModal").hidden = true; };
$("#settingsCancelBtn").onclick = () => { $("#settingsModal").hidden = true; };

$("#genPinBtn").onclick = () => {
  const digits = String(Math.floor(100000 + Math.random() * 900000));
  $("#setAccessPin").value = digits;
};
$("#clearPinBtn").onclick = () => { $("#setAccessPin").value = ""; };
$("#openShareDirBtn").onclick = () => openLocalPath("");
$("#pickShareDirBtn").onclick = async () => {
  const btn = $("#pickShareDirBtn");
  btn.disabled = true;
  try {
    const r = await apiFetch("/api/settings-pick-dir", { method: "POST" });
    if (!r.ok) { errToast(r); return; }
    const data = await r.json();
    if (data.path) {
      pendingShareDir = data.path;
      $("#setShareDirText").textContent = pendingShareDir;
    }
  } finally {
    btn.disabled = false;
  }
};

$("#settingsSaveBtn").onclick = async () => {
  const btn = $("#settingsSaveBtn");
  btn.disabled = true;
  const mode = getSelectedGuestMode();
  const payload = {
    guest_mode: mode,
    guest_readonly: mode === "readonly",
    access_pin: $("#setAccessPin").value.trim(),
    share_dir: pendingShareDir,
  };
  try {
    const r = await apiFetch("/api/settings", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    if (!r.ok) { errToast(r); return; }
    $("#settingsModal").hidden = true;
    toast("设置已保存", "ok");
    await fetchLanInfo();
    await load(cur, { pushHash: false, preserveState: true });
  } finally {
    btn.disabled = false;
  }
};

async function openLocalPath(vpath) {
  const r = await apiFetch("/api/open-local", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ path: vpath || "" }),
  });
  if (!r.ok) errToast(r);
}

async function mountPickAndAdd(mode = "dir") {
  const label = mode === "file" ? "文件" : "文件夹";
  const ownProg = !uploadState.running && !saveLocalState.active && !zipDlState.active;
  if (ownProg) showProgress(`请在系统窗口中选择要共享的本机${label}…`, 100, "等待选择", false);
  try {
    const r = await apiFetch(`/api/mount-pick?mode=${encodeURIComponent(mode)}`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ mode }),
    });
    if (!r.ok) { errToast(r); return; }
    const { path } = await r.json();
    if (!path) { toast("已取消选择"); return; }
    const fd = new FormData();
    fd.append("path", path);
    const r2 = await apiFetch("/api/mount-add", { method: "POST", body: fd });
    if (r2.ok) {
      const res = await r2.json();
      toast(res.existed ? `已在共享列表中（${res.name}）` : `已添加本机共享「${res.name}」`, "ok");
      load("", { pushHash: false, preserveState: true });
    } else {
      errToast(r2);
    }
  } finally {
    if (ownProg && !uploadState.running && !saveLocalState.active && !zipDlState.active) hideProgress();
  }
}

async function entryExistsInLocalDir(dirHandle, name) {
  try {
    await dirHandle.getDirectoryHandle(name, { create: false });
    return true;
  } catch (e) {
    if (e && e.name === "TypeMismatchError") return true;
    if (e && e.name !== "NotFoundError") throw e;
  }
  try {
    await dirHandle.getFileHandle(name, { create: false });
    return true;
  } catch (e) {
    if (e && e.name === "TypeMismatchError") return true;
    if (e && e.name !== "NotFoundError") throw e;
  }
  return false;
}

async function saveToLocal(vpath) {
  if (saveLocalState.active) {
    toast("正在保存到本机文件夹，请稍候…");
    return;
  }
  if (uploadState.running) {
    toast("请等待当前上传完成后再保存到本机文件夹");
    return;
  }
  let dest;
  try { dest = await window.showDirectoryPicker({ mode: "readwrite" }); }
  catch { return; }

  if (zipDlState.active) stopZipProgressPolling(false);
  const rawLeaf = vpath.split("/").filter(Boolean).pop() || "ShareDock文件夹";

  showProgress(`正在准备保存：${rawLeaf}`, 0, "读取目录结构中…", false);
  const r = await apiFetch("/api/tree?path=" + encodeURIComponent(vpath));
  if (!r.ok) {
    hideProgress();
    errToast(r);
    return;
  }
  const { items = [] } = await r.json();
  const dirs = items.filter(x => x.is_dir);
  const files = items.filter(x => !x.is_dir);

  let finalFolderName = rawLeaf;
  let suffix = 1;
  try {
    while (await entryExistsInLocalDir(dest, finalFolderName)) {
      finalFolderName = `${rawLeaf} (${suffix++})`;
    }
  } catch (e) {
    hideProgress();
    toast("无法访问所选本机目录: " + (e.message || e), "error");
    return;
  }

  const abortCtrl = new AbortController();
  saveLocalState.active = true;
  saveLocalState.canceled = false;
  saveLocalState.abortCtrl = abortCtrl;
  busy = true;

  try {
    const rootDir = await dest.getDirectoryHandle(finalFolderName, { create: true });
    const handles = new Map();
    handles.set("", rootDir);

    const ensureSubdir = async (relDir) => {
      if (!relDir) return rootDir;
      if (handles.has(relDir)) return handles.get(relDir);
      let h = rootDir;
      let acc = "";
      for (const seg of relDir.split("/").filter(Boolean)) {
        acc = acc ? `${acc}/${seg}` : seg;
        if (handles.has(acc)) {
          h = handles.get(acc);
        } else {
          h = await h.getDirectoryHandle(seg, { create: true });
          handles.set(acc, h);
        }
      }
      return h;
    };

    for (const d of dirs) {
      if (saveLocalState.canceled) break;
      await ensureSubdir(d.path);
    }

    if (!files.length) {
      toast(`已保存空文件夹「${finalFolderName}」到本机`, "ok");
      return;
    }

    const totalBytes = files.reduce((sum, f) => sum + (Number(f.size) || 0), 0);
    let loadedBytes = 0;
    let doneFiles = 0;
    const samples = [[performance.now(), 0]];
    let lastUiAt = 0;

    const updateSaveUI = (curFile, force = false) => {
      const now = performance.now();
      if (!force && now - lastUiAt < 80) return;
      lastUiAt = now;
      samples.push([now, loadedBytes]);
      while (samples.length > 2 && now - samples[0][0] > 2500) samples.shift();

      let speedBytes = 0;
      if (samples.length >= 2) {
        const dt = (now - samples[0][0]) / 1000;
        const db = loadedBytes - samples[0][1];
        if (dt > 0.08 && db > 0) speedBytes = db / dt;
      }

      const pct = totalBytes > 0
        ? Math.min(100, Math.round((loadedBytes / totalBytes) * 100))
        : Math.min(100, Math.round((doneFiles / files.length) * 100));
      const title = `正在保存到本机 (${Math.min(doneFiles + 1, files.length)}/${files.length})：${curFile || finalFolderName}`;
      const metaParts = totalBytes > 0
        ? [`${fmtSize(loadedBytes)} / ${fmtSize(totalBytes)}`]
        : [`${doneFiles} / ${files.length}`];
      if (speedBytes > 0) metaParts.push(`${fmtSize(speedBytes)}/s`);
      const eta = (totalBytes > loadedBytes && speedBytes > 100)
        ? fmtEta((totalBytes - loadedBytes) / speedBytes)
        : "";
      if (eta) metaParts.push(eta);
      metaParts.push(`${pct}%`);
      showProgress(title, pct, metaParts.join(" · "), true);
    };

    updateSaveUI(files[0].path, true);

    const SAVE_CONCURRENCY = 3;
    let cursor = 0;
    let firstErr = null;

    const worker = async () => {
      while (!saveLocalState.canceled && !firstErr) {
        const idx = cursor++;
        if (idx >= files.length) break;
        const f = files[idx];
        let writable = null;
        let reader = null;
        try {
          const cut = f.path.lastIndexOf("/");
          const parentRel = cut < 0 ? "" : f.path.slice(0, cut);
          const fileName = cut < 0 ? f.path : f.path.slice(cut + 1);
          const parent = await ensureSubdir(parentRel);
          const fh = await parent.getFileHandle(fileName, { create: true });
          const resp = await apiFetch("/api/download?path=" + enc(vpath + "/" + f.path), {
            signal: abortCtrl.signal,
          });
          if (!resp.ok) throw new Error("下载失败: " + f.path);
          writable = await fh.createWritable();
          if (resp.body && typeof resp.body.getReader === "function") {
            reader = resp.body.getReader();
            while (true) {
              const { done: rDone, value } = await reader.read();
              if (rDone) break;
              if (saveLocalState.canceled) throw new DOMException("Aborted", "AbortError");
              if (value && value.byteLength) {
                await writable.write(value);
                loadedBytes += value.byteLength;
                updateSaveUI(f.path, false);
              }
            }
            await writable.close();
            writable = null;
          } else {
            const blob = await resp.blob();
            if (saveLocalState.canceled) throw new DOMException("Aborted", "AbortError");
            await writable.write(blob);
            await writable.close();
            writable = null;
            loadedBytes += blob.size || (Number(f.size) || 0);
          }
          doneFiles++;
          updateSaveUI(f.path, true);
        } catch (err) {
          if (reader) { try { await reader.cancel(); } catch {} }
          if (writable) { try { await writable.abort(); } catch {} }
          if (saveLocalState.canceled || (err && err.name === "AbortError")) break;
          if (!firstErr) {
            firstErr = err;
            try { abortCtrl.abort(); } catch {}
          }
          break;
        }
      }
    };

    await Promise.all(Array.from({ length: Math.min(SAVE_CONCURRENCY, files.length) }, () => worker()));

    if (saveLocalState.canceled) {
      toast(doneFiles > 0 ? `已取消保存（已写入 ${doneFiles} 个文件）` : "已取消保存到本机");
    } else if (firstErr) {
      toast("保存失败: " + (firstErr.message || firstErr), "error");
    } else {
      toast(`已保存「${finalFolderName}」（共 ${doneFiles} 个文件）到本机`, "ok");
    }
  } catch (e) {
    if (!saveLocalState.canceled) {
      toast("保存失败: " + (e.message || e), "error");
    }
  } finally {
    saveLocalState.active = false;
    saveLocalState.canceled = false;
    saveLocalState.abortCtrl = null;
    busy = uploadState.running;
    if (!uploadState.running) hideProgress();
  }
}

$("#shutdownBtn").onclick = () => {
  showConfirm({
    title: "退出 ShareDock 服务？",
    desc: "退出后，局域网内其他设备将无法继续访问当前页面和共享文件。",
    okText: "确认退出",
    danger: true,
    onConfirm: async () => {
      closeSSE();
      try { await apiFetch("/api/shutdown", { method: "POST" }); } catch {}
      document.body.innerHTML = `<div class="bye-page"><div class="bye-card">
        <div class="bye-ico"><svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 2v10"/><path d="M18.4 6.6a9 9 0 1 1-12.77.04"/></svg></div>
        <h2>ShareDock 服务已安全退出</h2>
        <p>你可以关闭这个浏览器标签页；如需再次使用，重新启动 ShareDock 即可。</p>
      </div></div>`;
    },
  });
};

/* ============================================================================
 * 16. SSE 自动实时同步（files / notes / settings + 自动重连 + visibility 同步）
 * ============================================================================ */
function closeSSE() {
  clearTimeout(sseRetryTimer);
  clearTimeout(sseFilesTimer);
  if (sseSource) {
    try { sseSource.close(); } catch {}
    sseSource = null;
  }
}

function handleSSEInit(raw) {
  let msg;
  try { msg = JSON.parse(raw); } catch { return; }
  if (!msg || typeof msg.v !== "number") return;
  const hadPrev = lastEventVer >= 0;
  const missed = hadPrev && msg.v > lastEventVer;
  lastEventVer = Math.max(lastEventVer, msg.v);
  if (missed && !authLocked) {
    if (!renamingPath && !uploadState.running) {
      load(cur, { pushHash: false, preserveState: true, silent: true });
    }
    fetchNotes(true);
  }
}

function handleSSEPayload(raw) {
  let msg;
  try { msg = JSON.parse(raw); } catch { return; }
  if (!msg || typeof msg.v !== "number") return;
  if (msg.kind === "init") { handleSSEInit(raw); return; }
  if (msg.v <= lastEventVer) return;
  lastEventVer = msg.v;

  const kind = msg.kind || "files";
  if (kind === "files") {
    if (renamingPath || uploadState.running) return;
    clearTimeout(sseFilesTimer);
    sseFilesTimer = setTimeout(() => {
      if (!authLocked && !renamingPath && !uploadState.running) {
        load(cur, { pushHash: false, preserveState: true, silent: true });
      }
    }, 280);
  } else if (kind === "notes") {
    fetchNotes(true);
  } else if (kind === "settings") {
    fetchLanInfo().then(info => {
      if (info && info.auth_required && !info.authenticated) {
        showAuthGate();
      } else if (!authLocked && !renamingPath) {
        load(cur, { pushHash: false, preserveState: true, silent: true });
      }
    });
  }
}

function connectSSE() {
  if (authLocked || typeof EventSource === "undefined") return;
  closeSSE();
  const es = new EventSource("/api/events");
  sseSource = es;
  es.addEventListener("init", e => {
    sseRetryMs = 2000;
    handleSSEInit(e.data);
  });
  es.addEventListener("change", e => {
    sseRetryMs = 2000;
    handleSSEPayload(e.data);
  });
  es.onmessage = e => {
    sseRetryMs = 2000;
    handleSSEPayload(e.data);
  };
  es.onerror = () => {
    if (es.readyState === EventSource.CLOSED) {
      sseSource = null;
      clearTimeout(sseRetryTimer);
      sseRetryTimer = setTimeout(() => {
        sseRetryMs = Math.min(12000, sseRetryMs * 1.6);
        connectSSE();
      }, sseRetryMs);
    }
  };
}

document.addEventListener("visibilitychange", () => {
  if (!document.hidden && !authLocked) {
    if (!renamingPath && !uploadState.running) {
      load(cur, { pushHash: false, preserveState: true, silent: true });
    }
    fetchNotes(true);
    if (!sseSource || sseSource.readyState === EventSource.CLOSED) connectSSE();
  }
});

/* ============================================================================
 * 17. 启动初始化
 * ============================================================================ */
async function initApp() {
  setViewMode(viewMode);
  const info = await fetchLanInfo();
  if (info && info.auth_required && !info.authenticated) {
    showAuthGate();
    return;
  }
  hideAuthGate();
  const pendingShare = /^#share=([A-Za-z0-9]{6})$/.exec(location.hash);
  if (info && pendingShare) {
    history.replaceState(null, "", location.pathname + location.search);
    location.assign("/s/" + pendingShare[1]);
    return;
  }
  await Promise.all([
    load(pathFromHash(), { pushHash: false }),
    fetchNotes(false),
  ]);
  connectSSE();
}

initApp();
})();
</script>
</body>
</html>"""
