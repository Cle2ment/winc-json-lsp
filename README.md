# JSON(C) · Winc 的 JSON / JSONC 语言支持

`cle2ment.json-lsp` 为 Winc 0.3.601 及以上版本声明 JSON 和 JSONC 语言服务。
插件只包含清单、翻译、代码片段和说明。它调用本机的 `vscode-json-language-server`，
不依赖 VS Code，也不会自动下载程序。

[下载 ZIP](https://github.com/Cle2ment/winc-json-lsp/releases/latest) ·
[提交 Issue](https://github.com/Cle2ment/winc-json-lsp/issues/new/choose) ·
[贡献指南](CONTRIBUTING.md) · [行为准则](CODE_OF_CONDUCT.md) · [安全报告](SECURITY.md)

## 安装

1. 已有语言服务器时不必重复安装。插件从语言服务器根目录开始，逐级向上查找
   `node_modules/.bin`，再查找 Winc 的 `PATH`。若两处都没有，可安装 Node.js 后执行：

   ```sh
   npm install --global vscode-langservers-extracted@4.10.0
   ```

2. 修改 `PATH` 后完全退出并重新启动 Winc。打开「设置 → 插件 → 社区插件」，
   刷新后搜索 `winc-json-lsp`，选择 `Cle2ment/winc-json-lsp`，安装 `cle2ment.json-lsp`。
   如果列表中未显示，使用「添加插件 → 从 Git 地址安装」，输入：

   ```text
   https://github.com/Cle2ment/winc-json-lsp
   ```

3. 启用插件，核对并批准 JSON 语言服务器的运行权限。若 Winc 询问是否运行项目内的
   程序，请先确认项目可信。插件不申请通用进程权限。

**Windows 从 0.1.0 升级：** 旧版的无后缀命令会被 Winc 解析成 `.exe`，
即使终端能找到 npm 的 `.cmd` 也可能无法启动。从 0.2.0 起默认使用 `.cmd`，升级后请批准
新增的 `vscode-json-language-server.cmd` 权限。若仅有同名 `.exe`，在插件设置的
「Windows 语言服务器入口」选择 `Windows (.exe)`。macOS 和 Linux 仍使用无后缀命令。

离线安装：从 [最新 Release](https://github.com/Cle2ment/winc-json-lsp/releases/latest)
下载 `cle2ment.json-lsp-<版本>.zip`（不是 GitHub 自动生成的 `Source code`），
然后通过「添加插件 → 选择 ZIP 压缩包」安装。
开发调试时，直接登记 `cle2ment.json-lsp/` 为开发插件，不要同时加载两份。

**从自定义命令切换：** 用户的 `lsp.commands.json` 和 `lsp.commands.jsonc`
优先于对应的插件命令。先备份，再仅移除要交给插件的键。不要用空数组代替删除，
它表示禁用语言服务。要回退，禁用插件并恢复备份。若旧命令负责按文件名关联
Schema，切换前请先阅读[关联方式和限制](https://github.com/Cle2ment/winc-json-lsp/blob/HEAD/cle2ment.json-lsp/OVERVIEW.md)。

### Installation in English

Use an existing server in `node_modules/.bin` or on Winc's `PATH`, or install
Node.js and run the npm command above. Restart Winc after changing `PATH`.
Search Community Plugins for `winc-json-lsp`, or install from the Git URL above.
Enable `cle2ment.json-lsp` and approve the server. Windows defaults to npm's `.cmd`;
choose `.exe` in plugin settings if needed. Only approve project tools you trust.

## 在 Winc 中验证

把下面的内容分别保存为 `demo.json` 和 `demo.jsonc`，确认后者的语言为
`JSON with Comments`。只有前者应报告注释错误。

```jsonc
{
  // JSONC 允许注释
  "enabled": true
}
```

再用下面的内容替换 `demo.json`。联网时，`name` 应提示类型需要是字符串。
悬停在键名上查看说明；在对象内另起一行尝试补全 `scripts`。

```json
{
  "$schema": "https://www.schemastore.org/package.json",
  "name": 42
}
```

## 本地检查

从仓库根目录执行。离线测试需要 Python 3.9+ 和在 `PATH` 中的默认语言服务器
（Windows 使用 `.cmd`）。测试核对各平台的启动声明，再直接验证 stdio 协议；
它不会自动执行项目内的程序，也不代替 Winc 界面的加载和权限测试。

```sh
winc plugin check cle2ment.json-lsp
python -B tests/test_json_language_server.py
```

Windows 上如 `winc` 启动器未显示检查结果，可在 PowerShell 中直接调用
`& "$env:LOCALAPPDATA\Programs\winc\winc.exe" plugin check cle2ment.json-lsp`。

## 参与贡献

欢迎用中文或英文提问、报告问题、改进翻译或提交代码。请先阅读[贡献指南](CONTRIBUTING.md)
和[行为准则](CODE_OF_CONDUCT.md)，PR 的目标分支是 `master`。发现安全漏洞请
[私密报告](https://github.com/Cle2ment/winc-json-lsp/security/advisories/new)，不要公开复现细节。

## 发布

Pull Request 和 `master` 分支推送会运行 Winc 检查和语言服务测试，不发布安装包。
发版时更新 `cle2ment.json-lsp/plugin.json` 的 `version` 和 `CHANGELOG.md`，提交后
推送同版本的标签（例如清单版本 `0.2.3` 对应 `v0.2.3`）。

```sh
git tag -a v0.2.3 -m "JSON(C) 0.2.3"
git push --atomic origin master refs/tags/v0.2.3
```

[GitHub Actions](https://github.com/Cle2ment/winc-json-lsp/actions/workflows/release.yml)
核对标签与清单版本，检查和测试通过后，在运行器临时目录打包并将 ZIP 附到对应的
GitHub Release。无需在本地生成或提交 ZIP。补发已有标签时，从 `master` 手动运行
工作流并填写标签名；工作流使用该标签下的源码，不覆盖已有同名附件。

## 许可证

Copyright © 2026 Cle2ment and JSON(C) contributors.

本项目采用 [GNU 通用公共许可证第 3 版或任何后续版本](LICENSE)
（`GPL-3.0-or-later`）。你可以按许可证条款使用、修改和再分发本项目。本项目不提供担保。
Winc 和独立安装的语言服务器不随插件分发，各自适用其自身的许可证。

JSON(C) is free software under the GNU General Public License, version 3 or
(at your option) any later version. It is distributed without any warranty.

参考：[Winc 插件手册 §18](https://winc.si/zh-cn/manual/plugins/) ·
[清单 Schema](https://winc.si/schema/plugin.schema.json) ·
[独立语言服务器](https://github.com/hrsh7th/vscode-langservers-extracted)
