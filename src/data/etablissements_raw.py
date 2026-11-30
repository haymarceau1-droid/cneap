"""Établissements du réseau CNEAP — relevé de https://cneap.fr/nos-etablissements/ (novembre 2026).

Format : (région, nom tel qu'affiché, commune). commune = None si la page ne la précise pas.
Les coordonnées sont calculées par scripts/build_map_data.py (centre de la commune).
"""
R = {
 "aura": "Auvergne-Rhône-Alpes", "bfc": "Bourgogne-Franche-Comté", "bretagne": "Bretagne", "cvl": "Centre-Val de Loire",
 "ge": "Grand Est", "hdf": "Hauts-de-France", "idf": "Île-de-France", "normandie": "Normandie", "na": "Nouvelle-Aquitaine",
 "occitanie": "Occitanie", "pdl": "Pays de la Loire", "paca": "Provence-Alpes-Côte d’Azur", "om": "Outre-mer",
}
# slug utilisé dans les URL du site (?region=…)
SLUG = {"aura": "auvergne-rhone-alpes", "bfc": "bourgogne-franche-comte", "bretagne": "bretagne", "cvl": "centre-val-de-loire",
        "ge": "grand-est", "hdf": "hauts-de-france", "idf": "ile-de-france", "normandie": "normandie", "na": "nouvelle-aquitaine",
        "occitanie": "occitanie", "pdl": "pays-de-la-loire", "paca": "paca", "om": "outre-mer"}

