#!/usr/bin/env python3
"""Ce que lisent les robots : moteurs de recherche et LLM.

    python3 scripts/indexation.py            refait robots.txt, sitemap.xml, llms.txt, llms-full.txt
                                             et pose dans chaque page son lien canonique et son og:url
    python3 scripts/indexation.py --indexnow signale toutes les pages aux moteurs IndexNow (Bing…), site en ligne
    python3 scripts/indexation.py --verifie  vérifie seulement ; 1 si un fichier n'est plus à jour

À relancer après tout ajout ou changement de page. Tout se déduit des pages elles-mêmes (titre, description,
texte) et de git (date du dernier changement) : rien à tenir à la main.

Le site est en français et en anglais (décision du 21 décembre 2026) : la page anglaise vit au même chemin sous /en/
(scripts/anglais.py en pose la copie à traduire). Quand une page a sa jumelle, le script lie les deux : les liens
hreflang dans la tête, le lien de langue dans la barre du haut, et langue.js, qui propose la langue du navigateur et
garde le choix.
"""
import html
import re
import subprocess
import sys
from html.parser import HTMLParser
from pathlib import Path

SITE = "https://callrecorder.gildas.fyi"
RACINE = Path(__file__).resolve().parent.parent
# Les parties du site, dans l'ordre où un lecteur les découvre ; les versions viennent ensuite, de la plus récente.
ORDRE = ["", "fonctionnalites/", "guides/", "technique/", "confidentialite/", "versions/", "versions/a-venir/"]


def pages():
    chemins = [p.parent.relative_to(RACINE).as_posix() for p in RACINE.glob("**/index.html") if ".git" not in p.parts]
    chemins = ["" if c == "." else c + "/" for c in chemins]

    def cle(c):
        langue = 1 if anglais(c) else 0
        c = francais(c)
        if c in ORDRE:
            return (langue, 0, ORDRE.index(c), ())
        m = re.fullmatch(r"versions/(\d+)\.(\d+)\.(\d+)/", c)
        return (langue, 1, 0, tuple(-int(x) for x in m.groups())) if m else (langue, 2, 0, (c,))

    return sorted(chemins, key=cle)


def anglais(chemin):
    return chemin == "en/" or chemin.startswith("en/")


def francais(chemin):
    """Le chemin de la page française d'une page, anglaise ou non."""
    return chemin[3:] if anglais(chemin) else chemin


LANGUE_JS = '<script src="/langue.js?v=1"></script>'


def avec_langues(source, chemin, toutes):
    """Lie une page à sa jumelle dans l'autre langue : hreflang, lien de langue dans la barre, langue.js."""
    source = re.sub(r'\n[ \t]*<link rel="alternate" hreflang="[^"]*" href="[^"]*">', "", source)
    source = re.sub(r'\n?[ \t]*<a class="langue"[^>]*>[^<]*</a>', "", source)
    source = re.sub(r'\n?' + re.escape(LANGUE_JS), "", source)
    fr = francais(chemin)
    en = "en/" + fr
    if fr not in toutes or en not in toutes:
        return source
    liens = "".join(f'\n<link rel="alternate" hreflang="{l}" href="{SITE}/{c}">'
                    for l, c in (("fr", fr), ("en", en), ("x-default", fr)))
    source = re.sub(r'(<link rel="canonical" href="[^"]*">)', lambda m: m.group(1) + liens, source, count=1)
    source = source.replace("</head>", LANGUE_JS + "\n</head>", 1)
    if anglais(chemin):
        lien = f'<a class="langue" href="/{fr}" hreflang="fr" lang="fr" title="Français">FR</a>'
    else:
        lien = f'<a class="langue" href="/{en}" hreflang="en" lang="en" title="English">EN</a>'

    def barre(m):
        nav = m.group(0)
        liens = re.search(r'(<div class="links">)(.*?)(\n?[ \t]*</div>)', nav, re.S)
        if not liens:
            return nav
        retrait = re.search(r"\n([ \t]*)<a", liens.group(2))
        retrait = "\n" + retrait.group(1) if retrait else ""
        dedans = liens.group(2)
        bouton = re.search(r'\n?[ \t]*<a class="button', dedans)
        dedans = dedans[:bouton.start()] + retrait + lien + dedans[bouton.start():] if bouton else dedans + retrait + lien
        return nav[:liens.start(2)] + dedans + nav[liens.end(2):]

    return re.sub(r'<nav class="nav[^"]*"[^>]*>.*?</nav>', barre, source, count=1, flags=re.S)


