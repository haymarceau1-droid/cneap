#!/usr/bin/env python3
"""Géolocalise les établissements et prépare les données de la carte.

Entrées : src/data/etablissements_raw.py
          contours de https://github.com/gregoiredavid/france-geojson (communes + régions « version simplifiée »)
Sorties : src/data/etablissements.json (liste avec lat/lon)
          assets/js/etablissements-data.js (contours SVG des régions + points, chargé par la carte)

Usage : python3 scripts/build_map_data.py /chemin/vers/france-geojson
"""
import json, math, sys, unicodedata, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src" / "data"))
from etablissements_raw import DATA, R, SLUG  # noqa: E402

GEO = Path(sys.argv[1] if len(sys.argv) > 1 else "/home/claude/gregoiredavid/france-geojson")

DEPTS = {
 "aura": "01 03 07 15 26 38 42 43 63 69 73 74", "bfc": "21 25 39 58 70 71 89 90", "bretagne": "22 29 35 56",
 "cvl": "18 28 36 37 41 45", "ge": "08 10 51 52 54 55 57 67 68 88", "hdf": "02 59 60 62 80", "idf": "75 77 78 91 92 93 94 95",
 "normandie": "14 27 50 61 76", "na": "16 17 19 23 24 33 40 47 64 79 86 87",
 "occitanie": "09 11 12 30 31 32 34 46 48 65 66 81 82", "pdl": "44 49 53 72 85", "paca": "04 05 06 13 83 84",
}
DEPTS = {k: set(v.split()) for k, v in DEPTS.items()}
# Outre-mer : (latitude, longitude) saisies à la main
OM = {"Houaïlou": (-21.28, 165.63, "Nouvelle-Calédonie"), "Sainte-Suzanne": (-20.91, 55.60, "La Réunion"),
      "Saint-Laurent-du-Maroni": (5.50, -54.03, "Guyane"), "Taravao": (-17.73, -149.31, "Polynésie française"),
      "Taiohae": (-8.91, -140.10, "Polynésie française (Marquises)")}
# Communes fusionnées ou renommées : nom du relevé -> nom actuel
ALIAS = {"Sigoulès": "Sigoulès-et-Flaujagues", "Mauléon": "Mauléon", "Vals-près-le-Puy": "Vals-près-le-Puy",
         "Pézens": "Pézens", "Pierrefonds": "Pierrefonds", "Blain": "Blain"}


# Homonymes : département à retenir
DEPT_HINT = {"Saint-Flour": "15", "Segonzac": "16", "Saint-Palais": "64", "Monteils": "12", "Rignac": "12"}
# Communes absentes du fond de carte (fusions récentes) : (latitude, longitude) saisies à la main
MANUAL = {"La Roche-Jaudy": (48.7, -3.17), "Les Fontenelles": (47.28, 6.93), "Sigoulès": (44.80, 0.42),
          "Ruillé-sur-Loir": (47.76, 0.64), "Le Vernet-Chaméane": (45.56, 3.31)}


def norm(s):
    s = unicodedata.normalize("NFD", s.lower())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    s = re.sub(r"[^a-z0-9]+", " ", s).strip()
    s = re.sub(r"\bsaint(e?)\b", lambda m: "st" + m.group(1), s)
    return re.sub(r"^(le|la|les|l) ", "", s)  # « Le Pellerin » = « Pellerin (Le) »


def ring_centroid(ring):
    a = cx = cy = 0.0
    for (x0, y0), (x1, y1) in zip(ring, ring[1:]):
        c = x0 * y1 - x1 * y0
        a += c; cx += (x0 + x1) * c; cy += (y0 + y1) * c
    if abs(a) < 1e-12:
        xs = [p[0] for p in ring]; ys = [p[1] for p in ring]
        return sum(xs) / len(xs), sum(ys) / len(ys), 0.0
    return cx / (3 * a), cy / (3 * a), abs(a) / 2


def centroid(geom):
    polys = geom["coordinates"] if geom["type"] == "MultiPolygon" else [geom["coordinates"]]
    best = max((ring_centroid(p[0]) for p in polys), key=lambda t: t[2])
    return best[0], best[1]


print("Lecture des communes…")
communes = json.load(open(GEO / "communes-version-simplifiee.geojson", encoding="utf-8"))["features"]
index = {}
for f in communes:
    if not f.get("geometry"):
        continue
    code, nom = f["properties"]["code"], f["properties"]["nom"]
    index.setdefault(norm(nom), []).append((code, nom, centroid(f["geometry"])))

