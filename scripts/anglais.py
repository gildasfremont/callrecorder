#!/usr/bin/env python3
"""La copie anglaise d'une page, à traduire ensuite (le site est en français et en anglais, décision du 21 décembre 2026).

    python3 scripts/anglais.py versions/0.34.0/      pose en/versions/0.34.0/index.html, si elle n'existe pas encore
    python3 scripts/anglais.py --toutes              pareil pour chaque page française qui n'a pas sa copie

La page anglaise vit au même chemin, sous /en/ : les liens entre pages restent relatifs et mènent aux pages anglaises ;
les fichiers (images, styles, scripts) passent en chemins absolus, servis depuis la racine. La copie garde le texte
français : il reste à le traduire, à la main, puis à relancer scripts/indexation.py (liens de langue, hreflang).
"""
import posixpath
import re
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
FICHIER = re.compile(r"^(?:\.\./|\./)*[\w.@-]+(?:/[\w.@-]+)*\.(?:webp|png|jpe?g|svg|gif|css|js|ico|webmanifest|txt|md|json|mp4|webm)(?:[?#].*)?$")
EXTERNE = re.compile(r"^(?:[a-z]+:|//|/|#)", re.I)


def absolu(url, dossier):
    """Une adresse relative vers un fichier → depuis la racine ; une adresse de page reste telle quelle."""
    if not url or EXTERNE.match(url):
        return url
    chemin, sep, suite = re.match(r"([^?#]*)([?#]?)(.*)", url).groups()
    cible = posixpath.normpath(posixpath.join("/" + dossier, chemin))
    if chemin.endswith("/") or chemin in ("", ".") or (RACINE / cible.lstrip("/") / "index.html").exists():
        return url
    return cible + sep + suite


def copie(source, dossier):
    def attribut(m):
        nom, valeur = m.group(1), m.group(2)
        if nom == "srcset":
            valeur = ", ".join(" ".join([absolu(p.split()[0], dossier)] + p.split()[1:]) for p in valeur.split(",") if p.strip())
        else:
            valeur = absolu(valeur, dossier)
        return f'{nom}="{valeur}"'

    source = re.sub(r'\b(href|src|srcset)="([^"]*)"', attribut, source)
    # Dans les scripts de la page, les chaînes qui désignent un fichier (une image d'onglet, par exemple).
    def script(m):
        return re.sub(r"([\"'])([^\"'\n]+)\1",
                      lambda s: s.group(1) + (absolu(s.group(2), dossier) if FICHIER.match(s.group(2)) else s.group(2)) + s.group(1),
                      m.group(0))
    source = re.sub(r"<script>.*?</script>", script, source, flags=re.S)
    source = source.replace('<html lang="fr">', '<html lang="en">', 1)
    source = source.replace('content="fr_FR"', 'content="en_US"')
    return source


def pose(dossier):
    dossier = dossier.strip("/")
    dossier = dossier + "/" if dossier else ""
    src = RACINE / dossier / "index.html"
    dest = RACINE / "en" / dossier / "index.html"
    if dest.exists():
        print(f"déjà là : {dest.relative_to(RACINE)}")
        return
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(copie(src.read_text(encoding="utf-8"), dossier), encoding="utf-8")
    print(f"à traduire : {dest.relative_to(RACINE)}")


if __name__ == "__main__":
    if sys.argv[1:] == ["--toutes"]:
        for p in sorted(RACINE.glob("**/index.html")):
            rel = p.parent.relative_to(RACINE).as_posix()
            if ".git" in p.parts or rel == "en" or rel.startswith("en/"):
                continue
            pose("" if rel == "." else rel)
    elif len(sys.argv) == 2:
        pose(sys.argv[1])
    else:
        sys.exit(__doc__)
