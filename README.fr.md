# JSON(C) · Prise en charge des langages JSON / JSONC pour Winc

<p align="center"><a href="README.md">简体中文</a> · <a href="README.en.md">English</a> · <a href="README.fr.md">Français</a></p>

JSON(C) fournit à Winc des diagnostics syntaxiques, la validation de schémas JSON, la complétion, les info-bulles et 13 extraits de code. Il utilise le `vscode-json-language-server` autonome, sans nécessiter l'installation de VS Code.

[Fiche du registre des plugins](https://github.com/DEEIX-AI/winc-registry/blob/main/plugins/cle2ment.json-lsp.toml) · [Télécharger le ZIP](https://github.com/Cle2ment/winc-json-lsp/releases/latest) · [Signaler un problème](https://github.com/Cle2ment/winc-json-lsp/issues/new/choose)

Guides d'utilisation : [简体中文](plugins/cle2ment.json-lsp/README.zh-CN.md) · [English](plugins/cle2ment.json-lsp/README.md) · [繁體中文](plugins/cle2ment.json-lsp/README.zh-Hant.md)

## Installation

1. Dans le marché des plugins de Winc 0.3.798 ou version ultérieure, recherchez `cle2ment.json-lsp`. Vous pouvez aussi télécharger le ZIP du plugin depuis [GitHub Releases](https://github.com/Cle2ment/winc-json-lsp/releases/latest) (ne choisissez pas `Source code`), puis sélectionner ce fichier dans « Paramètres → Plugins → Ajouter un plugin ».
2. Activez le plugin, vérifiez et approuvez les autorisations de programme requises. Winc recherche `node_modules/.bin` en remontant progressivement depuis le répertoire racine du serveur de langage, puis dans `PATH`. N'approuvez que des programmes provenant de projets de confiance.
3. **Vous pouvez ignorer cette étape si un serveur est déjà disponible.** Si le serveur est absent localement, installez d'abord Node.js et npm, puis cliquez sur « Installer » et confirmez l'installation globale. Winc recherchera à nouveau le serveur une fois l'installation réussie. Pour un projet distant, ou si vous ne souhaitez pas accorder au plugin l'autorisation d'utiliser npm, exécutez manuellement sur l'hôte cible :

   ```sh
   npm install --global --ignore-scripts --no-audit --no-fund vscode-langservers-extracted@4.10.0
   ```

   Ce paquet contient plusieurs serveurs de langage et peut remplacer des versions globales existantes. Le plugin n'installe rien automatiquement à l'ouverture d'un fichier ou lors de l'enregistrement. Redémarrez Winc après avoir modifié manuellement `PATH`.

Sous Windows, l'entrée `.cmd` de npm est utilisée par défaut. Si seul un `.exe` autonome est disponible, sélectionnez `Windows (.exe)` dans « Entrée du serveur de langage Windows » des paramètres du plugin ; aucune installation via npm n'est nécessaire. macOS et Linux utilisent la commande sans suffixe.

Vous pouvez également installer depuis l'adresse Git `https://github.com/Cle2ment/winc-json-lsp`. En développement, enregistrez `plugins/cle2ment.json-lsp/` comme plugin de développement et ne chargez pas simultanément la version installée.

**Passer d'une commande personnalisée :** les paramètres `lsp.commands.json` et `lsp.commands.jsonc` de Winc ont priorité sur les commandes du plugin. Sauvegardez d'abord, puis supprimez uniquement les clés à confier au plugin. Ne les remplacez pas par un tableau vide, cela désactiverait le service de langage. Pour revenir en arrière, désactivez le plugin et restaurez la sauvegarde. Si l'ancienne commande associait des schémas selon le nom de fichier, lisez d'abord les instructions d'association du guide d'utilisation ci-dessus avant de basculer.

## Vérification dans Winc

Enregistrez respectivement le contenu suivant sous `demo.json` et `demo.jsonc`, et vérifiez que la langue du second est `JSON with Comments`. Seul le premier doit signaler une erreur de commentaire.

```jsonc
{
  // JSONC
  "enabled": true
}
```

Remplacez ensuite `demo.json` par le contenu suivant. Avec une connexion Internet, `name` doit indiquer que le type doit être une chaîne. Survolez le nom de clé pour afficher la description, puis essayez de compléter `scripts` sur une nouvelle ligne dans l'objet.

```json
{
  "$schema": "https://www.schemastore.org/package.json",
  "name": 42
}
```

## Vérification locale

Nécessite Winc 0.3.798 ou version ultérieure, Python 3.9+ et le serveur de langage par défaut dans `PATH` (`.cmd` sous Windows). Exécutez les vérifications suivantes depuis la racine du dépôt ; aucun paquet d'installation n'est généré :

```sh
winc plugin check plugins/cle2ment.json-lsp
python -B -m unittest discover -s tests
```

Les tests vérifient le manifeste, les extraits, les traductions et le protocole stdio ; ils n'exécutent pas de commandes d'installation et ne remplacent pas les tests de l'interface et des autorisations de Winc. Sous Windows, si `winc` n'affiche aucun résultat, vous pouvez remplacer `winc` par `& "$env:LOCALAPPDATA\Programs\winc\winc.exe"` dans PowerShell.

## Contribuer

Les questions, signalements de problèmes, améliorations de traductions et contributions de code sont bienvenus en chinois ou en anglais. Veuillez d'abord lire le [guide de contribution](CONTRIBUTING.md) et le [code de conduite](CODE_OF_CONDUCT.md). La branche cible des PR est `master`. Pour signaler une vulnérabilité de sécurité, utilisez le [signalement privé](https://github.com/Cle2ment/winc-json-lsp/security/advisories/new) et ne publiez pas de détails de reproduction ; consultez la [politique de sécurité](SECURITY.md).

## Publication

Les PR et les poussées sur la branche `master` n'exécutent que les vérifications. Pour une version, mettez à jour la version de `plugin.json` du plugin et `CHANGELOG.md` via une PR. Après la fusion et la synchronisation de la branche principale, poussez pour ce commit une étiquette signée correspondant à la version du manifeste.

Le [workflow de publication](.github/workflows/release.yml) vérifie la version et exécute les tests, crée le paquet dans un répertoire temporaire du runner et joint le ZIP à la GitHub Release. Ne générez ni ne stockez de ZIP à la racine du dépôt. Pour republier une version existante, exécutez manuellement le workflow sur `master` en indiquant le nom de l'étiquette ; le workflow utilise le code source de cette étiquette et ne remplace pas une pièce jointe existante du même nom.

Une fois les autorisations inter-dépôts configurées, une publication réussie soumet automatiquement une PR de mise à jour au [Winc Registry](https://github.com/DEEIX-AI/winc-registry). L'index du marché n'est mis à jour qu'après examen et fusion officiels. Voir le [guide de contribution](CONTRIBUTING.md) pour la configuration et les méthodes de nouvelle tentative.

## Licence

Copyright © 2026 Cle2ment and JSON(C) contributors.

Ce projet est distribué sous [GNU General Public License version 3 ou toute version ultérieure](LICENSE) (`GPL-3.0-or-later`), sans garantie. Winc et le serveur de langage installé séparément ne sont pas distribués avec le plugin et relèvent chacun de leur propre licence.

Références : [Manuel des plugins Winc §18](https://winc.si/zh-cn/manual/plugins/) · [Schéma du manifeste](https://winc.si/schema/plugin.schema.json) · [Serveur de langage autonome](https://github.com/hrsh7th/vscode-langservers-extracted)
