# JSON(C) · Prise en charge de JSON et JSONC dans Winc

<p align="center"><a href="README.md">简体中文</a> · <a href="README.en.md">English</a> · <a href="README.fr.md">Français</a></p>

JSON(C) ajoute à Winc les diagnostics de syntaxe, la validation par schéma JSON, la saisie semi-automatique, l’aide au survol et 13 extraits de code. Le plugin utilise le serveur autonome `vscode-json-language-server`. Il n’est pas nécessaire d’installer VS Code.

[Fiche du registre](https://github.com/DEEIX-AI/winc-registry/blob/main/plugins/cle2ment.json-lsp.toml) · [Télécharger le ZIP](https://github.com/Cle2ment/winc-json-lsp/releases/latest) · [Signaler un problème](https://github.com/Cle2ment/winc-json-lsp/issues/new/choose)

Guides d’utilisation : [简体中文](plugins/cle2ment.json-lsp/README.zh-CN.md) · [English](plugins/cle2ment.json-lsp/README.md) · [繁體中文](plugins/cle2ment.json-lsp/README.zh-Hant.md)

## Installation

1. Dans Winc 0.3.798 ou une version ultérieure, recherchez `cle2ment.json-lsp` dans le catalogue des plugins. Vous pouvez aussi télécharger le ZIP du plugin depuis [GitHub Releases](https://github.com/Cle2ment/winc-json-lsp/releases/latest) (et non `Source code`), puis le sélectionner dans Paramètres → Plugins → Ajouter un plugin.
2. Activez le plugin, vérifiez les autorisations demandées et n’autorisez que les programmes de confiance. À partir du répertoire racine du serveur de langage, Winc remonte l’arborescence à la recherche de `node_modules/.bin` avant de consulter le `PATH`. N’autorisez pas les programmes de projets non fiables.
3. **Si le serveur est déjà installé, passez cette étape.** S’il manque sur votre machine, installez Node.js et npm, puis cliquez sur Installer et confirmez l’installation globale. Winc recherchera à nouveau le serveur. Pour un projet distant ou si vous préférez ne pas autoriser le plugin à exécuter npm, lancez cette commande sur la machine cible :

   ```sh
   npm install --global --ignore-scripts --no-audit --no-fund vscode-langservers-extracted@4.10.0
   ```

   Ce paquet contient plusieurs serveurs de langage et peut remplacer une version déjà installée globalement. Le plugin ne lance jamais l’installation à l’ouverture ou à l’enregistrement d’un fichier. Redémarrez Winc après toute modification manuelle du `PATH`.

Sous Windows, le lanceur par défaut est le fichier `.cmd` fourni par npm. Si vous ne disposez que d’un exécutable autonome `.exe`, sélectionnez `Windows (.exe)` dans le réglage « Windows language server entry point » du plugin. Dans ce cas, aucune installation via npm n’est nécessaire. Sous macOS et Linux, la commande n’a pas d’extension.

Vous pouvez également installer le plugin depuis l’adresse Git `https://github.com/Cle2ment/winc-json-lsp`. Pour le développement, enregistrez `plugins/cle2ment.json-lsp/` comme plugin de développement et désactivez la copie installée.

**Remplacer des commandes personnalisées :** les paramètres Winc `lsp.commands.json` et `lsp.commands.jsonc` ont priorité sur les commandes du plugin. Sauvegardez-les, puis supprimez uniquement les clés que vous souhaitez confier au plugin. Un tableau vide désactive le service de langage. Pour revenir en arrière, désactivez le plugin et restaurez votre sauvegarde. Si vos commandes associent des schémas aux noms de fichiers, consultez d’abord la section correspondante des guides ci-dessus.

## Vérification dans Winc

Enregistrez le texte suivant dans `demo.json` et `demo.jsonc`. Vérifiez que Winc reconnaît le second fichier comme `JSON with Comments`. Seul le premier doit signaler une erreur liée au commentaire.

```jsonc
{
  // JSONC
  "enabled": true
}
```

Remplacez ensuite le contenu de `demo.json` par le texte ci-dessous. Si vous êtes en ligne, Winc devrait indiquer que `name` doit être une chaîne de caractères. Survolez la clé pour afficher sa description ou commencez une nouvelle ligne dans l’objet pour tester la suggestion de `scripts`.

```json
{
  "$schema": "https://www.schemastore.org/package.json",
  "name": 42
}
```

## Vérifications locales

Il vous faut Winc 0.3.798 ou une version ultérieure, Python 3.9+ et le serveur de langage par défaut dans le `PATH` (`.cmd` sous Windows). Exécutez ces commandes à la racine du dépôt. Elles ne produisent pas d’archive ZIP.

```sh
winc plugin check plugins/cle2ment.json-lsp
python -B -m unittest discover -s tests
```

Les tests vérifient le manifeste, les extraits de code, les traductions et le protocole stdio. Ils ne lancent pas l’installation et ne remplacent pas les vérifications de l’interface et des autorisations dans Winc. Si `winc` n’affiche rien sous Windows, utilisez `& "$env:LOCALAPPDATA\Programs\winc\winc.exe"` à la place de `winc` dans PowerShell.

## Contribuer

Les questions, signalements de problèmes, corrections de traduction et contributions au code sont les bienvenus en chinois ou en anglais. Consultez d’abord le [guide de contribution](CONTRIBUTING.md) et le [code de conduite](CODE_OF_CONDUCT.md). Adressez les demandes de fusion à la branche `master`. [Signalez les failles en privé](https://github.com/Cle2ment/winc-json-lsp/security/advisories/new) sans publier les étapes de reproduction. Voir la [politique de sécurité](SECURITY.md).

## Publication

Les demandes de fusion et les envois vers `master` lancent uniquement les vérifications. Pour publier une version, mettez à jour le numéro de version du plugin dans `plugin.json` et les notes de version dans `CHANGELOG.md` via une demande de fusion. Après la fusion, synchronisez la branche par défaut, puis envoyez une étiquette signée correspondant à la version du manifeste et pointant vers le commit fusionné.

Le [workflow de publication](.github/workflows/release.yml) vérifie la version, lance les tests, crée le ZIP dans le répertoire temporaire de l’agent et le joint à la version publiée sur GitHub. Ne créez et ne conservez aucun ZIP à la racine du dépôt. Pour relancer une publication, exécutez le workflow manuellement depuis `master` en indiquant l’étiquette. Il utilise les sources de cette étiquette sans écraser une pièce jointe du même nom.

Une fois les accès entre dépôts configurés, chaque publication réussie ouvre automatiquement une demande de mise à jour dans [Winc Registry](https://github.com/DEEIX-AI/winc-registry). L’index du catalogue est mis à jour après examen et fusion par les responsables du registre. Le [guide de contribution](CONTRIBUTING.md) explique comment configurer et relancer cette opération.

## Licence

Copyright © 2026 Cle2ment and JSON(C) contributors.

Ce projet est un logiciel libre distribué sous la [licence publique générale GNU, version 3 ou toute version ultérieure](LICENSE) (`GPL-3.0-or-later`), sans aucune garantie. Winc et le serveur de langage installé séparément ne sont pas fournis avec le plugin et conservent leurs licences respectives.

Références : [Manuel des plugins Winc §18](https://winc.si/zh-cn/manual/plugins/) · [Schéma du manifeste](https://winc.si/schema/plugin.schema.json) · [Serveur de langage autonome](https://github.com/hrsh7th/vscode-langservers-extracted)
