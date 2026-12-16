# Journal de recherche

Une entrée par étape : ce qu'on a fait, pourquoi, ce qu'on a appris. Sert de base au rapport de НИРС.

## Étape 1 — Mise en place (16 déc. 2026)
- **Fait :** structure du repo, maquette du dashboard (données fictives dans `data/mock/`), gestion de la clé API.
- **Pourquoi la clé est un secret :** une clé API identifie le compte. Publiée sur GitHub, n'importe qui pourrait l'utiliser et épuiser le quota. Elle est donc lue depuis une variable d'environnement (`COMTRADE_API_KEY`), jamais écrite dans le code.
- **Pourquoi GitHub Actions :** la collecte tourne sur un serveur de GitHub, avec la clé stockée dans les secrets du repo. N'importe qui peut relancer exactement la même collecte : c'est la reproductibilité attendue dans un travail de recherche.
