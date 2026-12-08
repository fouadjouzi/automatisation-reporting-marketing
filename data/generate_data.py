# Génère un jeu de données marketing 100 % fictif.
#
# Le format reprend les exports mensuels Meta Ads / Google Ads que je récupérais
# dans des Google Sheets via Zapier. Aucune donnée client réelle ici.
#
#   python data/generate_data.py
#   -> data/raw/clients.csv, data/raw/ads_monthly.csv

from pathlib import Path

import numpy as np
import pandas as pd

rng = np.random.default_rng(7)  # graine fixe : mêmes chiffres à chaque exécution
OUT = Path(__file__).parent / "raw"

# id, nom, secteur, objectif, panier moyen en DA (0 = génération de contacts)
CLIENTS = [
    ("C01", "Client 1", "Restauration", "ventes", 2_800),
    ("C02", "Client 2", "Santé", "contacts", 0),
    ("C03", "Client 3", "Prêt-à-porter en ligne", "ventes", 6_500),
    ("C04", "Client 4", "Formation", "contacts", 0),
    ("C05", "Client 5", "Immobilier", "contacts", 0),
    ("C06", "Client 6", "High-tech en ligne", "ventes", 18_000),
]

# plateforme : (CTR moyen, coût par clic moyen en DA)
PLATEFORMES = {"Meta Ads": (0.012, 18.0), "Google Ads": (0.035, 32.0)}
CAMPAGNES = ["Notoriété", "Promotion"]
AGES = {"18-24": 0.85, "25-34": 1.25, "35-44": 1.05, "45+": 0.70}
VILLES = {"Alger": 1.15, "Oran": 1.0, "Constantine": 0.9}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    mois = pd.date_range("2024-01-01", "2024-12-01", freq="MS")
    lignes = []

    for cid, nom, secteur, objectif, panier in CLIENTS:
        taille = rng.uniform(0.6, 1.6)
        # le visuel B est vraiment meilleur chez certains clients, pas chez d'autres
        bonus_b = rng.choice([1.0, 1.0, 1.12, 1.25])

        for periode in mois:
            m = periode.month
            saison = 1 + 0.25 * np.sin((m - 3) / 12 * 2 * np.pi)
            if m in (11, 12):  # pic de fin d'année
                saison *= 1.2

            for plateforme, (ctr0, cpc0) in PLATEFORMES.items():
                for campagne in CAMPAGNES:
                    effet_campagne = 1.4 if campagne == "Promotion" else 0.8
                    for visuel in ("A", "B"):
                        for age, f_age in AGES.items():
                            for ville, f_ville in VILLES.items():
                                impressions = int(rng.poisson(11_000 * taille * saison * f_ville))
                                ctr = ctr0 * (bonus_b if visuel == "B" else 1) * rng.normal(1, 0.08)
                                clics = int(rng.binomial(impressions, max(ctr, 0.001)))
                                depense = round(clics * max(cpc0 * rng.normal(1, 0.1), 5), 2)

                                taux = 0.045 * effet_campagne * f_age * rng.normal(1, 0.15)
                                taux = min(max(taux, 0.002), 0.5)

                                if objectif == "contacts":
                                    contacts, ventes, ca = int(rng.binomial(clics, taux)), 0, 0.0
                                else:
                                    contacts = int(rng.binomial(clics, taux * 1.3))
                                    ventes = int(rng.binomial(clics, taux * 0.3))
                                    ca = max(round(ventes * panier * rng.normal(1, 0.12), 2), 0.0)

                                lignes.append({
                                    "mois": periode.strftime("%Y-%m"),
                                    "client_id": cid,
                                    "plateforme": plateforme,
                                    "campagne": campagne,
                                    "visuel": visuel,
                                    "age": age,
                                    "ville": ville,
                                    "impressions": impressions,
                                    "clics": clics,
                                    "depense_da": depense,
                                    "contacts": contacts,
                                    "ventes": ventes,
                                    "ca_da": ca,
                                })

    clients = pd.DataFrame(CLIENTS, columns=["client_id", "nom", "secteur", "objectif", "panier_moyen_da"])
    ads = pd.DataFrame(lignes)
    clients.to_csv(OUT / "clients.csv", index=False)
    ads.to_csv(OUT / "ads_monthly.csv", index=False)
    print(f"{len(clients)} clients, {len(ads):,} lignes -> {OUT}".replace(",", " "))


if __name__ == "__main__":
    main()