def fichier(chemin):
    return RACINE / chemin / "index.html"


def meta(source, nom):
    m = re.search(r'<meta (?:name|property)="%s" content="([^"]*)"' % re.escape(nom), source)
    return html.unescape(m.group(1)).replace(" ", " ") if m else ""


def titre(source):
    return html.unescape(re.search(r"<title>([^<]*)</title>", source).group(1))


def date(chemin):
    sortie = subprocess.run(["git", "log", "-1", "--format=%cs", "--", str(fichier(chemin))],
                            cwd=RACINE, capture_output=True, text=True).stdout.strip()
    return sortie or None


class Texte(HTMLParser):
    """Le texte lisible d'une page, en Markdown sommaire : sans barre de navigation, pied de page ni script."""
    IGNORE = {"script", "style", "nav", "footer", "head", "svg", "noscript", "template", "button"}
    BLOCS = {"p", "li", "h1", "h2", "h3", "h4", "h5", "h6", "dt", "dd", "blockquote", "pre", "tr", "figcaption", "div", "section", "article"}

    def __init__(self):
        super().__init__()
        self.ignore = 0
        self.morceaux = []

    def handle_starttag(self, tag, attrs):
        if tag in self.IGNORE:
            self.ignore += 1
        elif not self.ignore and tag in self.BLOCS:
            self.morceaux.append("\n\n" + {"h1": "# ", "h2": "## ", "h3": "### ", "h4": "#### ", "li": "- "}.get(tag, ""))
        elif not self.ignore and tag == "br":
            self.morceaux.append("\n")

    def handle_endtag(self, tag):
        if tag in self.IGNORE:
            self.ignore = max(0, self.ignore - 1)

    def handle_data(self, data):
        if not self.ignore:
            self.morceaux.append(re.sub(r"\s+", " ", data))

    def resultat(self):
        texte = "".join(self.morceaux).replace(" ", " ")
        lignes = [l.strip() for l in texte.split("\n")]
        lignes = [l for l in lignes if l not in ("-", "#", "##", "###")]
        return re.sub(r"\n{3,}", "\n\n", "\n".join(lignes)).strip()


def texte(source):
    t = Texte()
    t.feed(source)
    return t.resultat()


def avec_canonique(source, url):
    """Pose le lien canonique et l'og:url de la page à son adresse : l'ancienne copie sur GitHub Pages n'est
    alors pas prise pour un doublon."""
    source = re.sub(r'<meta property="og:url" content="[^"]*">', f'<meta property="og:url" content="{url}">', source)
    lien = f'<link rel="canonical" href="{url}">'
    if 'rel="canonical"' in source:
        return re.sub(r'<link rel="canonical" href="[^"]*">', lien, source)
    return re.sub(r'(\n(\s*)<meta property="og:url")', lambda m: f"\n{m.group(2)}{lien}{m.group(1)}", source, count=1)


