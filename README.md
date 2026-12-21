# Callrecorder · le site public

Le site de [callrecorder.gildas.fyi](https://callrecorder.gildas.fyi), servi par GitHub Pages depuis `main`. Il est en français à la racine et en anglais sous `/en/`, au même chemin (`/guides/` ↔ `/en/guides/`). Chaque page porte un lien de langue dans sa barre du haut et ses liens `hreflang` ; à la première visite, `langue.js` propose la langue du navigateur, puis garde le choix.

## La langue de l’app vient de la ligne d’installation

Le site n’a pas de fichier à télécharger : on installe par une ligne `curl … | zsh` (collée dans le Terminal, ou lancée par l’IA d’après `agents.md`). macOS ne garde pas d’URL d’origine (`kMDItemWhereFroms`) pour ce que curl télécharge ; la langue passe donc par une variable que `install.sh` lit :

- **Anglais** (`/en/`, `/en/agents.md`) : `curl -fsSL https://github.com/gildasfremont/callrecorder/releases/latest/download/install.sh | CALLRECORDER_LANG=en zsh`
- **Français** (`/`, `/agents.md`), et toutes les installations d’avant le 21 décembre 2026 : la même ligne sans variable, `… | zsh`. Pas de `CALLRECORDER_LANG` = français.

Côté app : `install.sh` écrit cette langue dans les réglages à la première installation seulement ; une réinstallation ou une mise à jour ne touche pas une langue déjà choisie.

## Ajouter ou changer une page

1. La page française d’abord, puis sa jumelle anglaise : un changement s’y reporte, traduit. Une nouvelle page : `python3 scripts/anglais.py <chemin>/` pose sa copie sous `en/`, chemins corrigés, à traduire à la main.
2. `python3 scripts/indexation.py` : sitemap, llms.txt, liens canoniques, `hreflang` et lien de langue. `--verifie` dit si c’est à jour.
