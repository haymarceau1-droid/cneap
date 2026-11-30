#!/usr/bin/env python3
"""Génère les pages HTML statiques du site CNEAP à partir de src/.

Usage :  python3 build.py
Sortie : les fichiers *.html à la racine du dépôt.
Le contenu (textes, filières, articles…) est défini dans ce fichier ;
l'en-tête, le menu et le pied de page sont dans src/partials/.
"""
from pathlib import Path
from html import escape

ROOT = Path(__file__).parent
SRC = ROOT / "src"
SITE = "CNEAP"
ARROW = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12h14m-7-7 7 7-7 7"/></svg>'
PIN = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 21s-7-6.2-7-11a7 7 0 0 1 14 0c0 4.800-7 11-7 11z"/><circle cx="12" cy="10" r="2.500"/></svg>'
SEARCH = '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg>'

partial = lambda n: (SRC / "partials" / n).read_text(encoding="utf-8")

# ----------------------------------------------------------------------------
# Coquille commune
# ----------------------------------------------------------------------------
SECTION = {"metiers": "metiers.html", "etablissements": "etablissements.html", "qui": "qui-sommes-nous.html", "emploi": "emploi.html",
           "certificateur": "certificateur.html", "actualites": "actualites.html", "publications": "publications.html", "contact": "contact.html"}

def menu_html(slug):
    """Menu plein écran, avec la rubrique courante marquée (aria-current)."""
    import re as _re
    m = partial("menu.html").strip()
    page = SECTION.get(slug) or ("metiers.html" if slug in {f["slug"] for f in FILIERES} else None) or ("actualites.html" if slug in {a["slug"] for a in ARTICLES} else None)
    if page:
        m = _re.sub(r'(<li[^>]*><a href="%s")' % _re.escape(page), r'\1 aria-current="page"', m, count=1)
    return m

def shell(slug, title, desc, main, home=False, scripts=()):
    css = '' if home else '\n<link rel="stylesheet" href="assets/css/pages.css">'
    return f'''<!doctype html>
<html lang="fr" class="no-js">
<script>document.documentElement.classList.remove("no-js")</script>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<!-- Version de travail : ne pas indexer (retirer à la mise en ligne) -->
<meta name="robots" content="noindex, nofollow, noarchive, nosnippet, noimageindex">
<meta name="googlebot" content="noindex, nofollow">
<title>{escape(title)}</title>
<meta name="description" content="{escape(desc, quote=True)}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=DM+Sans:opsz,wght@9..40,400;9..40,500;9..40,600;9..40,700&family=Plus+Jakarta+Sans:wght@300;400;500;600;700&display=swap" rel="stylesheet">
<link rel="icon" href="assets/img/logo-cneap.svg" type="image/svg+xml">
<link rel="stylesheet" href="assets/css/style.css">{css}
<link rel="stylesheet" href="assets/css/cookies.css">
</head>
<body>
<a class="skip" href="#contenu">Aller au contenu</a>

{partial("header.html").strip()}

<main id="contenu">
{main.strip()}
</main>

{partial("footer.html").strip()}

{menu_html(slug)}

<script src="assets/js/main.js" defer></script>
<script src="assets/js/cookies.js" defer></script>
{"".join(f'<script src="assets/js/{s}" defer></script>' + chr(10) for s in scripts).rstrip()}
</body>
</html>
'''

def write(name, html):
    (ROOT / name).write_text(html, encoding="utf-8")
    print("  ", name)

def crumbs(*items):
    """items : (libellé, lien|None) — le dernier est la page courante."""
    out = ['<a href="index.html">Accueil</a>']
    for label, href in items[:-1]:
        out.append(f'<i></i><a href="{href}">{label}</a>')
    out.append(f'<i></i><span aria-current="page">{items[-1][0]}</span>')
    return f'<nav class="crumbs wrap" aria-label="Fil d’Ariane">{"".join(out)}</nav>'

def phero(h1, lead="", actions="", center=False):
    cls = " phero--center" if center else ""
    lead_html = f'<p class="phero__lead reveal" style="--d:.4s">{lead}</p>' if lead else ""
    act = f'<div class="reveal" style="--d:.55s">{actions}</div>' if actions else ""
    return f'''<section class="phero wrap{cls}">
  <h1 data-split>{h1}</h1>
  <div class="phero__aside">{lead_html}{act}</div>
</section>'''

def sechead(title, p=""):
    para = f"<p>{p}</p>" if p else ""
    return f'<div class="psec__head"><h2 data-split>{title}</h2><span class="rule"></span>{para}</div>'

def cta(title, text, a1, a2="", img="horizon"):
    second = a2 or ""
    return f'''<section class="cta">
  <img src="assets/img/{img}.webp" alt="" loading="lazy">
  <div class="cta__in wrap">
    <h2 data-split>{title}</h2>
    <p>{text}</p>
    <div class="cta__actions reveal">{a1}{second}</div>
  </div>
</section>'''

# ----------------------------------------------------------------------------
# Données
# ----------------------------------------------------------------------------
LEVELS = {"college": "4e – 3e", "capa": "CAPa", "bacpro": "Bac pro", "btsa": "BTSA"}
VOIES = {"scolaire": "Scolaire", "apprentissage": "Apprentissage", "continue": "Formation continue"}