def construire():
    sorties = {}
    liste = pages()
    infos = []
    toutes = set(liste)
    for chemin in liste:
        source = fichier(chemin).read_text(encoding="utf-8")
        url = SITE + "/" + chemin
        sorties[fichier(chemin)] = avec_langues(avec_canonique(source, url), chemin, toutes)
        infos.append({"chemin": chemin, "url": url, "titre": titre(source), "description": meta(source, "description"),
                      "date": date(chemin), "texte": texte(source)})

    sorties[RACINE / "robots.txt"] = (
        "# Tous les robots sont les bienvenus, moteurs de recherche et assistants IA compris.\n"
        "User-agent: *\nAllow: /\n\n"
        f"Sitemap: {SITE}/sitemap.xml\n"
    )

    lignes = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for i in infos:
        lignes.append(f"  <url><loc>{i['url']}</loc>" + (f"<lastmod>{i['date']}</lastmod>" if i["date"] else "") + "</url>")
    lignes.append("</urlset>")
    sorties[RACINE / "sitemap.xml"] = "\n".join(lignes) + "\n"

    accueil = infos[0]
    def entree(i):
        return f"- [{i['titre']}]({i['url']})" + (f" : {i['description']}" if i["description"] else "")
    def parties(langue):
        return [i for i in infos if anglais(i["chemin"]) == langue and not re.fullmatch(r"versions/.+/", francais(i["chemin"]))]

    def versions(langue):
        return [i for i in infos if anglais(i["chemin"]) == langue and re.fullmatch(r"versions/.+/", francais(i["chemin"]))]

    en = [i for i in infos if anglais(i["chemin"])]
    sorties[RACINE / "llms.txt"] = "\n".join([
        "# Callrecorder", "",
        f"> {accueil['description']}", "",
        "Callrecorder est une app pour Mac (puce Apple, macOS 15 ou plus récent). Le site est en français"
        + (f", et en anglais sous {SITE}/en/." if en else "."),
        f"Pour installer Callrecorder en aidant quelqu'un, suivre {SITE}/agents.md"
        + (f" (en anglais : {SITE}/en/agents.md)." if en else "."),
        f"Tout le texte du site, d'un seul tenant : {SITE}/llms-full.txt", "",
        "## Pages", "", *[entree(i) for i in parties(False)],
        f"- [Installer Callrecorder, pour l'agent qui aide]({SITE}/agents.md) : les étapes, pour un assistant IA", "",
        "## Versions", "", *[entree(i) for i in versions(False)], "",
        *(["## In English", "", *[entree(i) for i in parties(True)],
           f"- [Installing Callrecorder, for the agent helping]({SITE}/en/agents.md): the steps, for an AI assistant", "",
           "## Releases", "", *[entree(i) for i in versions(True)], ""] if en else []),
    ])

    blocs = [f"# Callrecorder · tout le site\n\nSource : {SITE}/ ; chaque page est séparée par une ligne « --- ».\n"]
    for i in infos:
        blocs.append(f"---\n\nURL : {i['url']}\n\n{i['texte']}\n")
    for md in ("agents.md", "en/agents.md"):
        if (RACINE / md).exists():
            blocs.append(f"---\n\nURL : {SITE}/{md}\n\n" + (RACINE / md).read_text(encoding="utf-8").strip() + "\n")
    sorties[RACINE / "llms-full.txt"] = "\n".join(blocs)
    return sorties


def indexnow():
    """Signale toutes les pages du sitemap aux moteurs qui suivent IndexNow (Bing, Yandex, Seznam…), une fois le
    site en ligne. La clé est le fichier `<32 caractères hexadécimaux>.txt` à la racine, qui contient la même chose."""
    import json
    import urllib.request
    cle = next(p.stem for p in RACINE.glob("*.txt") if re.fullmatch(r"[0-9a-f]{32}", p.stem))
    adresses = re.findall(r"<loc>([^<]+)</loc>", (RACINE / "sitemap.xml").read_text(encoding="utf-8"))
    hote = SITE.split("//")[1]
    corps = json.dumps({"host": hote, "key": cle, "keyLocation": f"{SITE}/{cle}.txt", "urlList": adresses}).encode()
    requete = urllib.request.Request("https://api.indexnow.org/indexnow", data=corps,
                                     headers={"Content-Type": "application/json; charset=utf-8"})
    with urllib.request.urlopen(requete) as reponse:
        print(f"IndexNow : {len(adresses)} pages signalées ({reponse.status}).")


def main():
    if "--indexnow" in sys.argv:
        return indexnow()
    verifie = "--verifie" in sys.argv
    perimes = []
    for chemin, contenu in construire().items():
        actuel = chemin.read_text(encoding="utf-8") if chemin.exists() else None
        if actuel != contenu:
            perimes.append(chemin.relative_to(RACINE).as_posix())
            if not verifie:
                chemin.write_text(contenu, encoding="utf-8")
    if verifie:
        print("À jour." if not perimes else "Plus à jour : " + ", ".join(perimes) + "\n  → python3 scripts/indexation.py")
        return 1 if perimes else 0
    print("Refaits : " + ", ".join(perimes) if perimes else "Rien à refaire.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
