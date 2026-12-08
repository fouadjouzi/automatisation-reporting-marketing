# Rapports marketing automatisés : une commande, tous les clients

Reconstruction d'un workflow que j'ai mis en place quand j'étais social media manager (orientation data) dans une agence marketing à Alger. Je gérais le reporting mensuel d'un portefeuille de plus de 20 clients.

> ⚠️ **Toutes les données de ce dépôt sont fictives.** Elles sont générées par un script qui imite les exports Meta Ads et Google Ads. Aucune donnée, aucun code et aucun compte de mon ancien employeur ne sont utilisés. Les clients sont anonymisés (Client 1 à Client 6).

![Aperçu d'un rapport client](docs/apercu_rapport.png)

## Le problème

Chaque mois, chaque client attendait un bilan détaillé de ses campagnes Meta et Google. À la main (récupérer les chiffres, faire les graphiques, rédiger les commentaires), ça prenait **3 à 4 jours** pour tout le portefeuille.

## Ce que j'avais mis en place à l'agence

- Les données Meta et Google remontaient automatiquement via **Zapier**.
- Les indicateurs, les graphiques et les commentaires étaient générés automatiquement, les commentaires étant rédigés avec l'aide de l'IA puis relus.
- Résultat : tous les rapports prêts **en un clic**, soit 3 à 4 jours gagnés chaque mois. Je présentais et défendais ces bilans en réunion, et **plus de 85 % de ces clients ont renouvelé leur contrat**.

## Ce que montre ce dépôt

| Étape | Fichier | Rôle |
|---|---|---|
| Données | `data/generate_data.py` | 6 clients fictifs (Client 1 à 6), 12 mois, Meta et Google, 2 campagnes, visuels A/B, 4 tranches d'âge, 3 villes |
| Indicateurs | `src/kpis.py` | CTR, CPC, coût par contact, coût par vente, taux de conversion, ROAS |
| Test A/B | `src/ab_test.py` | Khi-deux sur les visuels A et B, avec un seuil de gain minimum |
| Commentaires | `src/insights.py` | Phrases lisibles pour chaque client (règles ici ; un LLM peut se brancher dans `passe_ia`) |
| Rapports | `src/report.py`, `generer_rapports.py` | Un rapport HTML autonome par client + une page récapitulative, en une commande |
| Analyse | `notebooks/01_analyse_campagnes.ipynb` | Contrôles, audiences, campagnes, tests A/B, recommandations |

Le schéma du workflow d'origine et de cette reconstruction est dans `docs/workflow.md`.

## Lancer le projet

```bash
pip install -r requirements.txt
python data/generate_data.py               # crée data/raw/*.csv
python generer_rapports.py --mois 2024-12  # crée rapports/2024-12/*.html
```

Ouvrir ensuite `rapports/2024-12/index.html`.

## Ce que j'en retiens

<!-- À écrire avec tes mots. Pistes : -->
<!-- - un test A/B "significatif" n'est pas toujours utile -->
<!-- - la confiance d'un client tient autant à l'explication des chiffres qu'aux chiffres -->
<!-- - ce que j'automatiserais ensuite -->

## Outils

Python (pandas, SciPy, Matplotlib, Jinja2) · Zapier et IA dans le workflow d'origine
