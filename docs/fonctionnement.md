# Comment ça marche, étape par étape

```
generate_data.py  ──►  data/raw/*.csv  ──►  generer_rapports.py  ──►  rapports/2024-12/*.html
                                                   │
                         kpis.py → ab_test.py → insights.py → report.py
```

## 1. `data/generate_data.py` : fabriquer les données
- Crée 6 clients (Client 1 à 6), chacun avec un secteur et un objectif : **contacts** ou **ventes**.
- Crée 12 mois de résultats publicitaires : une ligne = un client × un mois × une plateforme × une campagne × un visuel (A ou B) × une tranche d'âge × une ville.
- Sortie : `data/raw/clients.csv` et `data/raw/ads_monthly.csv` (6 912 lignes).

## 2. `generer_rapports.py` : le chef d'orchestre
Pour le mois demandé (décembre 2024 par défaut), il fait les étapes 3 à 6 pour chaque client, puis crée la page récapitulative.

## 3. `src/kpis.py` : charger et calculer
- `charger()` lit les deux CSV.
- `resumer(ads, par)` additionne les lignes par client, campagne, âge… puis calcule CTR, CPC, coût par contact, coût par vente, taux de conversion et ROAS.

## 4. `src/ab_test.py` : le test A/B
- Compare le taux de clic du visuel A et du visuel B (test du khi-deux).
- Conclut : « B fait clairement mieux », « écart réel mais trop faible » ou « pas de différence nette ».

## 5. `src/insights.py` : les commentaires
Rédige les phrases du rapport : évolution sur le mois, meilleure campagne, meilleure audience, verdict du test A/B.

## 6. `src/report.py` + `src/gabarit_rapport.html` : la mise en page
- Dessine 3 graphiques (année, campagnes, audience).
- Remplit le modèle HTML avec les chiffres, les commentaires et les graphiques.
- Écrit `rapports/2024-12/C01.html` … `C06.html`, puis `index.html` (`src/gabarit_index.html`).

## 7. `notebooks/01_analyse_campagnes.ipynb` : l'analyse
À part de l'automatisation : contrôle des données, comparaison des clients, audiences, campagnes, tests A/B, recommandations.
