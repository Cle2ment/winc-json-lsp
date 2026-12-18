# JSON(C) · Winc 的 JSON / JSONC 语言支持

<p align="center"><a href="README.md">简体中文</a> · <a href="README.en.md">English</a> · <a href="README.fr.md">Français</a></p>

JSON(C) 为 Winc 提供语法诊断、JSON Schema 校验、补全、悬停说明和 13 个代码片段。它使用独立的 `vscode-json-language-server`，无需安装 VS Code。

[插件市场收录记录](https://github.com/DEEIX-AI/winc-registry/blob/main/plugins/cle2ment.json-lsp.toml) · [下载 ZIP](https://github.com/Cle2ment/winc-json-lsp/releases/latest) · [提交 Issue](https://github.com/Cle2ment/winc-json-lsp/issues/new/choose)

使用指南：[简体中文](plugins/cle2ment.json-lsp/README.zh-CN.md) · [English](plugins/cle2ment.json-lsp/README.md) · [繁體中文](plugins/cle2ment.json-lsp/README.zh-Hant.md)

## 安装

1. 在 Winc 0.3.798 或更高版本的插件市场中搜索 `cle2ment.json-lsp`。也可以从 [GitHub Releases](https://github.com/Cle2ment/winc-json-lsp/releases/latest) 下载插件 ZIP（不要选 `Source code`），在「设置 → 插件 → 添加插件」中选择该文件。
2. 启用插件，核对并批准所需的程序权限。Winc 从语言服务器根目录逐级向上查找 `node_modules/.bin`，再查找 `PATH`。仅批准可信项目中的程序。
3. **已有服务器可跳过此步。** 本地缺少服务器时，先安装 Node.js 和 npm，再点击「安装」并确认全局安装。Winc 会在安装成功后重新查找服务器。对于远程项目，或不希望授予插件 npm 权限时，可在目标主机手动运行：

   ```sh
   npm install --global --ignore-scripts --no-audit --no-fund vscode-langservers-extracted@4.10.0
   ```

   该包包含多个语言服务器，可能替换已有的全局版本。插件不会在打开文件或保存时自动安装。手动修改 `PATH` 后请重启 Winc。

Windows 默认使用 npm 的 `.cmd` 入口。若只有独立的 `.exe`，请在插件设置的「Windows 语言服务器入口」选择 `Windows (.exe)`，无需通过 npm 安装。macOS 和 Linux 使用无后缀命令。

也可以从 Git 地址 `https://github.com/Cle2ment/winc-json-lsp` 安装。开发时登记 `plugins/cle2ment.json-lsp/` 为开发插件，不要同时加载已安装版。

**从自定义命令切换：** Winc 的 `lsp.commands.json` 和 `lsp.commands.jsonc` 设置优先于插件命令。请先备份，再仅移除要交给插件的键。不要改为空数组，那会禁用语言服务。要回退，禁用插件并恢复备份。若旧命令负责按文件名关联 Schema，切换前请先阅读上方使用指南中的关联说明。

## 在 Winc 中验证

将以下内容分别保存为 `demo.json` 和 `demo.jsonc`，确认后者的语言为 `JSON with Comments`。只有前者应报告注释错误。

```jsonc
{
  // JSONC
  "enabled": true
}
```

再用以下内容替换 `demo.json`。联网时，`name` 应提示类型需要是字符串。悬停在键名上查看说明，在对象内另起一行尝试补全 `scripts`。

```json
{
  "$schema": "https://www.schemastore.org/package.json",
  "name": 42
}
```

## 本地检查

需要 Winc 0.3.798 或更高版本、Python 3.9+ 和 `PATH` 中的默认语言服务器（Windows 为 `.cmd`）。在仓库根目录运行以下检查，不生成安装包：

```sh
winc plugin check plugins/cle2ment.json-lsp
python -B -m unittest discover -s tests
```

测试验证清单、片段、翻译和 stdio 协议，不会执行安装命令，也不能替代 Winc 界面和权限测试。在 Windows 上，若 `winc` 未显示结果，可在 PowerShell 中用 `& "$env:LOCALAPPDATA\Programs\winc\winc.exe"` 代替 `winc`。

## 参与贡献

欢迎用中文或英文提问、报告问题、改进翻译或提交代码。请先阅读[贡献指南](CONTRIBUTING.md)和[行为准则](CODE_OF_CONDUCT.md)。PR 的目标分支是 `master`。发现安全漏洞请[私密报告](https://github.com/Cle2ment/winc-json-lsp/security/advisories/new)，不要公开复现细节，详见[安全政策](SECURITY.md)。

## 发布

PR 和 `master` 分支推送只运行检查。发版时，通过 PR 更新插件的 `plugin.json` 版本和 `CHANGELOG.md`。合并并同步主分支后，为该提交推送与清单版本匹配的签名标签。

[发布工作流](.github/workflows/release.yml)核对版本并运行测试，在运行器临时目录打包，将 ZIP 附到 GitHub Release。不要在仓库根目录生成或存放 ZIP。补发已有版本时，在 `master` 手动运行工作流并填写标签名；工作流使用该标签的源码，不覆盖已有同名附件。

配置跨仓库权限后，发版成功会自动向 [Winc Registry](https://github.com/DEEIX-AI/winc-registry) 提交更新 PR。官方审核并合并后，市场索引才会更新。配置和重试方式见[贡献指南](CONTRIBUTING.md)。

## 许可证

Copyright © 2026 Cle2ment and JSON(C) contributors.

本项目采用 [GNU 通用公共许可证第 3 版或任何后续版本](LICENSE)（`GPL-3.0-or-later`），不提供担保。Winc 和独立安装的语言服务器不随插件分发，各自适用其自身的许可证。

参考：[Winc 插件手册 §18](https://winc.si/zh-cn/manual/plugins/) · [清单 Schema](https://winc.si/schema/plugin.schema.json) · [独立语言服务器](https://github.com/hrsh7th/vscode-langservers-extracted)
