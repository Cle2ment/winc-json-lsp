# JSON(C) · JSON / JSONC

## Prepare the language server

If `vscode-json-language-server` is already available, there is no need to install it again.
Winc searches upward level by level from the language server root for `node_modules/.bin`, and uses
`PATH` only if it cannot find it. Approve programs only from trusted projects. If the server is missing, install Node.js and npm first.

Requires Winc 0.3.798 or later. If the server is missing locally, you can click "Install"; npm will be invoked only after confirmation. After a successful installation, Winc will search for the server again.
For remote projects or if you prefer to install manually, run the following on the target host:

```sh
npm install --global --ignore-scripts --no-audit --no-fund vscode-langservers-extracted@4.10.0
```

This command globally installs a package containing multiple language servers, may replace an existing version, and does not run the package's install scripts. After manually modifying `PATH`, restart Winc. Enable the plugin and approve the corresponding program permissions; also check the new permissions when upgrading.

| Runtime environment | Default entry point |
| --- | --- |
| Windows (npm) | `vscode-json-language-server.cmd` |
| macOS / Linux | `vscode-json-language-server` |

On Windows, if only `vscode-json-language-server.exe` is installed, select `Windows (.exe)` in the plugin setting "Windows
language server entry point". The standalone entry point must be provided separately; the two entry points do not fall back to each other. You can use
`where.exe vscode-json-language-server.cmd` to check whether the default entry point is in `PATH`;
for a project-installed program, check `node_modules/.bin`.

The plugin does not require VS Code and does not execute arbitrary custom paths. Existing `lsp.commands.json` or
`lsp.commands.jsonc` files override the corresponding plugin commands. If syntax diagnostics work but completion for specific properties does not,
check the Schema associations below.

## Language detection and formatting

- Plain `.json` uses strict JSON. `.jsonc`, `.code-workspace`, `jsconfig.json`,
  `tsconfig.json`, and `tsconfig.app.json`, `tsconfig.base.json`,
  `tsconfig.build.json`, `tsconfig.node.json`, `tsconfig.spec.json` use JSONC.
- Filenames are matched by their full names. Other `tsconfig.*.json` files or `settings.json` with comments
  can be manually switched to `JSON with Comments`. The plugin does not provide dedicated parsing for JSON5 or JSON Lines.
- The plugin does not modify EditorConfig, formatting, or save settings. JSONC reuses JSON highlighting but does not inherit
  JSON formatting commands. To format JSONC with an installed Biome, you can separately add
  `"jsonc": "biome format --stdin-file-path={file}"` to Winc's existing
  `format.commands`.

## Schema validation, completion, and hover

At the root of an object, type `schema` and select the snippet to insert a `"$schema"` property; if there are other properties,
add the separating comma yourself. In Winc 0.3.798 and later, press Tab to expand after typing the complete unique prefix. Use `json-` templates in an empty document. Relative paths are based on the document's directory. For offline use, ensure that the referenced
Schema and its dependencies are available locally.

| Snippet prefix | Target |
| --- | --- |
| `schema` | Custom path or URL, default `./schema.json` |
| `schema-package` | package.json |
| `schema-tsconfig` / `schema-jsconfig` | TypeScript / JavaScript project configuration |
| `schema-biome` / `schema-opencode` | Biome / OpenCode configuration |
| `schema-winc-plugin` | Winc plugin manifest |
| `schema-prettier` / `schema-nodemon` / `schema-renovate` | Prettier, nodemon, and Renovate configuration |
| `json-package` / `json-tsconfig` / `json-schema` | Complete package.json, tsconfig.json, or JSON Schema templates |

The plugin does not automatically bind Schemas by filename and does not rewrite files. Add
`$schema` only when the target format allows it. Remote addresses are accessed by the language server; reference only trusted sources. When the network is unavailable, diagnostics, completion, and documentation for remote
Schemas may be unavailable.

### Optional: automatic association by filename

If you do not want to add `$schema` to project files, you can merge the following into Winc's `config.json`.
Keep the existing `lsp` and `servers` entries. The example is sent directly by Winc to the language server,
and does not require a JavaScript adapter. Keep `validate.enable: true`; otherwise the tested
4.10.0 version will disable validation after receiving the settings. This configuration only associates Schemas and does not change the file's language identifier.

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

## License

Copyright © 2026 Cle2ment and JSON(C) contributors.
GNU General Public License version 3 or (at your option) any later version
(`GPL-3.0-or-later`), without warranty.
[Full license text](https://github.com/Cle2ment/winc-json-lsp/blob/master/LICENSE) ·
[Source code and version tags](https://github.com/Cle2ment/winc-json-lsp/tags)
