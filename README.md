# JSON(C) · Winc 的 JSON / JSONC 语言支持

JSON(C) 为 Winc 提供 JSON 和 JSONC 诊断、Schema 校验、补全、悬停和 13 个代码片段。
插件使用独立的 `vscode-json-language-server`，无需 VS Code。详见[使用指南](plugins/cle2ment.json-lsp/README.zh-CN.md)。

[下载 ZIP](https://github.com/Cle2ment/winc-json-lsp/releases/latest) ·
[提交 Issue](https://github.com/Cle2ment/winc-json-lsp/issues/new/choose) ·
[贡献指南](CONTRIBUTING.md) · [行为准则](CODE_OF_CONDUCT.md) · [安全报告](SECURITY.md)

## 安装

1. 使用 Winc 0.3.798 或更高版本。从 [GitHub Releases](https://github.com/Cle2ment/winc-json-lsp/releases/latest) 下载 `cle2ment.json-lsp-<版本>.zip`（不是 `Source code`），在「设置 → 插件 → 添加插件」中选择 ZIP 压缩包。
2. 启用插件，核对并批准对应的程序权限。Winc 从服务器根目录逐级向上查找 `node_modules/.bin`，再查找 `PATH`。仅批准可信项目中的程序。
3. **已有服务器可跳过此步。** 本地缺少服务器时可点击「安装」。先安装 Node.js 和 npm，再确认全局安装。Winc 会在安装成功后重新查找服务器。远程项目或不希望授予插件 npm 权限的用户，可自行在目标主机运行：

   ```sh
   npm install --global --ignore-scripts --no-audit --no-fund vscode-langservers-extracted@4.10.0
   ```

   该包包含多个语言服务器，可能替换已有的全局版本。插件不会在打开文件或保存时自动安装。
   手动修改 `PATH` 后请重启 Winc。

Windows 默认使用 npm 的 `.cmd` 入口。只有独立 `.exe` 时，在插件设置的「Windows 语言服务器入口」选择 `Windows (.exe)`，不使用 npm 安装。macOS 和 Linux 使用无后缀命令。

也可以从 Git 地址 `https://github.com/Cle2ment/winc-json-lsp` 安装插件。
开发时登记 `plugins/cle2ment.json-lsp/` 为开发插件，不要同时加载已安装版。
本仓库按 [Winc Registry 规范](https://github.com/DEEIX-AI/winc-registry/blob/main/docs/plugins/README.zh-CN.md) 组织；GitHub Release 与插件目录收录是独立流程。

**从自定义命令切换：** 用户的 `lsp.commands.json` 和 `lsp.commands.jsonc`
优先于对应的插件命令。先备份，再仅移除要交给插件的键。不要用空数组代替删除，
它表示禁用语言服务。要回退，禁用插件并恢复备份。若旧命令负责按文件名关联
Schema，切换前请先阅读[关联方式和限制](plugins/cle2ment.json-lsp/README.zh-CN.md)。

### Installation in English

For Winc 0.3.798+, add the release ZIP under Settings → Plugins. If the server is missing,
use the confirmed npm installer on a local machine or run the command above.
See the [English guide](plugins/cle2ment.json-lsp/README.md) or
[繁體中文說明](plugins/cle2ment.json-lsp/README.zh-Hant.md).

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

需要 Winc 0.3.798 或更高版本、Python 3.9+ 和 `PATH` 中的默认语言服务器（Windows 为 `.cmd`）。
从仓库根目录运行以下检查，不生成安装包：

```sh
winc plugin check plugins/cle2ment.json-lsp
python -B -m unittest discover -s tests
```

测试直接验证清单、片段、翻译和 stdio 协议，不会执行安装命令，也不替代 Winc 的界面和权限测试。
Windows 上如 `winc` 未显示结果，可在 PowerShell 中使用 `& "$env:LOCALAPPDATA\Programs\winc\winc.exe"` 代替 `winc`。

## 参与贡献

欢迎用中文或英文提问、报告问题、改进翻译或提交代码。请先阅读[贡献指南](CONTRIBUTING.md)
和[行为准则](CODE_OF_CONDUCT.md)，PR 的目标分支是 `master`。发现安全漏洞请
[私密报告](https://github.com/Cle2ment/winc-json-lsp/security/advisories/new)，不要公开复现细节。

## 发布

Pull Request 和 `master` 分支推送会运行 Winc 检查和语言服务测试，不发布安装包。
发版时更新 `plugins/cle2ment.json-lsp/plugin.json` 的 `version` 和 `CHANGELOG.md`，提交后
推送同版本的标签（例如清单版本 `1.1.0` 对应 `v1.1.0`）。

```sh
git tag -a v1.1.0 -m "JSON(C) 1.1.0"
git push --atomic origin master refs/tags/v1.1.0
```

[GitHub Actions](https://github.com/Cle2ment/winc-json-lsp/actions/workflows/release.yml)
核对标签与清单版本，检查和测试通过后，在运行器临时目录打包并将 ZIP 附到对应的
GitHub Release。不要在仓库根目录生成或存放 ZIP。补发使用当前目录结构的已有标签时，从 `master` 手动运行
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
