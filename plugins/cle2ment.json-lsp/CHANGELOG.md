# Changelog

## 1.1.1

- Clarify Windows launcher settings and npm installation prompts in English
  and Traditional Chinese.
- Update both translated guides with formatting instructions and an example
  that associates JSON Schemas with file names.

## 1.1.0

- Offer a confirmed, local npm installation of vscode-langservers-extracted
  4.10.0 on Winc 0.3.798+. Only the pinned npm invocation is requested.
- Keep the plugin ID, launcher choice and file associations.
- Add Traditional Chinese translations and localized plugin guides.
- Add Prettier, nodemon and Renovate schema shortcuts, plus complete
  package.json, tsconfig.json and JSON Schema templates.
- Adopt the Registry v1 layout and manifest. Package the ZIP only in release CI.

## 1.0.0

- First stable release of JSON(C). The plugin ID, settings, permissions and
  language server commands are unchanged from 0.2.2. No migration is required.
- Include the GPL-3.0-or-later license in the installable ZIP on GitHub Releases.
- Run ten focused tests for launcher settings, permissions, JSON and JSONC
  diagnostics, and local Schema validation, completion and hover.

## 0.2.2

- Capitalize the plugin name as `JSON(C)` in English and Simplified Chinese.

## 0.2.1

- Rename the plugin to `Json(c)` in English and Simplified Chinese. The plugin ID,
  settings and permissions are unchanged.

## 0.2.0

- Fix Windows npm startup by naming `vscode-json-language-server.cmd` explicitly.
  Approve the new launcher permission after upgrading.
- Add a Windows `.exe` option without granting unrestricted process access.
- Look for the server in project `node_modules/.bin` directories before `PATH`.

## 0.1.0

- Register the standalone JSON language server for JSON and JSONC.
- Recognize commented configuration files and reuse Winc's JSON highlighting.
- Add seven `$schema` snippets for local and remote schema references.
- Provide English and Simplified Chinese plugin descriptions and setup messages.
