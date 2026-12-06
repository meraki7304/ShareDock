# ShareDock · 局域网文件共享

在 Windows 上共享选定的文件或文件夹，让同一局域网里的设备用浏览器访问。

## 下载

从 [GitHub Releases](https://github.com/meraki7304/ShareDock/releases/latest) 下载 Windows x64 版 `ShareDock.exe`。

## 备份和恢复

- 默认应用数据在用户主目录下的 `~/.sharedock`。备份 `config.json`、`mounts.json`、`notes.json` 与 `trash-roots.json` 时，请将备份作为私有文件保存。
- 如果接收目录设在外部位置，另行备份该目录。挂载共享只记录源文件位置，不复制其内容。回收站和备份不是一回事。
- 主机可在「共享设置 → 查看回收站」中恢复最近 24 小时的删除项。恢复会写回原接收目录；如果原目录所在的磁盘暂时不可用，请重新连接后再试。
- 设置访问码后，普通下载和扫码短链都需要验证；短链不会在程序重启后保留。

## 回归测试

安装项目依赖和 `httpx` 后，运行 `python -m unittest discover -s tests -v`。测试只使用临时目录和进程内 HTTP 客户端。

## 云端打包和正式发布

- 推送普通分支只运行 Windows x64 回归测试，不打包、不发版。
- 如需试包，工作流进入默认分支后，在 Actions → ShareDock CI 中手动运行。成功后下载 `sharedock-windows-x64` 产物，内含 `ShareDock.exe` 和 SHA-256 校验文件；试包不会发布 Release。
- 正式发布时，先合入 `main`，再为 `main` 上的提交推送新的稳定标签（例如 `v1.2.3`）。工作流通过测试、打包、EXE 启动检查和校验和复核后，才自动发布同名 Release。预发布标签不会发布，已有 Release（含草稿）不会被覆盖。