FILIERES = [
 dict(slug="vigne-et-vin", name="Vigne et vin", img="vigne", levels=["capa","bacpro","btsa"], voies=["scolaire","apprentissage","continue"],
  short="Du vignoble au chai, jusqu’à la commercialisation.",
  intro="De la conduite du vignoble à la vinification et à la vente : des formations ancrées dans les terroirs, au plus près des exploitations et des caves.",
  jobs=["Viticulteur·rice","Chef·fe de culture viticole","Technicien·ne de chai","Caviste","Conseiller·ère en vins"],
  diplomas=[("CAPa","CAPa Métiers de l’agriculture","Première qualification pour travailler à la vigne et au chai."),("Bac pro","Bac pro Conduite et gestion de l’entreprise vitivinicole","Piloter une exploitation viticole, de la vigne à la mise en marché."),("BTSA","BTSA Viticulture-Œnologie","Encadrer la production, la vinification et la commercialisation.")]),
 dict(slug="cheval", name="Cheval", img="cheval", levels=["college","capa","bacpro","btsa"], voies=["scolaire","apprentissage","continue"],
  short="Soins, élevage, équitation et gestion d’écurie.",
  intro="Soins, élevage, équitation et gestion d’écurie : des métiers de passion qui s’apprennent sur le terrain, au contact des chevaux.",
  jobs=["Palefrenier·ère soigneur·se","Éleveur·se de chevaux","Responsable d’écurie","Cavalier·ère professionnel·le","Technicien·ne en structure équestre"],
  diplomas=[("4e – 3e","4e et 3e de l’enseignement agricole","Découvrir les métiers du cheval tout en consolidant les bases."),("CAPa","CAPa Palefrenier soigneur","Soigner, nourrir et entretenir les chevaux au quotidien."),("Bac pro","Bac pro Conduite et gestion de l’entreprise hippique","Gérer une structure équestre et valoriser les chevaux."),("BTSA","BTSA Productions animales","Piloter un élevage ou une exploitation, analyser sa performance.")]),
 dict(slug="elevage", name="Élevage", img="elevage", levels=["capa","bacpro","btsa"], voies=["scolaire","apprentissage","continue"],
  short="Bovins, ovins, porcins, volailles : conduire un troupeau.",
  intro="Bovins, ovins, porcins, volailles : conduire un élevage, soigner les animaux et gérer une exploitation durable, de plus en plus connectée.",
  jobs=["Éleveur·se","Chef·fe d’exploitation","Salarié·e agricole","Technicien·ne d’élevage","Conseiller·ère agricole"],
  diplomas=[("CAPa","CAPa Métiers de l’agriculture","Réaliser les travaux courants d’un élevage."),("Bac pro","Bac pro Conduite et gestion de l’entreprise agricole","Conduire un système d’élevage et le gérer économiquement."),("BTSA","BTSA Analyse, conduite et stratégie de l’entreprise agricole","Analyser, décider et piloter une entreprise agricole.")]),
 dict(slug="foret", name="Forêt", img="foret", levels=["capa","bacpro","btsa"], voies=["scolaire","apprentissage","continue"],
  short="Sylviculture, travaux forestiers et gestion durable.",
  intro="Sylviculture, travaux forestiers, exploitation et gestion durable : des métiers de plein air pour entretenir et valoriser la forêt.",
  jobs=["Bûcheron·ne","Conducteur·rice d’engins forestiers","Technicien·ne forestier·ère","Gestionnaire forestier·ère"],
  diplomas=[("CAPa","CAPa Travaux forestiers","Planter, entretenir et exploiter les peuplements."),("Bac pro","Bac pro Forêt","Conduire des chantiers forestiers en sécurité."),("BTSA","BTSA Gestion forestière","Organiser la gestion durable d’un massif.")]),
 dict(slug="environnement", name="Environnement", img="environnement", levels=["bacpro","btsa"], voies=["scolaire","apprentissage","continue"],
  short="Protéger, gérer et valoriser les milieux naturels.",
  intro="Protéger, gérer et valoriser les milieux naturels et la biodiversité : des métiers pour accompagner la transition écologique des territoires.",
  jobs=["Technicien·ne de rivière","Animateur·rice nature","Garde de réserve naturelle","Chargé·e de mission environnement"],
  diplomas=[("Bac pro","Bac pro Gestion des milieux naturels et de la faune","Entretenir les milieux et suivre les espèces."),("BTSA","BTSA Gestion et protection de la nature","Concevoir et animer des projets de protection et de valorisation.")]),
 dict(slug="agroalimentaire", name="Agroalimentaire", img="agroalimentaire", levels=["bacpro","btsa"], voies=["scolaire","apprentissage","continue"],
  short="Transformer, contrôler et valoriser les produits.",
  intro="Transformer, contrôler et valoriser les produits alimentaires : des métiers au carrefour de la qualité, de la technique et de l’innovation.",
  jobs=["Opérateur·rice de production","Technicien·ne qualité","Conducteur·rice de ligne","Responsable de production"],
  diplomas=[("Bac pro","Bac pro Bio-industries de transformation","Conduire des lignes de production alimentaire."),("BTSA","BTSA Sciences et technologies des aliments","Maîtriser la qualité et l’innovation produit.")]),
 dict(slug="horticulture", name="Horticulture", img="horticulture", levels=["capa","bacpro","btsa"], voies=["scolaire","apprentissage","continue"],
  short="Fleurs, plantes, arbres : produire et vendre le végétal.",
  intro="Fleurs, plantes, arbres et pépinières : produire, conduire des cultures et vendre le végétal, en serre comme en plein champ.",
  jobs=["Horticulteur·rice","Pépiniériste","Maraîcher·ère","Chef·fe de culture"],
  diplomas=[("CAPa","CAPa Métiers de l’agriculture — production horticole","Réaliser les travaux de culture et de récolte."),("Bac pro","Bac pro Productions horticoles","Conduire une production végétale spécialisée."),("BTSA","BTSA Production horticole","Piloter une entreprise ou un atelier horticole.")]),
 dict(slug="paysage-amenagement", name="Paysage et aménagement", img="paysage", levels=["college","capa","bacpro","btsa"], voies=["scolaire","apprentissage","continue"],
  short="Créer, aménager et entretenir jardins et espaces verts.",
  intro="Créer, aménager et entretenir jardins, parcs et espaces verts : des métiers pour façonner des paysages durables, en ville comme à la campagne.",
  jobs=["Jardinier·ère paysagiste","Chef·fe d’équipe","Conducteur·rice de travaux","Dessinateur·rice paysagiste"],
  diplomas=[("4e – 3e","4e et 3e de l’enseignement agricole","Découvrir les métiers du paysage."),("CAPa","CAPa Travaux paysagers","Réaliser plantations, maçonneries paysagères et entretien."),("Bac pro","Bac pro Aménagements paysagers","Organiser et conduire des chantiers paysagers."),("BTSA","BTSA Aménagements paysagers","Concevoir, chiffrer et diriger des projets d’aménagement.")]),
 dict(slug="productions-vegetales", name="Productions végétales", img="productions-vegetales", levels=["capa","bacpro","btsa"], voies=["scolaire","apprentissage","continue"],
  short="Grandes cultures, maraîchage, arboriculture.",
  intro="Grandes cultures, maraîchage, arboriculture : comprendre le végétal et l’agronomie pour produire mieux, avec moins d’intrants.",
  jobs=["Agriculteur·rice","Maraîcher·ère","Arboriculteur·rice","Technicien·ne en agronomie","Conseiller·ère en cultures"],
  diplomas=[("CAPa","CAPa Métiers de l’agriculture","Assurer les travaux de culture courants."),("Bac pro","Bac pro Conduite et gestion de l’entreprise agricole","Conduire un système de cultures."),("BTSA","BTSA Agronomie : productions végétales","Conseiller et optimiser les itinéraires techniques.")]),
 dict(slug="services-aux-personnes", name="Services aux personnes", img="services-personnes", levels=["college","capa","bacpro","btsa"], voies=["scolaire","apprentissage","continue"],
  short="Accompagner, aider, animer sur les territoires.",
  intro="Accompagner, aider, animer : des métiers de la relation humaine au service des habitants, des familles et des territoires ruraux.",
  jobs=["Aide à domicile","Auxiliaire de vie","Agent·e d’accueil","Animateur·rice en milieu rural","Responsable de service"],
  diplomas=[("4e – 3e","4e et 3e de l’enseignement agricole","Un tremplin vers les métiers du service."),("CAPa","CAPa Services aux personnes et vente en espace rural","Accueillir, aider et conseiller."),("Bac pro","Bac pro Services aux personnes et aux territoires","Organiser des services et accompagner des publics."),("BTSA","BTSA Développement et animation des territoires ruraux","Animer et développer des projets de territoire.")]),
 dict(slug="vente-commerce", name="Vente et commerce", img="vente", levels=["bacpro","btsa"], voies=["scolaire","apprentissage","continue"],
  short="Conseiller, vendre, développer une clientèle.",
  intro="Conseiller, vendre, développer une clientèle : des métiers commerciaux ancrés dans l’agriculture, l’alimentaire et le végétal.",
  jobs=["Vendeur·se conseil","Technico-commercial·e","Responsable de rayon","Conseiller·ère en jardinerie"],
  diplomas=[("Bac pro","Bac pro Technicien conseil vente","Conseiller et vendre dans un domaine agricole ou alimentaire."),("BTSA","BTSA Technico-commercial","Prospecter, négocier et animer un portefeuille clients.")]),
 dict(slug="machinisme", name="Machinisme agroéquipements", img="machinisme", levels=["capa","bacpro","btsa"], voies=["scolaire","apprentissage","continue"],
  short="Conduire, régler et maintenir les agroéquipements.",
  intro="Conduire, régler et maintenir les tracteurs et agroéquipements : des métiers techniques, de plus en plus numériques et recherchés.",
  jobs=["Mécanicien·ne d’agroéquipements","Conducteur·rice d’engins","Technicien·ne de maintenance","Chef·fe d’atelier"],
  diplomas=[("CAPa","CAPa Maintenance des matériels","Entretenir et dépanner les matériels."),("Bac pro","Bac pro Agroéquipement","Conduire, régler et maintenir des équipements."),("BTSA","BTSA Génie des équipements agricoles","Gérer un parc de matériels et conseiller.")]),
]
for i, f in enumerate(FILIERES, 1):
    f["n"] = f"{i:02d}"

