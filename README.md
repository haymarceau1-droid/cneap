# cneap

Landing page de la refonte de [cneap.fr](https://cneap.fr), d'après la maquette Figma « CNEAP » (V3 éditoriale), par Oswald Solutions.

Site statique en HTML / CSS / JS natif, sans dépendance ni étape de build.

## Lancer en local

```bash
python3 -m http.server 8000
# puis http://localhost:8000
```

Le site peut aussi être publié tel quel sur GitHub Pages, Netlify ou Vercel.

## Contenu

- `index.html` : la page (en-tête, slider, le réseau, parcours, zooms filières, étapes, actualités, FAQ, CTA, footer)
- `assets/css/style.css` : styles (bleu `#004690`, typographies Plus Jakarta Sans et DM Sans via Google Fonts)
- `assets/js/main.js` : menu burger plein écran avec sous-menus illustrés, slider, filtres d'actualités, animations au scroll
- `assets/img/` : logo vectorisé (couleur et blanc) et photos en WebP

## À savoir

- Animations : titres qui apparaissent mot à mot, révélation des images en rideau, boutons à remplissage et texte qui roule, curseur « Voir » sur les photos. Toutes désactivées si le visiteur a demandé à réduire les animations.
- Les photos sont des visuels générés par IA pour la maquette : à remplacer par de vraies photos des établissements avant la mise en ligne.
- Les liens internes pointent vers `#` en attendant l'arborescence définitive.
- Les textes des zooms filières, des rubriques du menu et de la FAQ sont à valider par le CNEAP.

## Désindexation (version de travail)

Le site est volontairement bloqué pour les moteurs de recherche, afin de ne pas concurrencer cneap.fr :

- balise `<meta name="robots" content="noindex, nofollow…">` dans `index.html` ;
- `robots.txt` qui interdit tout le site ;
- en-tête `X-Robots-Tag: noindex` via `vercel.json` (Vercel) et `_headers` (Netlify).

**À la mise en ligne définitive**, retirer ces trois éléments.

## Pages et génération

Le site compte 31 pages statiques (accueil, métiers + 12 filières, établissements, qui sommes-nous, emploi,
certificateur, actualités + 6 articles, publications, contact, mentions légales, accessibilité, cookies, 404).

Les fichiers `*.html` sont **générés** par `python3 build.py` à partir de :
- `build.py` : contenus (filières, articles, offres, publications…) et gabarits de pages ;
- `src/partials/` : en-tête, menu plein écran, pied de page communs ;
- `src/pages/index.html` : contenu de l'accueil.

Pour modifier le menu ou le footer, éditer `src/partials/` puis relancer `python3 build.py`.
Styles des pages intérieures : `assets/css/pages.css`.

Données de démonstration à remplacer : établissements (liste fictive), offres d'emploi, publications (pas de PDF),
textes des filières/articles/repères, textes légaux, formulaire de contact (aucun envoi).

## Carte et liste des établissements

`etablissements.html` affiche les 181 établissements du réseau (relevé de https://cneap.fr/nos-etablissements/, novembre 2026)
sur une carte de France SVG interactive (zoom par région, survol, recherche, outre-mer en encart), sans service de cartes externe.

- Données : `src/data/etablissements_raw.py` (région, nom, commune) → `python3 scripts/build_map_data.py <chemin>/france-geojson`
  produit `src/data/etablissements.json` et `assets/js/etablissements-data.js` (contours + points).
  Contours : https://github.com/gregoiredavid/france-geojson. Les points sont placés au centre de la commune (pas à l'adresse exacte) ;
  quelques communes absentes du fond de carte ont des coordonnées saisies à la main (voir le script).
- Pour ajouter ou corriger un établissement : modifier `etablissements_raw.py`, relancer le script puis `python3 build.py`.
- À compléter plus tard : adresse, téléphone, formations, dates de portes ouvertes et lien de fiche pour chaque établissement.
