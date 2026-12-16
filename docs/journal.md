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