ARTICLES = [
 dict(slug="territoires-alliance", cat="territoires", catname="Territoires", img="territoires", date="12 novembre 2026",
  title="Des lycées agricoles au cœur des territoires : une alliance qui fait grandir l’avenir",
  excerpt="Ancrés dans leur région, les établissements du réseau travaillent main dans la main avec les agriculteurs, les entreprises et les collectivités.",
  body=["Chaque établissement du réseau CNEAP vit au rythme de son territoire. Exploitations, entreprises, collectivités et associations y sont des partenaires de longue date : ils accueillent des stagiaires, ouvrent leurs portes et participent à la définition des formations.",
        "Cette alliance fait grandir les jeunes comme les territoires. Elle permet d’adapter les cursus aux besoins locaux, d’ouvrir des perspectives d’emploi et de faire connaître les métiers du vivant.",
        "« Un lycée agricole, c’est d’abord un lieu où l’on apprend en faisant, au contact de professionnels », résume un directeur d’établissement."]),
 dict(slug="experience-pedagogique", cat="pedagogie", catname="Pédagogie", img="pedagogie", date="28 octobre 2026",
  title="CNEAP, lumière sur… une expérience pédagogique qui donne des ailes",
  excerpt="Projets collectifs, chantiers école, voyages d’études : plongée dans une pédagogie qui fait de chaque élève un acteur de son parcours.",
  body=["Dans plusieurs établissements, des équipes pédagogiques inventent de nouvelles façons d’apprendre : projets collectifs, chantiers-école, rencontres avec des professionnels, voyages d’études.",
        "Le point commun de ces démarches : placer l’élève en situation réelle, lui confier des responsabilités et l’aider à construire un projet qui lui ressemble.",
        "Les enseignants témoignent d’un effet visible sur la motivation, la confiance et la réussite."]),
 dict(slug="tribune-dantin", cat="tribune", catname="Tribune", img="horizon", date="15 octobre 2026",
  title="Tribune de Michel Dantin : l’éducation doit rester une promesse d’avenir",
  excerpt="À l’heure des grands défis agricoles et écologiques, une tribune pour défendre une éducation qui ouvre des perspectives à chaque jeune.",
  body=["L’éducation est le premier investissement d’une société. Dans l’enseignement agricole, elle prend un sens particulier : former celles et ceux qui nourriront, soigneront et feront vivre nos territoires.",
        "Cette promesse suppose des moyens, de la confiance envers les équipes et une vision de long terme.",
        "Elle suppose aussi de continuer à faire connaître des métiers porteurs de sens et d’emplois."]),
 dict(slug="portes-ouvertes-2027", cat="territoires", catname="Territoires", img="eleves-verger", date="3 octobre 2026",
  title="Portes ouvertes 2027 : les établissements vous accueillent dès janvier",
  excerpt="Visites, ateliers, rencontres avec les équipes et les élèves : le calendrier des portes ouvertes se précise partout en France.",
  body=["Chaque année, les établissements du réseau ouvrent leurs portes aux familles et aux futurs élèves. Visite des plateaux techniques, démonstrations, échanges avec les équipes : une occasion unique de se projeter.",
        "Les dates sont fixées par chaque établissement. Elles seront progressivement publiées sur leur fiche.",
        "Pensez à vous renseigner tôt : certaines formations organisent plusieurs journées dans l’année."]),
 dict(slug="apprentissage-alternance", cat="pedagogie", catname="Pédagogie", img="machinisme", date="21 septembre 2026",
  title="Apprendre en alternance : le pari gagnant des formations agricoles",
  excerpt="Du CAPa au BTSA, l’alternance permet d’apprendre un métier en l’exerçant. Retour sur un modèle qui séduit de plus en plus de jeunes.",
  body=["L’alternance associe temps de formation en établissement et temps en entreprise. Elle permet d’acquérir rapidement des gestes professionnels, de gagner en autonomie et de se constituer un réseau.",
        "Dans l’agriculture, l’agroéquipement, le paysage ou la vigne, de nombreux employeurs recrutent des apprentis qu’ils souhaitent garder.",
        "Les établissements accompagnent les jeunes dans la recherche d’une entreprise et le suivi de leur parcours."]),
 dict(slug="racine-numerique", cat="pedagogie", catname="Pédagogie", img="svn", date="9 septembre 2026",
  title="Numérique éducatif : le réseau Racine continue d’innover en classe",
  excerpt="Ressources partagées, formation des enseignants, expérimentations : le numérique au service de la réussite des élèves.",
  body=["Le réseau Racine rassemble des enseignants et des ressources pour accompagner l’usage du numérique en classe. Objectif : proposer des outils simples, utiles et partagés.",
        "Les équipes testent de nouvelles pratiques, en s’appuyant sur la mutualisation et le retour d’expérience.",
        "Un moyen de rapprocher les établissements et de faire circuler les bonnes idées."]),
]
CATNAMES = {"territoires": "Territoires", "pedagogie": "Pédagogie", "tribune": "Tribunes"}

REGIONS = [("Auvergne-Rhône-Alpes","auvergne-rhone-alpes"),("Bourgogne-Franche-Comté","bourgogne-franche-comte"),("Bretagne","bretagne"),("Centre-Val de Loire","centre-val-de-loire"),("Grand Est","grand-est"),("Hauts-de-France","hauts-de-france"),("Île-de-France","ile-de-france"),("Normandie","normandie"),("Nouvelle-Aquitaine","nouvelle-aquitaine"),("Occitanie","occitanie"),("Pays de la Loire","pays-de-la-loire"),("Provence-Alpes-Côte d’Azur","paca"),("Outre-mer","outre-mer")]

OFFERS = [
 ("enseignement","Enseignant·e en productions animales","Établissement du réseau","Pays de la Loire","CDI"),
 ("enseignement","Enseignant·e en aménagements paysagers","Établissement du réseau","Bretagne","CDD"),
 ("education","Conseiller·ère principal·e d’éducation","Établissement du réseau","Occitanie","CDI"),
 ("education","Surveillant·e d’internat","Établissement du réseau","Auvergne-Rhône-Alpes","CDD"),
 ("administration","Gestionnaire d’établissement","Établissement du réseau","Nouvelle-Aquitaine","CDI"),
 ("exploitations","Responsable d’exploitation pédagogique","Établissement du réseau","Normandie","CDI"),
]
CATS = [("enseignement","Enseignement &amp; formation","pedagogie"),("education","Éducation &amp; vie scolaire","eleves-verger"),("administration","Administration &amp; gestion","vente"),("exploitations","Exploitations &amp; ateliers","machinisme")]

