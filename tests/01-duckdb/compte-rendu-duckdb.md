# Test 01 — DuckDB · semaine du 23 décembre 2026

## Objectif
Tester DuckDB, base analytique embarquée, sur un cas proche du profil d'Obed : analyser des conversions multi-devises en SQL, sans serveur.

## Choix justifié
DuckDB complète SQL et PostgreSQL déjà pratiqués, s'installe en une commande Python, lit CSV et Parquet directement, et sert de socle au futur test dbt. C'est une cible Data Engineering crédible en alternance, sans revendiquer une compétence non prouvée : ce test est la preuve d'apprentissage.

## Installation
Environnement isolé, `pip install duckdb pandas matplotlib`, version installée et vérifiée : DuckDB 2.0.1, Python 3.12.

## Prototype
200 000 conversions de démonstration synthétiques étiquetées démo, aucun taux réel : agrégation SQL par devise cible et canal directement sur le CSV, fenêtre analytique meilleur jour par devise, export Parquet. Code : prototype_duckdb.py, sortie : sortie-prototype.txt.

## Résultats mesurés le 23/12/2026
- Agrégation DuckDB SQL direct sur CSV : 131,9 ms.
- Agrégation pandas équivalente, données déjà en mémoire : 47,8 ms.
- Export Parquet : CSV 10,5 Mo réduit à 3,89 Mo.
- Top devise/canal démo : GBP mobile, 9 635 conversions.
Lecture honnête : sur ce petit jeu déjà chargé, pandas est plus rapide ; l'intérêt de DuckDB n'est pas ce micro-benchmark, c'est le SQL direct sur fichiers sans chargement préalable, les fenêtres analytiques et Parquet, qui comptent quand les fichiers grossissent.

## Limites honnêtes
Données synthétiques, un seul poste, une seule taille de jeu, pas de concurrence multi-utilisateur, pas de comparaison PostgreSQL serveur. DuckDB ne remplace ni PostgreSQL transactionnel ni un entrepôt cloud.

## Grille notée sur 5
Installation 5 · Documentation 4 · Performance 4 · Communauté 4 · Cas d'usage profil 5.

## Verdict
Adopter pour l'analyse locale et les prototypes Data ; enchaîner avec Polars semaine 2 et dbt sur DuckDB semaine 5.