DATA = [
 # Auvergne-Rhône-Alpes
 ("aura","Eugénie Joubert","Yssingeaux"),("aura","Massabielle","Le Vernet-Chaméane"),("aura","Les 3 Vallées","Thonon-les-Bains"),
 ("aura","Saint Exupéry","Saint-Siméon-de-Bressieux"),("aura","Drôme Provençale","Saint-Paul-Trois-Châteaux"),("aura","Étienne Gautier – Ressins","Nandax"),
 ("aura","Vallon Bonnevaux","Saint-Jean-de-Bournay"),("aura","Claude Mercier","Le Mayet-de-Montagne"),("aura","Institut Sandar","Limonest"),
 ("aura","Pressin Don Bosco","Saint-Genis-Laval"),("aura","LETP Bellevue","Saint-Marcellin"),("aura","Costa de Beauregard","Chambéry"),
 ("aura","Vivarais Formation","Tournon-sur-Rhône"),("aura","LYPPRA","La Mure"),("aura","Horace Bénédicte de Saussure","Combloux"),
 ("aura","ISETA-ECA","Annecy"),("aura","ISVT","Vals-près-le-Puy"),("aura","Le Puits de l’Aune","Feurs"),("aura","La Pélissière","Tournon-sur-Rhône"),
 ("aura","LAP d’Annonay","Annonay"),("aura","Les Mandailles","Châteauneuf-de-Galaure"),("aura","Val de Drôme","Montéléger"),
 ("aura","Jean Monnet","Saint-Symphorien-sur-Coise"),("aura","Paul Claudel","Villemoirieu"),("aura","LEAP d’Ennezat","Ennezat"),
 ("aura","Saint Sorlin","Saint-Sorlin-en-Bugey"),("aura","Saint Vincent La Présentation","Saint-Flour"),("aura","Saint André","Sury-le-Comtal"),("aura","Jeanne Antide","Reignier"),
 # Bretagne
 ("bretagne","Kerustum","Quimper"),("bretagne","Sainte Marie","Plouigneau"),("bretagne","Kerbernez","Plomelin"),("bretagne","Le Nivot","Lopérec"),
 ("bretagne","Le Cleusmeur","Lesneven"),("bretagne","La Ville Davy","Quessoy"),("bretagne","Le Restmeur","Pabu"),("bretagne","Xavier Grall","Loudéac"),
 ("bretagne","Saint Ilan","Langueux"),("bretagne","Pommerit","La Roche-Jaudy"),("bretagne","Dominique Savio","Dinan"),
 ("bretagne","Saint-Nicolas La Providence","Montauban-de-Bretagne"),("bretagne","Saint Yves","Bain-de-Bretagne"),("bretagne","Jeanne Jugan","Tinténiac"),
 ("bretagne","Groupe A. de St Exupéry – Jeanne Jugan","Vitré"),("bretagne","JB Le Taillandier","Saint-Aubin-du-Cormier"),("bretagne","ISSAT","Redon"),
 ("bretagne","Groupe A. de St Exupéry – Rose de Lima","La Guerche-de-Bretagne"),("bretagne","JB Le Taillandier","Fougères"),("bretagne","Les Vergers","Dol-de-Bretagne"),
 ("bretagne","Groupe A. de St Exupéry – Pier Giorgio Frassati","Rennes"),("bretagne","Kerlebost","Pontivy"),("bretagne","Groupe La Touche","Ploërmel"),
 ("bretagne","Groupe La Touche","Malestroit"),("bretagne","Anne de Bretagne","Locminé"),("bretagne","Ker Anna","Kervignac"),("bretagne","Saint-Yves","Gourin"),
 ("bretagne","Kerplouz-LaSalle","Auray"),
 # Bourgogne-Franche-Comté
 ("bfc","Jeanne d’Arc","Pontarlier"),("bfc","LaSalle","Levier"),("bfc","François-Xavier","Besançon"),("bfc","Notre-Dame","Louhans"),
 ("bfc","Saint Joseph","Les Fontenelles"),("bfc","Reine Antier","Saint-Martin-en-Bresse"),("bfc","Saint Dominique","Saulieu"),("bfc","Sainte Marie","Gray"),("bfc","Haut Nivernais","Varzy"),
 # Centre-Val de Loire
 ("cvl","Nermont","Châteaudun"),("cvl","Sainte Cécile","Montoire-sur-le-Loir"),("cvl","Boissay","Fougères-sur-Bièvre"),("cvl","Saint-Cyran","Saint-Cyran-du-Jambot"),
 ("cvl","Bengy-sur-Craon","Bengy-sur-Craon"),("cvl","Gabriel Bridet","Anet"),("cvl","Franz Stock","Mignières"),
 # Grand Est
 ("ge","La Providence","Harol"),("ge","Les Cordeliers","Arcis-sur-Aube"),("ge","Sainte Maure","Sainte-Maure"),("ge","LaSalle Reims-Thillois","Reims"),("ge","Notre Dame","Maubert-Fontaine"),
 # Hauts-de-France
 ("hdf","Saint Roch","Estaires"),("hdf","Coulogne","Coulogne"),("hdf","Saint Joseph de Cluny","Estrées-Saint-Denis"),("hdf","Sainte Colette","Corbie"),
 ("hdf","Robert Schuman","Chauny"),("hdf","Institut d’Hazebrouck","Hazebrouck"),("hdf","Charles Quentin","Pierrefonds"),("hdf","Genech","Genech"),
 ("hdf","Charles Brasseur","Bourbourg"),("hdf","Sainte Marie","Aire-sur-la-Lys"),("hdf","Saint Joseph","Bucquoy"),("hdf","Sainte Croix","Cambrai"),
 ("hdf","Bavay","Bavay"),("hdf","IETP","Hoymille"),("hdf","Savy Berlette","Savy-Berlette"),("hdf","Anchin","Pecquencourt"),("hdf","Saint Éloi","Bapaume"),
 # Normandie
 ("normandie","Yves Vérel","Nonant-le-Pin"),("normandie","Giel Don Bosco","Giel-Courteilles"),("normandie","Institut Lemonnier","Caen"),
 ("normandie","LaSalle","Montebourg"),("normandie","Saint Joseph","Mesnières-en-Bray"),("normandie","Tourville","Pont-Audemer"),
 # Nouvelle-Aquitaine
 ("na","L’Ermitage","Agen"),("na","L’Oustal","Villeneuve-sur-Lot"),("na","La Perrière","La Roche-Rigault"),("na","Nay Baudreix","Nay"),
 ("na","Notre Dame","Sauveterre-de-Béarn"),("na","Le Cluzeau","Sigoulès"),("na","Frantses Enia","Saint-Jean-Pied-de-Port"),("na","LARPS de Soule","Mauléon-Licharre"),
 ("na","ISNAB","Villenave-d’Ornon"),("na","FARE 16","Ruffec"),("na","Roc Fleuri","Ruffec"),("na","Armand David","Hasparren"),("na","Claire Champagne","Segonzac"),
 ("na","Sainte Élisabeth","Saint-Pandelon"),("na","Le Val de l’Ouin","Mauléon"),("na","LaSalle Saint Antoine","Bois"),("na","Saubrigues","Saubrigues"),
 ("na","Saint Christophe","Saint-Pée-sur-Nivelle"),("na","Jean Errecart","Saint-Palais"),("na","Saint-Clément de Cudos","Cudos"),
 # Occitanie
 ("occitanie","André Alquier","Saint-Amans-Soult"),("occitanie","Vaxergues","Saint-Affrique"),("occitanie","Sainte Françoise la Cadène","Labège"),
 ("occitanie","François Marty","Monteils"),("occitanie","Clair Foyer","Caussade"),("occitanie","Rignac","Rignac"),("occitanie","Terre Nouvelle","Marvejols"),
 ("occitanie","Bonne Terre","Pézenas"),("occitanie","Le Roc Blanc","Ganges"),("occitanie","Le Savès","Rieumes"),("occitanie","L’Oustal","Montastruc-la-Conseillère"),
 ("occitanie","Louis Édouard Cestac","Gigean"),("occitanie","Les Buissonnets","Capestang"),("occitanie","Le Mas Blanc","Bourg-Madame"),
 ("occitanie","Marie Sagnier","Clermont-l’Hérault"),("occitanie","Jeanne de Lestonnac","Beaumont-de-Lomagne"),("occitanie","BeauSoleil","Céret"),
 ("occitanie","Touscayrats","Verdalle"),("occitanie","Saint-Joseph","Limoux"),("occitanie","L’Amandier","Lézignan-Corbières"),("occitanie","Emmanuel d’Alzon","Vestric-et-Candiac"),
 ("occitanie","La Raque","Lasbordes"),("occitanie","La Rouatière","Souilhanels"),("occitanie","Émile de Rodat","Pézens"),("occitanie","La Salle Saint Christophe","Masseube"),
 # Pays de la Loire
 ("pdl","Établières","La Roche-sur-Yon"),("pdl","Val de Sarthe","Sablé-sur-Sarthe"),("pdl","Nazareth","Ruillé-sur-Loir"),("pdl","Le Tertre","La Ferté-Bernard"),
 ("pdl","Rochefeuille","Mayenne"),("pdl","Orion","Évron"),("pdl","Robert Schuman","Château-Gontier"),("pdl","Pouillé","Les Ponts-de-Cé"),
 ("pdl","Jeanne-Delanoue","Cholet"),("pdl","Robert d’Arbrissel","Chemillé"),("pdl","ESA","Angers"),("pdl","Les Buissonnets","Angers"),
 ("pdl","Kerguenec","Saint-Molf"),("pdl","Gabriel Deshayes","Saint-Gildas-des-Bois"),("pdl","L’Erdre","Nort-sur-Erdre"),("pdl","Saint Martin","Machecoul"),
 ("pdl","Saint Gabriel Nantes Océan","Le Pellerin"),("pdl","Charles Péguy","Gorges"),("pdl","Saint Clair","Derval"),("pdl","Saint Joseph","Châteaubriant"),
 ("pdl","Briacé","Le Landreau"),("pdl","Jean-Baptiste Eriau","Ancenis"),
 # Provence-Alpes-Côte d'Azur
 ("paca","Provence Verte","Saint-Maximin-la-Sainte-Baume"),("paca","Les Chênes","Carpentras"),("paca","Saint Jean le Baptiste","Valréas"),("paca","Fontlongue","Miramas"),
 # Île-de-France
 ("idf","Fénelon","Vaujours"),("idf","ETSA","Magnanville"),("idf","Le Buat","Maule"),("idf","LaSalle","Igny"),
 # Outre-mer (coordonnées saisies à la main dans scripts/build_map_data.py)
 ("om","Do Neva","Houaïlou"),("om","Cluny","Sainte-Suzanne"),("om","Cécile Cheviet","Saint-Laurent-du-Maroni"),("om","John Doom","Taravao"),("om","Saint Athanase","Taiohae"),
]