import json, sys
sys.path.insert(0, str(SRC / "data"))
from etablissements_raw import R as REGCODE, SLUG as REGSLUG  # noqa: E402
ETABS = json.loads((SRC / "data" / "etablissements.json").read_text(encoding="utf-8"))
DEMO_ETABS_UNUSED = [
 ("pays-de-la-loire","Lycée agricole","vigne-et-vin|cheval"),("bretagne","Lycée agricole","elevage|paysage"),("occitanie","CFA / CFPPA","vigne-et-vin|agroalimentaire"),
 ("normandie","Lycée agricole","cheval|elevage"),("nouvelle-aquitaine","Lycée agricole","foret|environnement"),("auvergne-rhone-alpes","Lycée agricole","services|vente"),
 ("grand-est","Lycée agricole","vigne-et-vin|machinisme"),("hauts-de-france","CFA / CFPPA","productions-vegetales"),("centre-val-de-loire","Lycée agricole","horticulture|paysage"),
]
FILNAME = {f["slug"]: f["name"] for f in FILIERES}
FILNAME.update({"paysage": "Paysage", "services": "Services aux personnes", "vente": "Vente"})

# ----------------------------------------------------------------------------
# Pages
# ----------------------------------------------------------------------------
def page_index():
    body = (SRC / "pages" / "index.html").read_text(encoding="utf-8")
    write("index.html", shell("index", "CNEAP — Éduquer, former, agir pour nos territoires",
        "Le CNEAP fédère plus de 180 établissements d'enseignement agricole privés qui forment aux métiers de la nature et du vivant, de la 4e au BTSA.",
        body, home=True))

def fcard(f, delay=0):
    lv = " ".join(f["levels"] + f["voies"])
    tags = "".join(f"<span>{LEVELS[l]}</span>" for l in f["levels"])
    return f'''<a class="fcard reveal" style="--d:{delay:.2f}s" href="filiere-{f["slug"]}.html" data-cat="{lv}" data-cursor="Voir">
  <div class="fcard__img"><span class="fcard__n">{f["n"]}</span><img src="assets/img/{f["img"]}.webp" alt="" loading="lazy"><span class="fcard__go">{ARROW}</span></div>
  <div><h3>{f["name"]}</h3><p>{f["short"]}</p></div>
  <div class="tags">{tags}</div>
</a>'''

def page_metiers():
    tabs = [("all", "Tous")] + [(k, v) for k, v in LEVELS.items()] + [("apprentissage", "Apprentissage"), ("continue", "Formation continue")]
    tabs_html = "".join('<button type="button" data-filter="%s"%s>%s</button>' % (k, ' class="is-on"' if k == "all" else "", v) for k, v in tabs)
    cards = "".join(fcard(f, (i % 4) * .06) for i, f in enumerate(FILIERES))
    main = f'''{crumbs(("Métiers", None))}
{phero("Découvrir<br>les métiers", "12 filières pour apprendre les métiers de la nature et du vivant, de la 4e au BTSA, à l’école, en apprentissage ou en formation continue.")}
<div class="pbanner pbanner--wrap reveal"><img src="assets/img/eleves-verger.webp" alt="Des élèves dans un verger pendant un cours" fetchpriority="high"></div>
<section class="psec wrap">
  <div class="filterbar">
    <div class="tabs" role="group" aria-label="Filtrer par niveau ou par voie" data-for="#filieres" data-param="niveau">{tabs_html}</div>
    <span class="kicker">12 filières</span>
  </div>
  <div class="fgrid" id="filieres">{cards}</div>
  <p class="empty" data-empty hidden>Aucune filière ne correspond à ce filtre.</p>
</section>
<section class="psec psec--tint">
  <div class="wrap">
    {sechead("Comment ça marche ?", "Un parcours possible à chaque étape.")}
    <div class="values">
      <article class="value reveal"><span class="n">01</span><h3>De la 4e au Bac</h3><p>Dès la 4e, on découvre les métiers par la pratique, puis on prépare un CAPa ou un Bac professionnel.</p></article>
      <article class="value reveal" style="--d:.08s"><span class="n">02</span><h3>Jusqu’au BTSA</h3><p>Le BTSA, en deux ans après le Bac, ouvre sur l’emploi, la poursuite d’études ou la création d’entreprise.</p></article>
      <article class="value reveal" style="--d:.16s"><span class="n">03</span><h3>Tout au long de la vie</h3><p>Apprentissage, reconversion ou certification : les établissements accueillent aussi les adultes.</p></article>
    </div>
  </div>
</section>
{cta("Un projet ?<br>Parlons-en", "Les équipes des établissements vous aident à choisir la formation qui correspond à votre projet.", '<a class="btn btn--white" href="etablissements.html">Trouver un établissement</a>', '<a class="btn btn--ghost" href="contact.html">Nous contacter</a>')}'''
    write("metiers.html", shell("metiers", "Découvrir les métiers — CNEAP", "Les 12 filières de l’enseignement agricole privé : vigne, cheval, élevage, forêt, paysage, services… de la 4e au BTSA.", main))

def page_filiere(f, idx):
    others = [FILIERES[(idx + k) % len(FILIERES)] for k in (1, 2, 3)]
    levels_rows = "".join(f'<div class="level reveal"><b>{l}</b><div><h3>{t}</h3><p>{d}</p></div></div>' for l, t, d in f["diplomas"])
    jobs = "".join(f"<li>{j}</li>" for j in f["jobs"])
    lv = " · ".join(LEVELS[l] for l in f["levels"])
    voies = " · ".join(VOIES[v] for v in f["voies"])
    more = "".join(fcard(o, k * .08) for k, o in enumerate(others))
    main = f'''<section class="fhero">
  <img src="assets/img/{f["img"]}.webp" alt="" fetchpriority="high">
  <div class="fhero__in wrap">
    <nav class="crumbs" aria-label="Fil d’Ariane"><a href="index.html">Accueil</a><i></i><a href="metiers.html">Métiers</a><i></i><span aria-current="page">{f["name"]}</span></nav>
    <p class="kicker" style="color:#cfe0f3">Filière {f["n"]} / 12</p>
    <h1 data-split>{f["name"]}</h1>
    <p class="reveal" style="--d:.4s">{f["intro"]}</p>
  </div>
</section>
<section class="psec wrap">
  <div class="hl reveal">
    <div><span class="kicker">Niveaux</span><b>{("4e" if f["levels"][0]=="college" else LEVELS[f["levels"][0]])} → BTSA</b><span>{lv}</span></div>
    <div><span class="kicker">Voies</span><b>{len(f["voies"])}</b><span>{voies}</span></div>
    <div><span class="kicker">Métiers</span><b>{len(f["jobs"])}+</b><span>débouchés possibles dans la filière</span></div>
  </div>
</section>
<section class="psec wrap" style="padding-top:0">
  <div class="fbody">
    <div>
      {sechead("Les formations")}
      <div class="levels">{levels_rows}</div>
    </div>
    <aside class="aside-card reveal">
      <p class="kicker">Débouchés</p>
      <h3>Les métiers de la filière</h3>
      <ul class="jobs">{jobs}</ul>
      <a class="btn btn--blue" href="etablissements.html">Trouver un établissement</a>
    </aside>
  </div>
</section>
<section class="psec psec--tint">
  <div class="wrap">
    {sechead("Autres filières")}
    <div class="fgrid" style="grid-template-columns:repeat(3,1fr)">{more}</div>
  </div>
</section>
{cta("Visiter, rencontrer,<br>s’inscrire", "Les portes ouvertes sont le meilleur moyen de découvrir une formation et de poser toutes vos questions.", '<a class="btn btn--white" href="etablissements.html#portes-ouvertes">Voir les portes ouvertes</a>', '<a class="btn btn--ghost" href="contact.html">Nous contacter</a>', img=f["img"])}'''
    write(f"filiere-{f['slug']}.html", shell(f["slug"], f"{f['name']} — filière — CNEAP", f["intro"], main))

