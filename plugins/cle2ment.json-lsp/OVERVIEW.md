# JSON(C) · JSON / JSONC

## 准备语言服务器

需要 Winc 0.3.601 或更高版本。已有 `vscode-json-language-server` 则无需重复安装。
Winc 从语言服务器根目录开始，逐级向上查找 `node_modules/.bin`，找不到时才使用
`PATH`。仅批准来自可信项目的程序。若两处都没有该服务器，可安装 Node.js 后执行：

```sh
npm install --global vscode-langservers-extracted@4.10.0
```

修改 `PATH` 后请重启 Winc。启用插件并批准对应的程序权限，升级时也请检查新权限。

| 运行环境 | 默认入口 |
| --- | --- |
| Windows（npm） | `vscode-json-language-server.cmd` |
| macOS / Linux | `vscode-json-language-server` |

Windows 若仅安装了 `vscode-json-language-server.exe`，请在插件设置的「Windows
语言服务器入口」选择 `Windows (.exe)`。两种入口不会互相回退。可用
`where.exe vscode-json-language-server.cmd` 检查默认入口是否在 `PATH` 中；
项目安装的程序则请检查 `node_modules/.bin`。

插件不需要 VS Code，不执行任意自定义路径。已有的 `lsp.commands.json` 或
`lsp.commands.jsonc` 会覆盖相应的插件命令。若语法诊断生效但没有特定属性的补全，
请检查下方的 Schema 关联。

## 语言识别与格式化

- 普通 `.json` 使用严格 JSON。`.jsonc`、`.code-workspace`、`jsconfig.json`、
  `tsconfig.json` 以及 `tsconfig.app.json`、`tsconfig.base.json`、
  `tsconfig.build.json`、`tsconfig.node.json`、`tsconfig.spec.json` 使用 JSONC。
- 文件名按完整名称匹配。其他 `tsconfig.*.json` 或带注释的 `settings.json`
  可手动切换到 `JSON with Comments`。插件不为 JSON5 或 JSON Lines 提供专用解析。
- 插件不修改 EditorConfig、格式化或保存设置。JSONC 复用 JSON 高亮，但不会继承
  JSON 的格式化命令。若要用已安装的 Biome 格式化 JSONC，可在 Winc 现有
  `format.commands` 中单独添加 `"jsonc": "biome format --stdin-file-path={file}"`。

## Schema 校验、补全与悬停

在对象根部输入 `schema`，选择片段插入一个 `"$schema"` 属性；如还有其他属性，
请自行加上分隔逗号。相对路径以文档所在目录为基准。离线使用时，请确保引用的
Schema 及其依赖都在本地。

| 片段前缀 | 目标 |
| --- | --- |
| `schema` | 自定义路径或 URL，默认 `./schema.json` |
| `schema-package` | package.json |
| `schema-tsconfig` / `schema-jsconfig` | TypeScript / JavaScript 项目配置 |
| `schema-biome` / `schema-opencode` | Biome / OpenCode 配置 |
| `schema-winc-plugin` | Winc 插件清单 |

插件不会按文件名自动绑定 Schema，也不会改写文件。仅在目标格式允许时添加
`$schema`。远程地址会由语言服务器访问，请只引用可信来源。网络不可用时，远程
Schema 的诊断、补全和说明可能不可用。

### 可选：按文件名自动关联

若不想在项目文件里添加 `$schema`，可将以下内容合并到 Winc 的 `config.json`。
保留原有的 `lsp` 和 `servers` 其他条目。示例由 Winc 直接发给语言服务器，
不需要 JavaScript 适配器。请保留 `validate.enable: true`，否则已测试的
4.10.0 版本收到设置后会关闭校验。此配置只关联 Schema，不改变文件的语言标识。

```json
{
  "lsp": {
    "servers": {
      "vscode-json-language-server": {
        "settings": {
          "json": {
            "validate": { "enable": true },
            "schemas": [
              { "fileMatch": ["package.json"], "url": "https://www.schemastore.org/package.json" },
              { "fileMatch": ["tsconfig*.json"], "url": "https://www.schemastore.org/tsconfig.json" },
              { "fileMatch": ["jsconfig.json"], "url": "https://www.schemastore.org/jsconfig.json" },
              { "fileMatch": ["biome.json", "biome.jsonc"], "url": "https://biomejs.dev/schemas/latest/schema.json" },
              { "fileMatch": ["opencode.json", "opencode.jsonc"], "url": "https://opencode.ai/config.json" }
            ]
          }
        }
      }
    }
  }
}
```

## English

Winc checks `node_modules/.bin` from the server root upwards, then `PATH`. If needed,
install Node.js and run the npm command above. Windows defaults to the npm `.cmd`
launcher; select `.exe` in plugin settings for a standalone executable. Approve the
selected launcher and only trust project tools you recognize. User LSP commands
take precedence. VS Code is not required.

Use `JSON with Comments` for additional commented files. Type `schema` inside
the root object to insert a local path or a trusted schema URL. The server fetches
remote schemas; the plugin does not infer schemas from filenames. JSONC has its
own formatter settings. The plugin does not install tools or change your settings.

## 许可证 · License

Copyright © 2026 Cle2ment and JSON(C) contributors.
GNU General Public License version 3 or (at your option) any later version
(`GPL-3.0-or-later`), without warranty.
[许可全文](https://github.com/Cle2ment/winc-json-lsp/blob/master/LICENSE) ·
[源码及各版本标签](https://github.com/Cle2ment/winc-json-lsp/tags)
