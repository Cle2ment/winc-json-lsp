# JSON(C) · JSON / JSONC

## 準備語言伺服器

已有 `vscode-json-language-server` 則無需重複安裝。
Winc 從語言伺服器根目錄開始，逐級向上查找 `node_modules/.bin`，找不到時才使用
`PATH`。僅批准來自可信專案的程式。若缺少伺服器，先安裝 Node.js 和 npm。

需要 Winc 0.3.798 或更高版本。本機缺少伺服器時可點擊「安裝」，確認後才會呼叫 npm。安裝成功後 Winc 會重新查找伺服器。
使用遠端專案或希望手動安裝時，可在目標主機執行：

```sh
npm install --global --ignore-scripts --no-audit --no-fund vscode-langservers-extracted@4.10.0
```

該命令全域安裝含多個語言伺服器的套件，可能替換已有版本，不執行套件的安裝腳本。手動修改 `PATH` 後請重啟 Winc。啟用外掛並批准對應的程式權限，升級時也請檢查新權限。

| 執行環境 | 預設入口 |
| --- | --- |
| Windows（npm） | `vscode-json-language-server.cmd` |
| macOS / Linux | `vscode-json-language-server` |

Windows 若僅安裝了 `vscode-json-language-server.exe`，請在外掛設定的「Windows 語言伺服器入口」選擇 `Windows (.exe)`。
獨立執行檔需自行提供，兩種啟動方式不會自動切換。可用
`where.exe vscode-json-language-server.cmd` 檢查預設入口是否在 `PATH` 中；
專案安裝的程式則請檢查 `node_modules/.bin`。

外掛不需要 VS Code，不執行任意自訂路徑。Winc 的 `lsp.commands.json` 和
`lsp.commands.jsonc` 設定會覆蓋相應的外掛命令。若語法診斷生效但沒有特定屬性的補全，
請檢查下方的 Schema 關聯。

## 語言識別與格式化

- 普通 `.json` 使用嚴格 JSON。`.jsonc`、`.code-workspace`、`jsconfig.json`、
  `tsconfig.json` 以及 `tsconfig.app.json`、`tsconfig.base.json`、
  `tsconfig.build.json`、`tsconfig.node.json`、`tsconfig.spec.json` 使用 JSONC。
- 檔案名稱按完整名稱匹配。其他 `tsconfig.*.json` 或帶註解的 `settings.json`
  可手動切換到 `JSON with Comments`。外掛不為 JSON5 或 JSON Lines 提供專用解析。
- 外掛不修改 EditorConfig、格式化或儲存設定。JSONC 複用 JSON 高亮，但不會繼承
  JSON 的格式化命令。若要用已安裝的 Biome 格式化 JSONC，可在 Winc 現有
  `format.commands` 中單獨添加 `"jsonc": "biome format --stdin-file-path={file}"`。

## Schema 驗證、補全與懸停

在物件根部輸入 `schema`，選擇片段插入一個 `"$schema"` 屬性；如還有其他屬性，
請自行加上分隔逗號。Winc 0.3.798 及以上可在完整輸入唯一前綴後按 Tab 展開。`json-` 開頭的範本請在空文件使用。相對路徑以文件所在目錄為基準。離線使用時，請確保引用的
Schema 及其依賴都在本機。

| 片段前綴 | 目標 |
| --- | --- |
| `schema` | 自訂路徑或 URL，預設 `./schema.json` |
| `schema-package` | package.json |
| `schema-tsconfig` / `schema-jsconfig` | TypeScript / JavaScript 專案設定 |
| `schema-biome` / `schema-opencode` | Biome / OpenCode 設定 |
| `schema-winc-plugin` | Winc 外掛清單 |
| `schema-prettier` / `schema-nodemon` / `schema-renovate` | Prettier、nodemon 和 Renovate 設定 |
| `json-package` / `json-tsconfig` / `json-schema` | 完整的 package.json、tsconfig.json 或 JSON Schema 範本 |

外掛不會按檔案名稱自動綁定 Schema，也不會改寫檔案。僅在目標格式允許時添加
`$schema`。遠端位址會由語言伺服器存取，請只引用可信來源。網路不可用時，遠端
Schema 的診斷、補全和說明可能不可用。

### 可選：按檔案名稱自動關聯

若不想在專案檔案裡添加 `$schema`，可將以下內容合併到 Winc 的 `config.json`。
保留原有的 `lsp` 和 `servers` 其他條目。範例由 Winc 直接發給語言伺服器，
不需要 JavaScript 適配器。請保留 `validate.enable: true`，否則已測試的
4.10.0 版本收到設定後會關閉驗證。此設定只關聯 Schema，不改變檔案的語言標識。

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

## 許可證 · License

Copyright © 2026 Cle2ment and JSON(C) contributors.
GNU General Public License version 3 or (at your option) any later version
(`GPL-3.0-or-later`), without warranty.
[許可全文](https://github.com/Cle2ment/winc-json-lsp/blob/master/LICENSE) ·
[原始碼及各版本標籤](https://github.com/Cle2ment/winc-json-lsp/tags)