def page_etablissements():
    counts = {}
    for e in ETABS: counts[e["r"]] = counts.get(e["r"], 0) + 1
    chips = f'<button type="button" class="is-on" data-region-chip="all">Toute la France <small>{len(ETABS)}</small></button>' + "".join(
        f'<button type="button" data-region-chip="{c}" data-slug="{REGSLUG[c]}">{REGCODE[c]} <small>{counts[c]}</small></button>' for c in REGCODE)
    items = ""
    for i, e in enumerate(ETABS):
        items += (f'<li class="etab" data-i="{i}" data-region="{e["r"]}" tabindex="-1">'
                  f'<small>{REGCODE[e["r"]]}</small><h3>{escape(e["n"])}</h3><p>{escape(e["t"] or "")}</p>'
                  f'<button type="button" class="etab__loc" aria-label="Localiser {escape(e["n"], quote=True)} sur la carte">{PIN}<span>Voir sur la carte</span></button></li>')
    main = f'''{crumbs(("Établissements", None))}
{phero("Trouver un<br>établissement", f"{len(ETABS)} établissements dans toute la France, de la métropole aux outre-mer. Cherchez par nom ou par ville, ou explorez la carte par région.", center=True)}
<section class="wrap finder" data-finder style="padding-bottom:clamp(48px,6vw,88px)">
  <form class="finder__search reveal" role="search" onsubmit="return false">{SEARCH}<input type="search" placeholder="Nom ou ville" aria-label="Rechercher un établissement"><button aria-label="Lancer la recherche">{ARROW}</button></form>
  <div class="chipbar reveal" style="--d:.1s" role="group" aria-label="Filtrer par région">{chips}</div>
  <div class="finder__grid">
    <div class="finder__list">
      <div class="results__bar"><span data-result-count aria-live="polite">{len(ETABS)} établissements</span><small>Relevé cneap.fr</small></div>
      <ul class="etab-list" data-list>{items}</ul>
      <p class="empty" data-empty hidden>Aucun établissement ne correspond à votre recherche.</p>
    </div>
    <div class="map" data-map aria-label="Carte des établissements du réseau CNEAP">
      <div class="map__stage"><noscript><p class="empty">La carte nécessite JavaScript : la liste ci-contre reste complète.</p></noscript></div>
      <div class="map__tip" role="status" hidden></div>
      <button type="button" class="map__reset" data-map-reset hidden>Voir toute la France</button>
    </div>
  </div>
</section>
<section id="portes-ouvertes" class="jpo-band">
  <img src="assets/img/eleves-verger.webp" alt="Des élèves dans un verger" loading="lazy">
  <div><p class="kicker" style="color:#cfe0f3">Portes ouvertes</p><h2 data-split>Venez visiter<br>près de chez vous</h2><p>Chaque établissement fixe ses dates de portes ouvertes. Elles sont publiées sur sa fiche : visitez, échangez avec les équipes et les élèves.</p><a class="btn btn--white" href="contact.html">Être informé·e des dates</a></div>
</section>
<section class="steps" style="border-top:0;min-height:0">
  <article class="step reveal" style="padding-top:36px"><span class="step__n">01</span><h3>S’informer</h3><p>Explorez les filières et les niveaux de formation.</p><a class="ulink" href="metiers.html">Découvrir les métiers</a></article>
  <article class="step reveal" style="padding-top:36px"><span class="step__n">02</span><h3>Visiter</h3><p>Rencontrez les équipes et les élèves aux portes ouvertes.</p><a class="ulink" href="#portes-ouvertes">Voir les dates</a></article>
  <article class="step reveal" style="padding-top:36px"><span class="step__n">03</span><h3>S’inscrire</h3><p>Contactez directement l’établissement choisi.</p><a class="ulink" href="contact.html">Nous contacter</a></article>
  <a class="step-card" href="metiers.html"><div><h3>Quelle formation<br>pour moi ?</h3><span>12 filières →</span></div><img src="assets/img/paysage.webp" alt="" loading="lazy"></a>
</section>'''
    write("etablissements.html", shell("etablissements", "Trouver un établissement — CNEAP", f"Carte et liste des {len(ETABS)} établissements d’enseignement agricole privés du réseau CNEAP, par région, nom ou ville.", main, scripts=("etablissements-data.js", "etablissements.js")))

def page_qui():
    main = f'''{crumbs(("Qui sommes-nous ?", None))}
{phero("Le réseau<br>CNEAP", "Un réseau d’établissements d’enseignement agricole privés, sous contrat avec l’État, au service des jeunes, des adultes et des territoires.")}
<div class="pbanner pbanner--wrap reveal"><img src="assets/img/territoires.webp" alt="Des élèves échangent avec des agriculteurs dans un champ" fetchpriority="high"></div>

<section class="psec wrap" id="projet">
  <div class="split2">
    <p class="label"><span class="dot"></span>Notre projet</p>
    <div>
      <p class="about__text" data-split="fade">Le CNEAP fédère plus de 180 établissements d’enseignement agricole privés. Sous contrat d’association avec l’État et composante agricole de l’Enseignement catholique, il éduque, forme et agit pour les territoires.</p>
    </div>
  </div>
  <div class="values" style="margin-top:56px">
    <article class="value reveal"><span class="n">01</span><h3>Éduquer</h3><p>Accompagner chaque jeune dans sa construction personnelle, avec exigence et bienveillance.</p></article>
    <article class="value reveal" style="--d:.08s"><span class="n">02</span><h3>Former</h3><p>Préparer aux diplômes et aux métiers de la nature et du vivant, de la 4e au BTSA.</p></article>
    <article class="value reveal" style="--d:.16s"><span class="n">03</span><h3>Agir</h3><p>S’engager pour des territoires vivants, des transitions réussies et une agriculture d’avenir.</p></article>
  </div>
</section>

<section class="psec psec--blue" id="chiffres">
  <div class="wrap">
    {sechead("Le réseau en chiffres")}
    <dl class="pstats reveal">
      <div><dt data-count-to="180" data-suffix="+">180+</dt><dd>établissements</dd></div>
      <div><dt data-count-to="42250">42 250</dt><dd>jeunes de la 4e au BTSA</dd></div>
      <div><dt data-count-to="10550">10 550</dt><dd>apprentis</dd></div>
      <div><dt data-count-to="90" data-suffix=" %">90 %</dt><dd>de taux de réussite</dd></div>
    </dl>
  </div>
</section>

<section class="psec wrap" id="reperes">
  {sechead("Repères", "Ce qui définit le réseau.")}
  <div class="landmarks">
    <div class="landmark reveal"><b>1975</b><div><h3>Une coordination nationale</h3><p>Depuis 1975, le CNEAP anime et représente les établissements d’enseignement agricole privés auprès de l’État et des partenaires.</p></div></div>
    <div class="landmark reveal"><b>État</b><div><h3>Sous contrat d’association</h3><p>Les établissements préparent aux diplômes du ministère de l’Agriculture, avec des enseignants rémunérés par l’État.</p></div></div>
    <div class="landmark reveal"><b>12</b><div><h3>Douze filières</h3><p>Vigne, cheval, élevage, forêt, paysage, services aux personnes, agroéquipement… des métiers pour tous les projets.</p></div></div>
    <div class="landmark reveal"><b>Paris</b><div><h3>Un siège national</h3><p>La coordination nationale est installée dans le 5e arrondissement de Paris.</p></div></div>
  </div>
  <p class="note-maquette">Repères proposés pour la maquette : le texte définitif (dates clés, gouvernance, instances) est à valider avec le CNEAP.</p>
</section>

<section class="psec psec--tint" id="enseignement-catholique">
  <div class="wrap">
    {sechead("Un réseau, des partenaires")}
    <div class="rows">
      <article class="rowcard reveal"><div class="imgw"><img src="assets/img/paysage.webp" alt="" loading="lazy"></div><h3>Enseignement catholique</h3><p>Le CNEAP est la composante agricole de l’Enseignement catholique et partage son projet éducatif.</p></article>
      <article class="rowcard reveal" style="--d:.08s"><div class="imgw"><img src="assets/img/productions-vegetales.webp" alt="" loading="lazy"></div><h3>Coopération internationale</h3><p>Des projets solidaires menés avec SolidaCoop pour former et accompagner à l’international.</p><a class="ulink" href="https://solidacoop.cneap.fr/accueil/">Découvrir SolidaCoop</a></article>
      <article class="rowcard reveal" style="--d:.16s"><div class="imgw"><img src="assets/img/pedagogie.webp" alt="" loading="lazy"></div><h3>Numérique éducatif</h3><p>Le réseau Racine mutualise ressources et pratiques pour innover en classe.</p><a class="ulink" href="https://racine.cneap.fr/">Découvrir Racine</a></article>
    </div>
  </div>
</section>
{cta("Rejoignez<br>le réseau", "Enseignants, formateurs, personnels éducatifs et administratifs : les établissements recrutent partout en France.", '<a class="btn btn--white" href="emploi.html">Voir les offres</a>', '<a class="btn btn--ghost" href="contact.html">Nous contacter</a>', img="eleves-verger")}'''
    write("qui-sommes-nous.html", shell("qui", "Qui sommes-nous ? — CNEAP", "Le CNEAP : projet, repères et chiffres du réseau d’enseignement agricole privé sous contrat avec l’État.", main))

