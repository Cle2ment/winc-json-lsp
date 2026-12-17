# 参与 JSON(C) · Contributing

欢迎中文或英文的 Issue 和 PR。文档纠错、翻译、复现案例和跨平台测试都很有用。
请遵守[行为准则](CODE_OF_CONDUCT.md)。涉及安全风险时，请改用[私密报告](SECURITY.md)。

## 报告问题或提出建议

先搜索[已有 Issue](https://github.com/Cle2ment/winc-json-lsp/issues)，有相同问题时补充复现信息。
没有匹配项时，[选择对应表单](https://github.com/Cle2ment/winc-json-lsp/issues/new/choose)。
小修复可以直接提 PR；涉及新权限、语言识别规则或启动方式的改动，请先讨论使用场景。

排查启动或补全问题时，请区分以下情况：

- 服务没有启动：说明操作系统、Winc 版本、插件版本、服务器安装方式和实际入口。
  Windows 的 npm 入口为 `.cmd`。用户自定义的 `lsp.commands.json` 或 `jsonc` 优先于插件。
- 语法诊断正常，但缺少属性补全：提供文件名、Winc 识别的语言和最小 `$schema` 示例。
  如果只在远程 Schema 出现问题，请说明本地 Schema 是否正常。

请用虚构数据替换私有配置，移除令牌、用户名、完整路径和内部 URL。无需上传整个 `config.json`。

## 开发与验证

1. Fork 仓库，从最新的 `master` 创建分支。一次 PR 聚焦一个问题。
2. 在 Winc 的「设置 → 插件」登记 `cle2ment.json-lsp/` 为开发插件。不要同时启用同 ID 的安装版。
3. 保持插件纯声明式，不自动安装依赖，不扩大进程权限。新增界面文案时，同时维护
   `locales/zh-CN.json` 和 `locales/en-US.json`，不要在 JSON 文件中添加注释。
4. 在仓库根目录运行与改动相关的检查：

   ```sh
   winc plugin check cle2ment.json-lsp
   python -B tests/test_json_language_server.py
   ```

   前者需要 Winc 0.3.601 或更高版本。后者需要 Python 3.9+、Node.js 和
   `PATH` 中的 `vscode-json-language-server`（Windows 为 `.cmd`）。安装方式见
   [README](README.md#安装)。测试直接连接语言服务器，不会启动 Winc。
5. 若修改文件识别、权限或程序查找，请在 Winc 中打开 `.json` 和 `.jsonc` 文件，
   验证实际行为。说明已测平台和未覆盖的场景，不要把清单检查当作界面验证。

## 提交 PR

目标分支选 `master`。说明改动前后的行为、关联 Issue、测试结果及兼容性影响。
只改文档时，说明检查过哪些链接或示例即可。不要提交 ZIP、`node_modules` 或个人配置；
除非专门准备发版，否则不必改版本号或推送标签。CI 会检查插件，并通过 stdio 验证
JSON 与 JSONC 的注释诊断，以及本地 JSON Schema 的类型诊断、补全和悬停提示。

提交贡献意味着你有权提交这些内容，并同意按项目的 [GPL-3.0-or-later](LICENSE)
许可分发。引用第三方材料时，请说明来源、许可和需要保留的声明。

## English quick start

Issues and pull requests in English or Chinese are welcome. Search existing issues first.
Report vulnerabilities [privately](SECURITY.md) and follow the [Code of Conduct](CODE_OF_CONDUCT.md).
Branch from `master`, keep changes focused, run the checks above and describe what you tested.
Target `master` and leave ZIP creation to CI. By contributing, you confirm you have the right
to submit your work under GPL-3.0-or-later.
