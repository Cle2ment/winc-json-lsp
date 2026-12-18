# JSON(C) · JSON 和 JSONC 語言支援

透過獨立的 `vscode-json-language-server` 提供語法診斷、JSON Schema 驗證、自動完成與懸停說明，無須安裝 VS Code。

## 設定語言伺服器

Winc 會從伺服器根目錄逐層向上搜尋 `node_modules/.bin`，再搜尋 `PATH`。只允許執行可信任的專案工具。已有伺服器就不必重新安裝。

需要 Winc 0.3.798 或更新版本。若本機缺少伺服器，先安裝 Node.js 和 npm，再按「安裝」並確認。安裝成功後，Winc 會重新搜尋伺服器。
使用遠端專案或想自行安裝時，請在目標主機執行：

```sh
npm install --global --ignore-scripts --no-audit --no-fund vscode-langservers-extracted@4.10.0
```

這會全域安裝包含多個語言伺服器的套件，可能取代現有版本。安裝時不執行套件指令碼。手動變更 `PATH` 後請重新啟動 Winc。

Windows 預設使用 npm 的 `vscode-json-language-server.cmd`。只有自行提供獨立執行檔時才選擇 `Windows (.exe)`，兩種方式不會自動切換。macOS 和 Linux 使用無副檔名的指令。自訂的 `lsp.commands.json` 和 `lsp.commands.jsonc` 設定優先於外掛程式。

## 語言與程式碼片段

`.json` 預設使用嚴格 JSON。`.jsonc`、`.code-workspace`、`jsconfig.json`、`tsconfig.json` 及其 `app`、`base`、`build`、`node`、`spec` 變體使用 JSONC。其他含註解的檔案可手動切換為 `JSON with Comments`。JSONC 的格式化指令需另行設定。

輸入前綴後選取自動完成項目。在 Winc 0.3.798 以上，完整輸入唯一的前綴後可直接按 Tab。屬性片段需放在最外層物件內，必要時自行加上逗號。完整範本請在空白文件中使用。

| 前綴 | 用途 |
| --- | --- |
| `schema` | 插入 `$schema`，可填入本機路徑或網址 |
| `schema-package`、`schema-tsconfig`、`schema-jsconfig` | 專案設定 Schema |
| `schema-biome`、`schema-opencode`、`schema-winc-plugin` | 工具與外掛程式 Schema |
| `schema-prettier`、`schema-nodemon`、`schema-renovate` | Prettier、nodemon 和 Renovate Schema |
| `json-package`、`json-tsconfig`、`json-schema` | 完整的 package.json、tsconfig.json 或 JSON Schema 範本 |

語言伺服器會下載遠端 Schema，請僅使用可信任的網址。離線時請改用本機檔案。外掛程式不會依檔名自動關聯 Schema。如有需要，請參閱 [Winc 設定範例](https://github.com/Cle2ment/winc-json-lsp/blob/master/plugins/cle2ment.json-lsp/README.zh-CN.md)，並保留 `json.validate.enable` 的啟用設定。

[原始碼與授權](https://github.com/Cle2ment/winc-json-lsp) · GPL-3.0-or-later