def page_emploi():
    tabs = '<button type="button" data-filter="all" class="is-on">Toutes</button>' + "".join(f'<button type="button" data-filter="{k}">{n}</button>' for k, n, _ in CATS)
    cats = "".join(f'<a class="cat reveal" style="--d:{i*.07:.2f}s" href="emploi.html?cat={k}#offres"><img src="assets/img/{im}.webp" alt="" loading="lazy"><span>{n} ↗</span></a>' for i, (k, n, im) in enumerate(CATS))
    offers = "".join(f'''<a class="offer" href="contact.html" data-cat="{c}"><div><h3>{t}</h3><p>{e}</p></div><span class="meta">{r}</span><span class="meta">{k}</span><span class="circle">{ARROW}</span></a>''' for c, t, e, r, k in OFFERS)
    main = f'''{crumbs(("Offres d’emploi", None))}
{phero("Rejoindre<br>le réseau", "Enseignants, formateurs, personnels éducatifs et administratifs : les établissements du réseau recrutent partout en France.", '<a class="btn btn--blue" href="#offres">Voir les offres</a>')}
<section class="psec wrap" style="padding-top:0"><div class="catgrid">{cats}</div></section>
<section class="psec wrap" id="offres" style="padding-top:0">
  {sechead("Les offres", "Exemples d’offres de démonstration.")}
  <div class="filterbar"><div class="tabs" role="group" aria-label="Filtrer par métier" data-for="#liste-offres" data-param="cat">{tabs}</div></div>
  <div class="offers" id="liste-offres">{offers}</div>
  <p class="empty" data-empty hidden>Aucune offre dans cette catégorie pour le moment.</p>
</section>
<section class="psec psec--tint">
  <div class="wrap">
    {sechead("Comment candidater ?")}
    <div class="stepsrow reveal">
      <article><span class="n">01</span><h3>Choisir une offre</h3><p>Parcourez les offres par métier et par région.</p></article>
      <article><span class="n">02</span><h3>Contacter l’établissement</h3><p>La candidature s’adresse directement à l’établissement qui recrute.</p></article>
      <article><span class="n">03</span><h3>Rencontrer l’équipe</h3><p>Échangez avec la direction et l’équipe pédagogique.</p></article>
    </div>
  </div>
</section>
{cta("Pas d’offre<br>qui vous correspond ?", "Faites-nous part de votre projet : nous transmettrons votre candidature spontanée aux établissements concernés.", '<a class="btn btn--white" href="contact.html">Candidature spontanée</a>', img="eleves-verger")}'''
    write("emploi.html", shell("emploi", "Offres d’emploi — CNEAP", "Rejoignez le réseau : offres d’enseignement, d’éducation, d’administration et d’exploitation dans les établissements du CNEAP.", main))

def page_certificateur():
    main = f'''{crumbs(("CNEAP Certificateur", None))}
{phero("CNEAP<br>Certificateur", "Le CNEAP conçoit et délivre deux certifications professionnelles, portées par les établissements de son réseau.")}
<section class="wrap" id="svn">
  <div class="cert">
    <div class="cert__img reveal"><img src="assets/img/svn.webp" alt="" loading="lazy"></div>
    <div class="cert__body reveal"><b>SVN</b><h2>Surveillant-Visiteur de Nuit</h2><p>Une certification pour exercer la surveillance et l’accompagnement des élèves en internat, de nuit, dans un cadre sécurisant et bienveillant.</p>
      <dl class="facts" style="max-width:520px"><div><dt>Public</dt><dd>Personnes en reconversion ou en emploi dans l’éducation</dd></div><div><dt>Lieu</dt><dd>Établissements du réseau</dd></div><div><dt>Voie</dt><dd>Formation continue, VAE</dd></div></dl>
      <a class="btn btn--blue" href="contact.html">En savoir plus</a></div>
  </div>
</section>
<section class="wrap" id="afta">
  <div class="cert cert--rev">
    <div class="cert__img reveal"><img src="assets/img/pedagogie.webp" alt="" loading="lazy"></div>
    <div class="cert__body reveal"><b>AFTA</b><h2>Animateur Formateur en technologies agricoles</h2><p>Une certification pour animer des formations et transmettre les savoir-faire techniques de l’agriculture, en établissement comme en entreprise.</p>
      <dl class="facts" style="max-width:520px"><div><dt>Public</dt><dd>Professionnels du secteur, formateurs</dd></div><div><dt>Lieu</dt><dd>Établissements du réseau</dd></div><div><dt>Voie</dt><dd>Formation continue, VAE</dd></div></dl>
      <a class="btn btn--blue" href="contact.html">En savoir plus</a></div>
  </div>
</section>
<section class="psec psec--tint">
  <div class="wrap">
    {sechead("Obtenir une certification")}
    <div class="stepsrow reveal">
      <article><span class="n">01</span><h3>Vérifier son éligibilité</h3><p>Chaque certification a ses prérequis et son public.</p></article>
      <article><span class="n">02</span><h3>Se former ou valider l’expérience</h3><p>Par la formation continue ou la validation des acquis de l’expérience.</p></article>
      <article><span class="n">03</span><h3>Être évalué·e</h3><p>Une évaluation organisée par le CNEAP et ses établissements.</p></article>
    </div>
    <p class="note-maquette">Modalités, référentiels et dates : textes de démonstration à remplacer par les informations officielles du CNEAP Certificateur.</p>
  </div>
</section>
<section class="faq wrap">
  <div class="faq__side"><div class="sec-head sec-head--tight"><h2 data-split>FAQ</h2><span class="rule"></span></div></div>
  <div class="faq__list reveal">
    <details open><summary>Qu’est-ce qu’un certificateur ?</summary><p>Un organisme qui conçoit une certification professionnelle, en définit le référentiel et en délivre le titre.</p></details>
    <details><summary>Peut-on valider son expérience (VAE) ?</summary><p>Oui, les deux certifications sont accessibles par la validation des acquis de l’expérience.</p></details>
    <details><summary>Comment se renseigner ?</summary><p>Contactez l’équipe du CNEAP ou l’établissement le plus proche de chez vous.</p></details>
  </div>
</section>'''
    write("certificateur.html", shell("certificateur", "CNEAP Certificateur — SVN et AFTA", "Le CNEAP conçoit et délivre deux certifications professionnelles : SVN (Surveillant-Visiteur de Nuit) et AFTA.", main))

