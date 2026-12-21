# Callrecorder · site

Palier : P1

Les règles de ce dépôt sont dans le dépôt de l'app (privé) : OUTILS.md, section « Le site public ».

Après tout ajout ou changement de page : `python3 scripts/indexation.py` (robots.txt, sitemap.xml, llms.txt, llms-full.txt, liens canoniques), puis le commiter avec la page. `--verifie` dit si c'est à jour.

Le site est en français et en anglais (Gildas, 21 décembre 2026) : chaque page a sa jumelle sous `en/`, à tenir au même pas. Une nouvelle page : `python3 scripts/anglais.py <chemin>/`, puis la traduire. Les pages de version viennent du dépôt de l'app en français seulement : leur copie anglaise se fait ici. Voir README.md.
