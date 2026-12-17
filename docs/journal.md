# Journal de recherche

Une entrée par étape : ce qu'on a fait, pourquoi, ce qu'on a appris. Sert de base au rapport de НИРС.

## Étape 1 — Mise en place (16 déc. 2026)
- **Fait :** structure du repo, maquette du dashboard (données fictives dans `data/mock/`), gestion de la clé API.
- **Pourquoi la clé est un secret :** une clé API identifie le compte. Publiée sur GitHub, n'importe qui pourrait l'utiliser et épuiser le quota. Elle est donc lue depuis une variable d'environnement (`COMTRADE_API_KEY`), jamais écrite dans le code.
- **Pourquoi GitHub Actions :** la collecte tourne sur un serveur de GitHub, avec la clé stockée dans les secrets du repo. N'importe qui peut relancer exactement la même collecte : c'est la reproductibilité attendue dans un travail de recherche.

## Étape 2 — Premier appel à l'API Comtrade (16 déc. 2026)
- **Question posée :** qu'a importé le Bénin (code M49 204) du monde entier (partenaire 0), par chapitre HS2, pour l'année la plus récente disponible ?
- **Réponse :** 2024, 96 chapitres, 3,71 Md $ d'importations. Premiers postes : céréales (HS 10, 20,5 %), carburants (HS 27, 16,7 %), machines (HS 84, 8,8 %), matériel électrique (HS 85, 5,8 %), pharmacie (HS 30, 4,2 %).
- **Appris :**
  - une requête = un pays déclarant × une année × un sens (M/X) × un partenaire × des produits ;
  - `partnerCode = 0` signifie « le monde entier » ;
  - au niveau HS2, chaque ligne est un total (`isAggregate = True`) et le poids net n'est pas renseigné : on travaillera en valeur (US $) ;
  - plusieurs postes où la Russie est forte (céréales, carburants, fer et acier, engrais) figurent déjà dans le top 10 du Bénin.
- **Fichier :** `data/processed/step02_benin_imports.csv` (collecté par GitHub Actions, workflow « Collect data »).

## Étape 3 — Importations des 54 pays africains (16 déc. 2026)
- **Collecte :** une requête par pays, années 2019–2024, chapitres HS2, partenaire « monde ». 23 968 lignes (`data/processed/step03_imports_direct.csv`).
- **Incident :** une requête a expiré (le serveur de l'ONU n'a pas répondu). Le client réessaie maintenant automatiquement, avec une attente croissante, puis refait un second passage sur les pays en échec.
- **Couverture** (`step03_coverage.csv`, notebook `03_couverture.ipynb`) :
  - 45 pays sur 54 ont déclaré au moins une année ; 9 n'ont rien déclaré : Tchad, Guinée équatoriale, Érythrée, Guinée, Guinée-Bissau, Sierra Leone, Somalie, Soudan du Sud, Soudan ;
  - 2019–2023 est la période la mieux couverte (41 à 43 pays par an) ; 2024 est incomplète (38 pays) ;
  - cas particuliers : Algérie (2024 seulement), Libye (2019 seulement), Djibouti (2021–2023), Ghana (2020 manquant).
- **Décision à prendre :** compléter les pays manquants avec les données miroir (exportations déclarées par leurs partenaires).