def post_card(a, lead=False):
    cls = "post reveal post--lead" if lead else "post reveal"
    exc = f'<p class="post__excerpt">{a["excerpt"]}</p>' if lead else ""
    inner = f'<img src="assets/img/{a["img"]}.webp" alt="" loading="lazy"><div><div class="post__meta"><span><i class="dot"></i>{a["catname"]}</span><span class="post__date">{a["date"]}</span></div><h3>{a["title"]}</h3>{exc}</div>' if lead else \
            f'<img src="assets/img/{a["img"]}.webp" alt="" loading="lazy"><div class="post__meta"><span><i class="dot"></i>{a["catname"]}</span><span class="post__date">{a["date"]}</span></div><h3>{a["title"]}</h3>'
    return f'<a data-cursor="Lire" class="{cls}" href="article-{a["slug"]}.html" data-cat="{a["cat"]}">{inner}</a>'

def page_actualites():
    tabs = '<button type="button" data-filter="all" class="is-on">Toutes</button>' + "".join(f'<button type="button" data-filter="{k}">{v}</button>' for k, v in CATNAMES.items())
    cards = post_card(ARTICLES[0], lead=True) + "".join(post_card(a) for a in ARTICLES[1:])
    main = f'''{crumbs(("Actualités", None))}
{phero("La vie<br>du réseau", "Territoires, pédagogie, tribunes : les actualités des établissements et de la coordination nationale.", center=True)}
<section class="news news--page wrap">
  <div class="news__bar"><div class="tabs" role="group" aria-label="Filtrer par thème" data-for="#actus-grid" data-param="theme">{tabs}</div></div>
  <div class="news__grid" id="actus-grid">{cards}</div>
  <p class="empty" data-empty hidden>Aucun article dans cette catégorie.</p>
</section>
{cta("Restez informé·e", "Suivez le réseau sur les réseaux sociaux ou écrivez-nous pour recevoir les actualités.", '<a class="btn btn--white" href="contact.html">Nous contacter</a>')}'''
    write("actualites.html", shell("actualites", "Actualités — CNEAP", "Les actualités du réseau CNEAP : territoires, pédagogie, tribunes.", main))

def page_article(a, idx):
    others = [x for x in ARTICLES if x is not a][:3]
    body = "".join(f"<p>{p}</p>" if not p.startswith("«") else f'<blockquote class="quote">{p}</blockquote>' for p in a["body"])
    main = f'''{crumbs(("Actualités", "actualites.html"), (a["catname"], None))}
<header class="article__head wrap">
  <p class="kicker"><i class="dot"></i> {a["catname"]}</p>
  <h1 data-split>{a["title"]}</h1>
  <div class="article__meta reveal"><span>{a["date"]}</span><span>· 3 min de lecture</span></div>
</header>
<div class="pbanner pbanner--wrap article__cover reveal"><img src="assets/img/{a["img"]}.webp" alt="" fetchpriority="high"></div>
<article class="wrap" style="padding-bottom:clamp(56px,7vw,100px)">
  <div class="prose article__body reveal">
    <p class="lead">{a["excerpt"]}</p>
    {body}
    <p class="note-maquette">Texte de démonstration, à remplacer par l’article définitif.</p>
    <div class="share"><span>Partager</span><a class="circle" href="https://www.linkedin.com/company/cneap/" aria-label="LinkedIn"><svg viewBox="0 0 24 24"><path d="M16 8a6 6 0 0 1 6 6v7h-4v-7a2 2 0 0 0-4 0v7h-4v-7a6 6 0 0 1 6-6zM2 9h4v12H2z"/><circle cx="4" cy="4" r="2"/></svg></a><a class="circle" href="https://www.facebook.com/cneap" aria-label="Facebook"><svg viewBox="0 0 24 24"><path d="M18 2h-3a5 5 0 0 0-5 5v3H7v4h3v8h4v-8h3l1-4h-4V7a1 1 0 0 1 1-1h3z"/></svg></a></div>
  </div>
</article>
<section class="psec psec--tint news news--page" style="padding-top:clamp(56px,7vw,100px)">
  <div class="wrap">
    {sechead("À lire aussi")}
    <div class="news__grid">{"".join(post_card(o) for o in others)}</div>
  </div>
</section>'''
    write(f"article-{a['slug']}.html", shell(a["slug"], f"{a['title']} — CNEAP", a["excerpt"], main))

PUBS = [
 ("Rapport d’activité","Le CNEAP en 2025","Rapport","bleu"),("Projet éducatif","Éduquer, former, agir","Brochure","deep"),
 ("Guide","Choisir sa formation agricole","Guide","green"),("Lettre du CNEAP","Lettre d’information","Lettre","light"),
 ("Plaquette","Le réseau CNEAP en bref","Plaquette","deep"),("Guide","Apprendre en alternance","Guide","bleu"),
 ("Numérique","Les ressources du réseau Racine","Dossier","light"),("Charte","Charte du réseau","Charte","green"),
]
def page_publications():
    cls = {"bleu": "", "deep": " pub__cover--deep", "green": " pub__cover--green", "light": " pub__cover--light"}
    kinds = sorted({p[2] for p in PUBS})
    tabs = '<button type="button" data-filter="all" class="is-on">Toutes</button>' + "".join(f'<button type="button" data-filter="{k.lower()}">{k}</button>' for k in kinds)
    logo = lambda c: "logo-cneap-blanc" if c in ("bleu", "deep", "green") else "logo-cneap"
    cards = "".join(f'''<a class="pub reveal" style="--d:{(i%4)*.06:.2f}s" href="contact.html" data-cat="{k.lower()}"><div class="pub__cover{cls[c]}"><img src="assets/img/{logo(c)}.svg" alt=""><strong>{t}</strong></div><div><div class="pub__meta"><span>{k}</span><span>PDF</span></div><h3>{h}</h3></div></a>''' for i, (h, t, k, c) in enumerate(PUBS))
    main = f'''{crumbs(("Publications", None))}
{phero("Publications", "Rapports, guides, lettres d’information : toutes les ressources du réseau, à lire et à télécharger.", center=True)}
<section class="psec wrap" style="padding-top:0">
  <div class="filterbar"><div class="tabs" role="group" aria-label="Filtrer par type" data-for="#pubs" data-param="type">{tabs}</div></div>
  <div class="pubgrid" id="pubs">{cards}</div>
  <p class="note-maquette">Titres de démonstration : les documents réels seront ajoutés avec leurs liens de téléchargement.</p>
</section>
{cta("Une question<br>sur une publication ?", "Écrivez à l’équipe du CNEAP : nous vous répondons rapidement.", '<a class="btn btn--white" href="contact.html">Nous contacter</a>')}'''
    write("publications.html", shell("publications", "Publications — CNEAP", "Rapports, guides et lettres d’information du CNEAP.", main))

