# JSON(C) for Winc

JSON(C) connects Winc to `vscode-json-language-server` for diagnostics, JSON Schema validation, completions and hover information. VS Code is not required.

## Connect a server

Winc looks in `node_modules/.bin` from the server root upwards, then on `PATH`.
Only approve project tools you trust. An existing server needs no installation.

Winc 0.3.798 or later is required. If the server is missing on a local machine, install Node.js and npm first. Choose **Install** and review the confirmation. Winc checks for the server again after success.
For a remote host or manual installation, run the following command on the target machine:

```sh
npm install --global --ignore-scripts --no-audit --no-fund vscode-langservers-extracted@4.10.0
```

This installs a bundle of language servers globally and can replace an existing version. It does not run package installation scripts. Restart Winc after manually changing `PATH`.

Windows defaults to `vscode-json-language-server.cmd` for npm. Choose **Windows (.exe)** only for a standalone executable you provide. There is no automatic fallback. Linux and macOS use `vscode-json-language-server`. Custom `lsp.commands.json` and `lsp.commands.jsonc` settings take precedence.

## Use JSON and JSONC

Ordinary `.json` files are strict. `.jsonc`, `.code-workspace`, `jsconfig.json`, `tsconfig.json` and its `app`, `base`, `build`, `node` and `spec` variants use **JSON with Comments**. Switch other commented files manually. JSONC has separate formatter settings.

Type a prefix and select its completion. In Winc 0.3.798+, press Tab on a unique exact match. Use property snippets inside a root object and add a comma if needed. Use templates in an empty document.

| Prefix | Result |
| --- | --- |
| `schema` | `$schema` with an editable local path or URL |
| `schema-package`, `schema-tsconfig`, `schema-jsconfig` | Project configuration schemas |
| `schema-biome`, `schema-opencode`, `schema-winc-plugin` | Tool and plugin schemas |
| `schema-prettier`, `schema-nodemon`, `schema-renovate` | Prettier, nodemon and Renovate schemas |
| `json-package`, `json-tsconfig`, `json-schema` | Complete package.json, tsconfig.json or JSON Schema template |

The server fetches remote schemas. Only reference trusted URLs and use local schemas offline. The plugin does not assign schemas by filename. For optional filename associations, see the [Winc configuration example](https://github.com/Cle2ment/winc-json-lsp/blob/master/plugins/cle2ment.json-lsp/README.zh-CN.md). Keep `json.validate.enable` enabled when supplying server settings.

[Source and license](https://github.com/Cle2ment/winc-json-lsp) · GPL-3.0-or-later