out, missing = [], []
for reg, name, town in DATA:
    rec = {"r": reg, "n": name, "t": town}
    if town in OM:
        rec["lat"], rec["lon"], rec["t"] = OM[town][0], OM[town][1], f"{town} ({OM[town][2]})"
    elif town:
        key = norm(ALIAS.get(town, town))
        cands = [c for c in index.get(key, []) if c[0][:2] in DEPTS[reg]]
        if not cands:  # communes fusionnées : « X-et-Y », « X-… »
            cands = [c for k, v in index.items() if k.startswith(key + " ") for c in v if c[0][:2] in DEPTS[reg]]
        if town in DEPT_HINT:
            cands = [c for c in cands if c[0][:2] == DEPT_HINT[town]]
        if not cands and town in MANUAL:
            rec["lat"], rec["lon"] = MANUAL[town]
        elif len(cands) >= 1:
            if len(cands) > 1:
                print("  ambigu :", town, [c[1] for c in cands], "→", cands[0][1])
            lon, lat = cands[0][2]
            rec["lat"], rec["lon"] = round(lat, 4), round(lon, 4)
        else:
            missing.append((reg, name, town))
    out.append(rec)

print(f"{len(out)} établissements, {sum('lat' in r for r in out)} géolocalisés")
for m in missing:
    print("  NON TROUVÉ :", m)
(ROOT / "src/data/etablissements.json").write_text(json.dumps(out, ensure_ascii=False, indent=0), encoding="utf-8")

# ---------- Carte : projection simple (plate carrée corrigée à 46,5°N) ----------
K, COS = 60.0, math.cos(math.radians(46.5))
LON0, LAT0 = -5.4, 51.3
proj = lambda lon, lat: ((lon - LON0) * COS * K, (LAT0 - lat) * K)
W, H = round(proj(9.8, 41.2)[0]), round(proj(9.8, 41.2)[1])

REG_SLUG = {"Île-de-France": "idf", "Centre-Val de Loire": "cvl", "Bourgogne-Franche-Comté": "bfc", "Normandie": "normandie",
            "Hauts-de-France": "hdf", "Grand Est": "ge", "Pays de la Loire": "pdl", "Bretagne": "bretagne", "Nouvelle-Aquitaine": "na",
            "Occitanie": "occitanie", "Auvergne-Rhône-Alpes": "aura", "Provence-Alpes-Côte d'Azur": "paca", "Corse": "corse"}
regions = []
for f in json.load(open(GEO / "regions-version-simplifiee.geojson", encoding="utf-8"))["features"]:
    g = f["geometry"]
    polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
    d = ""
    for p in polys:
        for ring in p:
            pts, last = [], None
            for lon, lat in ring:
                x, y = proj(lon, lat)
                q = (round(x, 1), round(y, 1))
                if q != last:
                    pts.append(q); last = q
            if len(pts) > 2:
                d += "M" + "L".join(f"{x:g},{y:g}" for x, y in pts) + "Z"
    regions.append({"id": REG_SLUG[f["properties"]["nom"]], "name": f["properties"]["nom"], "d": d})

points = []
for i, r in enumerate(out):
    if "lat" in r and r["r"] != "om":
        x, y = proj(r["lon"], r["lat"])
        points.append({"i": i, "x": round(x, 1), "y": round(y, 1)})
# Établissements dans la même commune : on les écarte légèrement pour qu'ils restent cliquables
groups = {}
for pt in points:
    groups.setdefault((pt["x"], pt["y"]), []).append(pt)
for g in groups.values():
    if len(g) > 1:
        for k, pt in enumerate(g):
            a = 2 * math.pi * k / len(g)
            pt["x"] = round(pt["x"] + 2.6 * math.cos(a), 1); pt["y"] = round(pt["y"] + 2.6 * math.sin(a), 1)
data = {"w": W, "h": H, "regions": regions, "points": points}
js = "/* Généré par scripts/build_map_data.py — ne pas modifier à la main */\nwindow.CNEAP_MAP=" + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + ";\n"
(ROOT / "assets/js/etablissements-data.js").write_text(js, encoding="utf-8")
print("carte :", W, "x", H, "—", len(js) // 1024, "Ko")