def page_contact():
    main = f'''{crumbs(("Contact", None))}
{phero("Nous<br>contacter", "Une question sur une formation, un établissement, une offre d’emploi ? L’équipe du CNEAP vous répond.")}
<section class="psec wrap" style="padding-top:0">
  <div class="contact">
    <div>
      <form class="form reveal" data-contact-form novalidate>
        <div class="field"><label for="prenom">Prénom</label><input id="prenom" name="prenom" autocomplete="given-name" required></div>
        <div class="field"><label for="nom">Nom</label><input id="nom" name="nom" autocomplete="family-name" required></div>
        <div class="field"><label for="email">E-mail</label><input id="email" name="email" type="email" autocomplete="email" required></div>
        <div class="field"><label for="tel">Téléphone (facultatif)</label><input id="tel" name="tel" type="tel" autocomplete="tel"></div>
        <div class="field field--full"><label for="sujet">Votre demande concerne</label>
          <select id="sujet" name="sujet" required><option value="">Choisir…</option><option>Une formation</option><option>Un établissement</option><option>Une offre d’emploi</option><option>Le CNEAP Certificateur</option><option>Une publication</option><option>Autre</option></select></div>
        <div class="field field--full"><label for="message">Message</label><textarea id="message" name="message" required></textarea></div>
        <label class="check field--full"><input type="checkbox" required><span>J’accepte que mes données soient utilisées pour répondre à ma demande, conformément à la politique de confidentialité.</span></label>
        <div class="field--full"><button class="btn btn--blue" type="submit">Envoyer le message</button></div>
      </form>
      <div class="thanks" data-thanks hidden><h2>Merci !</h2><p>Votre message est bien parti. Nous vous répondons dans les meilleurs délais.</p><a class="btn btn--blue" href="index.html" style="align-self:flex-start">Retour à l’accueil</a></div>
    </div>
    <aside class="contact__aside">
      <div class="coords reveal">
        <h2>Coordination nationale</h2>
        <dl>
          <div><dt>Adresse</dt><dd>284-288 rue Saint-Jacques<br>75005 Paris</dd></div>
          <div><dt>Téléphone</dt><dd><a href="tel:+33153737420">01 53 73 74 20</a></dd></div>
          <div><dt>Réseaux</dt><dd><a href="https://www.linkedin.com/company/cneap/">LinkedIn</a> · <a href="https://www.instagram.com/cneap_/">Instagram</a> · <a href="https://www.youtube.com/@CNEAP1">YouTube</a> · <a href="https://www.facebook.com/cneap">Facebook</a></dd></div>
        </dl>
      </div>
      <div class="contact__help reveal"><p class="kicker">Une formation en tête ?</p><p>Pour vous inscrire, contactez directement l’établissement choisi.</p><a class="ulink" href="etablissements.html">Trouver un établissement</a></div>
    </aside>
  </div>
</section>'''
    write("contact.html", shell("contact", "Contact — CNEAP", "Contactez la coordination nationale du CNEAP : formulaire, adresse et téléphone.", main))

def legal(slug, title, intro, sections):
    secs = "".join(f"<h2>{h}</h2>{p}" for h, p in sections)
    main = f'''{crumbs((title, None))}
{phero(title, intro)}
<section class="psec wrap" style="padding-top:0"><div class="prose reveal">{secs}<p class="note-maquette">Texte-type de démonstration : à compléter et faire valider (éditeur, hébergeur, DPO, conformité) avant la mise en ligne.</p></div></section>'''
    write(f"{slug}.html", shell(slug, f"{title} — CNEAP", intro, main))

def page_legal():
    legal("mentions-legales", "Mentions légales", "Informations légales relatives au site du CNEAP.", [
      ("Éditeur du site", "<p>CNEAP — 284-288 rue Saint-Jacques, 75005 Paris. Téléphone : <a href=\"tel:+33153737420\">01 53 73 74 20</a>.</p>"),
      ("Directeur de la publication", "<p>À compléter.</p>"),
      ("Hébergeur", "<p>À compléter.</p>"),
      ("Propriété intellectuelle", "<p>Les contenus de ce site (textes, images, logos) sont protégés. Toute reproduction sans autorisation est interdite.</p>"),
      ("Données personnelles", "<p>Les données collectées via le formulaire de contact sont utilisées uniquement pour répondre aux demandes. Vous disposez d’un droit d’accès, de rectification et de suppression en écrivant au CNEAP.</p>")])
    legal("accessibilite", "Accessibilité", "Notre engagement pour un site utilisable par toutes et tous.", [
      ("Notre engagement", "<p>Le CNEAP s’engage à rendre son site accessible conformément au RGAA. Cette version respecte notamment la navigation au clavier, les contrastes, les textes alternatifs et la réduction des animations pour les personnes qui le demandent.</p>"),
      ("État de conformité", "<p>Audit à réaliser avant la mise en ligne.</p>"),
      ("Nous signaler un problème", "<p>Si vous ne parvenez pas à accéder à un contenu, <a href=\"contact.html\">contactez-nous</a> : nous vous répondrons dans les meilleurs délais.</p>")])
    legal("cookies", "Cookies", "Comment ce site utilise les cookies.", [
      ("Cookies utilisés", "<p>Cette version de travail n’utilise aucun cookie de mesure d’audience ni de publicité. Seuls des cookies strictement nécessaires pourront être déposés.</p>"),
      ("Gérer vos choix", "<p>Trois familles de « graines » : la terre (indispensable), la météo du site (mesure d’audience) et les prairies (contenus externes). Vous pouvez modifier votre choix à tout moment, ici ou via la pastille en bas à gauche de chaque page.</p><p><button class=\"btn btn--blue\" type=\"button\" data-cookie-settings>Gérer mes cookies</button></p>")])

def page_404():
    main = '''<section class="wrap lost">
  <b>404</b>
  <h1 data-split>Cette page s’est égarée</h1>
  <p class="phero__lead">La page que vous cherchez n’existe pas ou a été déplacée.</p>
  <div><a class="btn btn--blue" href="index.html">Retour à l’accueil</a></div>
</section>'''
    write("404.html", shell("404", "Page introuvable — CNEAP", "Page introuvable.", main))

if __name__ == "__main__":
    print("Génération…")
    page_index(); page_metiers()
    for i, f in enumerate(FILIERES): page_filiere(f, i)
    page_etablissements(); page_qui(); page_emploi(); page_certificateur()
    page_actualites()
    for i, a in enumerate(ARTICLES): page_article(a, i)
    page_publications(); page_contact(); page_legal(); page_404()
    print("OK")
