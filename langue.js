// La langue du site : le français à la racine, l'anglais sous /en/ (décision du 21 décembre 2026). Chaque page nomme sa
// jumelle dans un <link rel="alternate" hreflang> (scripts/indexation.py).
// - Un choix gardé (le lien de langue de la barre, ou le bandeau) ramène toujours à sa langue.
// - Sans choix, si la langue du navigateur n'est pas celle de la page, un bandeau propose l'autre ; il ne redirige pas
//   tout seul, pour que les robots (qui n'ont ni choix ni mémoire) lisent chaque page dans sa langue.
(() => {
  const ici = document.documentElement.lang === "en" ? "en" : "fr";
  const autre = ici === "en" ? "fr" : "en";
  const jumelle = document.querySelector(`link[rel="alternate"][hreflang="${autre}"]`);
  if (!jumelle) return;
  const vers = new URL(jumelle.href).pathname + location.search + location.hash;
  let choix = null;
  try { choix = localStorage.getItem("langue"); } catch (e) {}
  if (choix === autre) { location.replace(vers); return; }
  const garde = l => { try { localStorage.setItem("langue", l); } catch (e) {} };
  // Un lien vers l'autre langue, ou vers la même, vaut un choix.
  document.addEventListener("click", e => {
    const a = e.target.closest("a[hreflang]");
    if (a && (a.hreflang === "fr" || a.hreflang === "en")) garde(a.hreflang);
  });
  if (choix) return;
  const nav = (navigator.languages && navigator.languages[0]) || navigator.language || "";
  if ((/^fr\b/i.test(nav) ? "fr" : "en") === ici) return;

  const textes = {
    en: { dit: "This page is also in English.", lien: "Read in English", reste: "Rester en français" },
    fr: { dit: "Cette page existe en français.", lien: "Lire en français", reste: "Stay in English" }
  }[autre];
  const pose = () => {
    const b = document.createElement("div");
    b.className = "langue-offre";
    b.lang = autre;
    b.innerHTML = `<p></p><a hreflang="${autre}"></a><button type="button" lang="${ici}"></button>`;
    b.querySelector("p").textContent = textes.dit;
    const a = b.querySelector("a");
    a.textContent = textes.lien;
    a.href = vers;
    const non = b.querySelector("button");
    non.textContent = textes.reste;
    non.addEventListener("click", () => { garde(ici); b.remove(); });
    const style = document.createElement("style");
    style.textContent = ".langue-offre{display:flex;flex-wrap:wrap;align-items:center;justify-content:center;gap:6px 16px;"
      + "padding:10px 16px;background:var(--group);color:var(--text);font-size:var(--t-note,15px);text-align:center}"
      + ".langue-offre p{margin:0}.langue-offre a{font-weight:600}"
      + ".langue-offre button{font:inherit;color:var(--secondary);background:none;border:0;padding:0;cursor:pointer;text-decoration:underline}"
      + "@media (pointer:coarse){.langue-offre a,.langue-offre button{min-height:44px;display:inline-flex;align-items:center}}";
    document.head.append(style);
    const ev = document.querySelector(".evitement");
    ev ? ev.after(b) : document.body.prepend(b);
  };
  if (document.body) pose(); else addEventListener("DOMContentLoaded", pose);
})();
