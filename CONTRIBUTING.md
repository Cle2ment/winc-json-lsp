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
2. 在 Winc 的「设置 → 插件」登记 `plugins/cle2ment.json-lsp/` 为开发插件。不要同时启用同 ID 的安装版。
3. 保持插件纯声明式，不自动安装依赖，不申请通用进程权限；安装命令仅允许已声明的程序和参数，并须经用户确认。
   修改界面文案和插件说明时，以简体中文为准，参见[翻译流程](#翻译流程)。
4. 在仓库根目录运行与改动相关的检查：

   ```sh
   winc plugin check plugins/cle2ment.json-lsp
   python -B -m unittest discover -s tests
   ```

   清单检查需要 Winc 0.3.798 或更高版本。Python 测试需要 Python 3.9+、Node.js 和
   `PATH` 中的 `vscode-json-language-server`（Windows 为 `.cmd`）。安装方式见
   [README](README.md#安装)。测试直接连接语言服务器，不会启动 Winc。
5. 若修改文件识别、权限或程序查找，请在 Winc 中打开 `.json` 和 `.jsonc` 文件，
   验证实际行为。说明已测平台和未覆盖的场景，不要把清单检查当作界面验证。

## 翻译流程

源文件是 `plugins/cle2ment.json-lsp/` 中的 `README.zh-CN.md` 和 `locales/zh-CN.json`。
仓库根目录的 README、更新日志和代码片段不参与翻译。请勿在源文中写入私密信息。

- 新增语言：在 [目标列表](tools/translation_targets.json) 中加入语言标签，例如 `"ja-JP"`，不要添加源语言 `zh-CN`。请先确认 Winc 支持该界面语言。移除标签只停止更新，不删除已有文件。
- 两份源文件中任一文件或目标列表推送到 `master` 后，[Translate plugin](.github/workflows/translate.yml) 会为每个目标语言调用一次 `deepseek-flash`（临时故障或空响应时最多尝试三次）。这是付费请求。也可以在 GitHub Actions 中选择该工作流，在 `master` 手动运行。
- 模型返回包含 `locales` 和 `readme` 的 JSON 对象。脚本检查键名、字符串、占位符、代码和链接等，全部语言通过后才写入 `locales/<语言>.json` 与 `README.<语言>.md`。英文使用默认的 `README.md`。
- 自动化只创建或更新 `automation/plugin-translations` 到 `master` 的 PR，不自动合并。下次运行会重新生成全部目标语言，请在合并前校对术语、权限提示和示例。只改译文不会再次触发翻译。
- 新增或删除清单文案键时，已有语言必须同时补齐或删除对应键才能通过 CI。可以在已安全配置环境变量的本机运行 `python -B tools/translate.py` 预生成译文（会调用付费 API 并覆盖目标文件），或先手动同步键。

**维护者首次启用：** 在 GitHub 仓库 Settings → Secrets and variables → Actions 添加
`DEEPSEEK_API_KEY` 仓库密钥，在 Settings → Actions → General → Workflow permissions
允许 GitHub Actions 创建拉取请求。密钥只传给翻译步骤；缺少密钥时自动运行会提示并跳过，手动运行会报错。
普通 PR 和发布检查只运行离线模拟测试，不使用密钥。单独运行翻译测试：

```sh
python -B -m unittest discover -s tests -p test_translate.py
```

## 提交 PR

目标分支选 `master`。说明改动前后的行为、关联 Issue、测试结果及兼容性影响。
只改文档时，说明检查过哪些链接或示例即可。ZIP 仅由发布工作流在运行器临时目录生成，不要在仓库根目录打包或存放 ZIP。不要提交 `node_modules` 或个人配置；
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
