"""Met à jour les listes de titres des tuiles. Bibliothèque standard uniquement."""
import json, os, urllib.request
from urllib.parse import quote
BASE = "https://raw.githubusercontent.com/Hoheyyyy/stremio-tuiles/main/addon"
CAT = "https://7a82163c306e-stremio-netflix-catalog-addon.baby-beamup.club/bmZ4LGRucCxhbXAsaGJtLGF0cCxjcGQ6OkZSOjE3OTg0OTI4MjAyNjc6MDowOg%3D%3D"
CINE = "https://v3-cinemeta.strem.io"
P = [("netflix", "Netflix", "nfx"), ("disney", "Disney+", "dnp"), ("prime", "Prime Video", "amp"),
     ("appletv", "Apple TV+", "atp"), ("hbomax", "HBO Max", "hbm"), ("canal", "Canal+", "cpd")]
ICI = os.path.dirname(os.path.abspath(__file__))

def lire(url):
    r = urllib.request.Request(url, headers={"User-Agent": "stremio-tuiles"})
    with urllib.request.urlopen(r, timeout=60) as f:
        return [m for m in json.load(f).get("metas", []) if str(m.get("id", "")).startswith("tt") and m.get("name")]

def ecrire(chemin, objet):
    p = os.path.join(ICI, "addon", chemin)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        json.dump(objet, f, ensure_ascii=False, indent=1)

def main():
    sorties = {}
    for t, k, l in (("movie", "films", "Films"), ("series", "series", "Séries")):
        listes = {c: lire(f"{CAT}/catalog/{t}/{c}.json") for _, _, c in P}
        connus = {m["id"] for x in listes.values() for m in x}
        autres, vus = [], set()
        for saut in range(0, 500, 50):
            for m in lire(f"{CINE}/catalog/{t}/top" + (f"/skip={saut}" if saut else "") + ".json"):
                if m["id"] not in connus and m["id"] not in vus:
                    vus.add(m["id"]); autres.append(m)
        metas = []
        for id, n, c in P + [("autres", "Autres", None)]:
            titres = (listes[c] if c else autres)[:100]
            if len(titres) < 10:
                raise SystemExit(f"Liste trop courte pour {n} ({t}) : {len(titres)}. Rien n'est modifié.")
            tid = f"tuile_{k}_{id}"
            m = dict(id=tid, type="movie", name=n, poster=f"{BASE}/img/{id}.png", posterShape="landscape",
                     background=f"{BASE}/img/{id}-fond.png",
                     description=f"{l} disponibles sur {n} en France." if c else f"{l} populaires absents des listes des six plateformes.".replace("Séries populaires absents", "Séries populaires absentes"))
            metas.append(m)
            grille = f"{CAT if c else CINE}/manifest.json"
            sorties[f"meta/movie/{tid}.json"] = {"meta": {**m, "links": [dict(name="Voir en grille d'affiches", category="Ouvrir",
                url=f"stremio:///discover/{quote(grille, safe='')}/{t}/{c or 'top'}")]}}
            sorties[f"stream/movie/{tid}.json"] = {"streams": [dict(
                name=x["name"], description=" · ".join(str(v) for v in (x["name"], x.get("releaseInfo"), x.get("imdbRating") and f"IMDb {x['imdbRating']}") if v),
                thumbnail=f"https://images.metahub.space/background/small/{x['id']}/img",
                externalUrl=f"stremio:///detail/{t}/{x['id']}") for x in titres]}
        sorties[f"catalog/{t}/plateformes-{k}.json"] = {"metas": metas}
    for chemin, objet in sorties.items():
        ecrire(chemin, objet)
    print(len(sorties), "fichiers écrits")

if __name__ == "__main__":
    main()