## Étape 4 — Données miroir et exportations russes (16 déc. 2026)
- **Collecté (2019–2023)** :
  - importations miroir pour 13 pays aux déclarations manquantes, plus 3 pays de contrôle (Bénin, Kenya, Afrique du Sud) : `step04_mirror_imports.csv` ;
  - Russie → Afrique, déclaré par les importateurs africains (44 pays) : `step04_russia_to_africa.csv` ;
  - Russie → monde, en miroir (66 à 86 pays déclarants selon l'année) : `step04_russia_to_world.csv` ;
  - exportations mondiales par chapitre (dénominateur du RCA) : `step04_world_exports.csv`.
- **Fiabilité du miroir** (`step04b_compare_direct_mirror.py`, notebook `04_miroir_et_russie.ipynb`) :
  - Kenya et Afrique du Sud : écart moyen de 10 % et -2 %, structure corrélée à 0,89 et 0,83 ;
  - Bénin (+45 %), Djibouti (+55 %), Ghana (+24 %) : le miroir est plus élevé, effet probable du **transit** (marchandises réexpédiées vers le Nigeria, le Niger ou l'Éthiopie) ;
  - Libye 2019 : corrélation de 1,00. Les chiffres « directs » sont probablement eux-mêmes une estimation de l'ONU à partir des partenaires (à vérifier).
- **Décision :** données directes en priorité, miroir seulement pour les trous ; clustering sur les **parts** par produit plutôt que sur les montants.
- **Russie → Afrique :** de 9,4 Md $ (2019) à 15,2 Md $ (2023). Carburants (≈ 4,6 Md $/an) et céréales (≈ 3,8 Md $/an) dominent, devant les engrais et l'acier (≈ 0,8 Md $/an chacun). Premier client : l'Égypte (≈ 4,3 Md $/an).
- **Limite :** moins de pays ont déclaré leurs importations depuis la Russie pour 2023 (66 contre 86 en 2021). Le total « Russie → monde » de 2023 est donc sous-estimé.
- **Bug corrigé :** l'API renvoie les années en texte. Les comparer à des nombres échoue en silence, d'où une conversion explicite.

## Étape 5 — Profil économique, Banque mondiale (16 déc. 2026)
- **Indicateurs** (moyenne 2019–2023, API publique sans clé) : PIB par habitant, population, croissance du PIB, importations en % du PIB. Fichiers `step05_wdi.csv` et `step05_wdi_long.csv` ; notebook `05_banque_mondiale.ipynb`.
- **Manquants :** PIB et croissance pour l'Érythrée et le Soudan du Sud ; importations en % du PIB pour le Burundi, l'Érythrée, le Liberia, le Nigeria et le Soudan du Sud. Piste : recalculer ce dernier indicateur avec les importations Comtrade ÷ PIB.
- **Écarts :** PIB par habitant de ≈ 260 $ (Burundi) à ≈ 16 600 $ (Seychelles) ; population de ≈ 0,1 M (Seychelles) à ≈ 219 M (Nigeria). On passera donc au logarithme : sur l'histogramme, la population brute est écrasée par quelques géants, alors qu'en log les pays s'étalent et deviennent comparables.
- **Fin de la collecte :** toutes les données nécessaires à la НИРС sont maintenant dans `data/processed/`.

## Étape 6 — Nettoyage et tableau final (16 déc. 2026)
- **Résultat :** `data/processed/step06_dataset.csv`, 54 pays × 27 colonnes, sans valeur manquante (script `step06_build_dataset.py`, notebook `06_tableau_final.ipynb`).
- **Décisions :**
  1. période 2019–2023, moyenne des années disponibles ;
  2. source directe si le pays a déclaré au moins 3 années sur 5 (43 pays), sinon miroir (11 pays : Algérie, Érythrée, Guinée, Guinée-Bissau, Guinée équatoriale, Libye, Soudan, Sierra Leone, Somalie, Soudan du Sud, Tchad) ;
  3. 96 chapitres HS regroupés en 15 familles (`src/aer/products.py`). Les produits russes clés restent séparés : céréales, carburants, engrais, fer et acier, bois, huiles ;
  4. importations en % du PIB recalculées pour tous les pays de la même façon (biens Comtrade ÷ PIB) ;
  5. PIB par habitant et croissance manquants (Érythrée, Soudan du Sud) remplacés par la médiane des pays frontaliers, et signalés (`gdp_imputed`).
- **Erreur évitée :** un premier essai complétait le PIB avec les pays aux importations les plus semblables, ce qui donnait ≈ 2 100 $/hab. à l'Érythrée, une valeur invraisemblable. La structure des importations ne dit presque rien du niveau de revenu ; les voisins géographiques donnent ≈ 910 $.
- **Contrôles automatiques :** 54 lignes, parts qui totalisent 100 %, aucune valeur manquante, chaque chapitre HS rattaché à une famille. Le dernier contrôle a d'ailleurs détecté une erreur dans la table de correspondance.
- **Points à surveiller pour le clustering :** quelques valeurs extrêmes, dues à des achats rares et coûteux (navires, avions) ou à des flux de diamants et d'or : véhicules et transport aux Seychelles et en Gambie, métaux et minéraux au Botswana, carburants au Cap-Vert, alimentation en Somalie.

## Étape 7 — Exploration (16 déc. 2026)
- **Décision sur HS 71 (pierres et métaux précieux) :** gardé pour l'instant, à la demande de Jean-Jaurès. Un interrupteur (`EXCLUDE_PRECIOUS` dans `src/aer/products.py`) permettra de comparer les groupes avec et sans ce chapitre à l'étape 8. Raison de vérifier : au Botswana, plaque tournante mondiale du tri des diamants bruts, HS 71 représente 28 à 35 % des importations (2019–2022), alors qu'il s'agit surtout de transit.
- **Constats** (notebook `07_exploration.ipynb`) :
  1. les familles ont des amplitudes très différentes (carburants de 1 à 43 %, engrais de 0 à 10 %), d'où la nécessité de standardiser avant le clustering ;
  2. les corrélations entre familles sont modérées (≤ 0,5 en valeur absolue) : chaque famille apporte sa propre information. La pharmacie est moins présente dans les pays riches (-0,49 avec le log du PIB/hab.) ;
  3. la richesse explique mal la part de l'alimentation (corrélation de -0,10) : la structure des importations apporte une information que le PIB seul ne donne pas, ce qui justifie le clustering ;
  4. la Russie est un petit fournisseur de l'Afrique : part de marché médiane de 0,6 %, au-dessus de 5 % seulement au Burkina Faso (≈ 7 %) et au Sénégal (≈ 6 %) ;
  5. valeurs extrêmes (z > 3) : Botswana (métaux), Djibouti (huiles), Malawi (engrais, papier), Seychelles et Gambie (véhicules), Lesotho (textiles), Somalie (alimentation).
- **Fournisseurs de l'Afrique** (ajout, script `step07b_suppliers.py`, 43 pays déclarants, 2019–2023) : Union européenne ≈ 25,5 %, Chine ≈ 17 %, Inde ≈ 6 %, États-Unis ≈ 5,6 %, Afrique du Sud ≈ 4,4 %, Émirats ≈ 3,9 %, Arabie saoudite ≈ 3,2 %, Turquie ≈ 2,6 %, **Russie ≈ 2,1 % (9ᵉ)**. Premier fournisseur : l'UE dans 24 pays, la Chine dans 9, l'Afrique du Sud dans 7 (ses voisins d'Afrique australe) ; des voisins africains dans 3 autres cas (Sénégal → Mali, Cameroun → Centrafrique, Côte d'Ivoire → Liberia).

## Étape 8 — Préparation des variables (17 déc. 2026)
- **Matrice de clustering :** 54 pays × 17 variables (`src/aer/features.py`, script `step08_features.py`, notebook `08_variables.ipynb`) :
  - les 15 parts d'importation (cœur de la НИРС) ;
  - le log du PIB par habitant (richesse) et le log de la population (taille).
- **Écartées :** la croissance du PIB, trop perturbée par le COVID, et les importations en % du PIB, faussées par le transit.
- **Transformations :** standardisation (z-score) de chaque variable, pour que les petites familles comme les engrais comptent autant que les grandes ; plafonnement à ±3 (12 valeurs concernées, dont Djibouti/huiles z = 5,9, Botswana/métaux z = 5,1, Malawi/papier z = 5,1).
- **Deux versions :** avec et sans HS 71 (`step08_features.csv`, `step08_features_noprecious.csv`).
- **ACP (diagnostic) :** 2 axes résument 37 % de l'information, il en faut 8 pour 80 %. L'information est répartie entre de nombreuses variables, ce qui justifie le clustering plutôt qu'une lecture graphique. L'axe 1 oppose l'alimentation et les véhicules aux intrants industriels (chimie, plastiques) ; l'axe 2 oppose les pays plus riches importateurs de machines aux importateurs de céréales, huiles et acier.
- **Effet de HS 71 :** sans ce chapitre, les pays qui bougent le plus sont le Botswana (diamants), puis l'Ouganda et le Rwanda (probablement de l'or en transit). L'effet n'est donc pas limité à un seul pays.

## Étape 9 — Clustering (17 déc. 2026)
- **Biais du miroir découvert et corrigé.** Une première solution (sur les 54 pays) isolait un groupe « peu de carburants, beaucoup de textiles » qui contenait 8 des 11 pays en données miroir. La comparaison direct/miroir sur 5 pays de contrôle (Bénin, Djibouti, Ghana, Kenya, Afrique du Sud) a montré que le miroir **sous-estime les carburants** (coefficient médian de correction : 1,92) et les engrais (1,87), et **surestime les textiles** (0,28) et les « autres produits » (0,61). Explications probables : pétrole vendu via des négociants de pays tiers, destination finale non déclarée ; transit et commerce informel pour les biens de consommation.
  - Correction (étape 6) : parts miroir × coefficient médian par famille, puis renormalisation (`step06_mirror_calibration.csv`). La Libye est exclue des contrôles : ses chiffres « directs » sont identiques au miroir (coefficients ≈ 1,00), ce sont des estimations de l'ONU.
  - Standardisation (étape 8) calculée sur les seuls pays aux données directes.
  - Clustering sur les **43 pays aux données directes** ; les 11 pays miroir sont ensuite **rattachés** au centre le plus proche, avec une marge de certitude (rattachement incertain si la marge est < 0,25 : Algérie, Érythrée, Libye).
- **Choix de k** (`step09_k_selection.csv`, notebook `09_clustering.ipynb`) : **k = 3**. k = 2 est le plus stable (0,77) mais trop grossier (28 pays dans un groupe) ; k = 3 est le meilleur compromis : stabilité 0,54, accord k-means/Ward 0,80, accord sans HS 71 0,88, plus petit groupe de 11 pays. À partir de k = 4, la stabilité baisse et apparaissent des groupes de 1 à 4 pays formés autour de valeurs extrêmes (achats de navires ou d'avions).
- **Méthode :** k-means avec 1 000 départs aléatoires (toujours la même solution, inertie 460,04, donc reproductible).
- **Robustesse de la solution finale :** accord avec Ward 0,92 ; accord sans HS 71 **1,00**, ce qui clôt la question HS 71 : on le garde.
- **Limite à écrire :** silhouettes faibles (≈ 0,12). Les pays forment un continuum ; les groupes sont des profils types, pas des blocs séparés.
- **Les 3 groupes** (noms provisoires, interprétation à l'étape 10) :
  1. 17 pays, plus riches ou plus intégrés (Afrique australe, Maghreb, pétroliers d'Afrique centrale) : machines et produits manufacturés au-dessus de la moyenne ; carburants, engrais et acier en dessous ;
  2. 24 pays, grands pays en développement et plus peuplés : engrais, acier, plastiques, chimie, pharmacie ;
  3. 13 pays, petits pays côtiers et insulaires : alimentation, céréales, carburants, véhicules ; peu de machines et de chimie.

## Étape 9 bis — Méthode CLR adoptée (17 déc. 2026)
- **Pourquoi :** les 15 parts d'importation totalisent 100 %. Ce sont des données compositionnelles, pour lesquelles la littérature (Aitchison ; Godichon-Baggioni et al., cf. `docs/references.md`) recommande la transformation CLR (log-ratio centré) avant un k-means.
- **Variables :** CLR des 15 parts + log PIB/hab. et log population standardisés (`src/aer/features.py`). L'ancienne méthode (z-scores) est conservée pour comparaison (`step08_features_zscore.csv`).
- **Choix de k avec la CLR** (`step09_k_selection.csv`) : silhouette, Calinski-Harabasz et stabilité sont maximales pour k = 2 (0,24 ; 13,5 ; 0,90), mais ce découpage oppose surtout grandes et petites économies. **k = 3 est retenu** : c'est le plus grand k qui reste stable (0,78, contre 0,54 pour k = 4) et celui où k-means et Ward s'accordent le mieux (0,84).
- **Comparaison des méthodes (k = 3) :** silhouette 0,19 avec la CLR contre 0,12 avec les z-scores ; stabilité 0,78 contre 0,54. Accord entre les deux solutions : 0,62. Sans HS 71 : accord de 1,00.
- **Groupes finaux** (profils = « × fois la part typique », `step09_profiles.csv`) :
  1. **30 pays**, grands pays en développement (Afrique de l'Ouest, de l'Est, Sahel) : engrais ×2,1, céréales, huiles et pharmacie ×1,1 ; revenus plus bas, populations plus grandes ;
  2. **17 pays**, revenu intermédiaire (Afrique australe, Maghreb, Égypte, pétroliers) : autres produits manufacturés ×1,5, textiles ×1,3, machines ×1,2 ; engrais et huiles ×0,6 ;
  3. **7 pays**, petits États insulaires et ports (Cap-Vert, Comores, Djibouti, Sao Tomé, Seychelles + Guinée équatoriale et Somalie rattachées) : alimentation ×2,4, huiles ×2,1, véhicules ×1,7 ; engrais ×0,1.
- **Changements par rapport aux z-scores :** le Niger (auparavant à la frontière, silhouette -0,04) et l'Afrique de l'Ouest côtière (Bénin, Mauritanie, Gambie, Liberia) rejoignent le groupe 1 ; les îles forment leur propre groupe ; l'Égypte rejoint le groupe 2.
- **Rattachements incertains** (marge < 0,25) : Tchad, Guinée-Bissau, Somalie, Soudan du Sud.

## Étape 10 — Interprétation des groupes (17 déc. 2026)
- **Noms** (`src/aer/groups.py`), en français, russe et anglais :
  1. Marchés agricoles en développement — Развивающиеся аграрные рынки — Developing agrarian markets ;
  2. Économies diversifiées à revenu intermédiaire — Диверсифицированные экономики со средним уровнем дохода — Diversified middle-income economies ;
  3. Petits États insulaires et portuaires — Малые островные и портовые государства — Small island and port states.
- **Chiffres clés** (`step10_groups.csv`, notebook `10_interpretation.ipynb`) :
  - G1 : 30 pays, ≈ 830 M d'habitants, 195 Md $ d'importations/an, PIB/hab. médian ≈ 910 $. Premier fournisseur : la Chine (18 %). Russie : 1,6 % de part de marché, 10ᵉ fournisseur ;
  - G2 : 17 pays, ≈ 560 M d'habitants, 417 Md $/an, PIB/hab. médian ≈ 3 700 $. Premier fournisseur : l'UE (30 %). Russie : 2,1 %, 9ᵉ fournisseur, dont 46 % des ventes vers la seule Égypte ;
  - G3 : 7 pays, ≈ 22 M d'habitants, 15 Md $/an. Premiers fournisseurs : l'UE (30 %) et les Émirats (13 %). Russie : 0,1 %, quasi absente.
- **Décalage clé pour l'étape 11 :** le G1 importe deux fois plus d'engrais que la moyenne, mais la Russie ne lui en vend que ≈ 0,4 Md $/an.
- **Membres limites** (`step10_borderline.csv`) : Angola, Nigeria, Congo (pétroliers), Égypte (grand pays agricole à revenu intermédiaire), Centrafrique (aide internationale), Lesotho (union douanière avec l'Afrique du Sud), Côte d'Ivoire ; rattachements miroir incertains : Tchad, Guinée-Bissau, Somalie, Soudan du Sud.
- **Texte russe** prêt pour le rapport : notebook 10, section 6.
