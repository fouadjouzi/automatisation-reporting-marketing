# Une commande = les rapports de tous les clients pour un mois.
#
#   python generer_rapports.py --mois 2024-12
#
# Sortie : rapports/<mois>/<client>.html + rapports/<mois>/index.html

import argparse
import time
from pathlib import Path

import pandas as pd

from src.ab_test import test_visuels
from src.insights import commentaires, passe_ia
from src.kpis import charger, resumer
from src.report import (chiffres_cles, ecrire_index, ecrire_rapport, graphe_audience,
                        graphe_campagnes, graphe_tendance, mois_lisible, nb, _delta)

ICI = Path(__file__).parent


def main(mois):
    t0 = time.perf_counter()
    ads, clients = charger()
    if mois not in set(ads["mois"]):
        raise SystemExit(f"Pas de données pour {mois}. Mois disponibles : {sorted(ads['mois'].unique())}")

    dossier = ICI / "rapports" / mois
    mensuel = resumer(ads, ["client_id", "mois"])
    ads_mois = ads[ads["mois"] == mois]
    ab = test_visuels(ads_mois).set_index("client_id")
    mois_prec = (pd.Period(mois, freq="M") - 1).strftime("%Y-%m")
    lignes = []

    for _, client in clients.iterrows():
        cid, obj = client["client_id"], client["objectif"]
        a = ads_mois[ads_mois["client_id"] == cid]
        histo = mensuel[(mensuel["client_id"] == cid) & (mensuel["mois"] <= mois)].tail(12)
        cur = histo[histo["mois"] == mois].iloc[0]
        prec = histo[histo["mois"] == mois_prec]
        prec = prec.iloc[0] if not prec.empty else None

        par_campagne = resumer(a, ["plateforme", "campagne"])
        par_age, par_ville = resumer(a, ["age"]), resumer(a, ["ville"])
        ab_client = ab.loc[cid] if cid in ab.index else None

        notes = passe_ia(commentaires(client, cur, prec, par_campagne, par_age, ab_client), client["nom"])
        # le post-it : le test A/B s'il a donné un vrai gagnant, sinon la tendance du mois
        a_retenir = notes[-1] if ab_client is not None and "clairement" in notes[-1] else notes[0]

        hero, tickets = chiffres_cles(cur, prec, obj)
        ecrire_rapport(
            dossier / f"{cid}.html",
            client=client, mois_txt=mois_lisible(mois), hero=hero, tickets=tickets,
            notes=notes, a_retenir=a_retenir,
            graphes={
                "tendance": graphe_tendance(histo, obj),
                "campagnes": graphe_campagnes(par_campagne, obj),
                "audience": graphe_audience(par_age, par_ville, obj),
            },
        )
        lignes.append({
            "fichier": f"{cid}.html", "nom": client["nom"], "secteur": client["secteur"], "objectif": obj,
            "resultat": f"{nb(cur[obj])} {obj}",
            "delta": _delta(cur[obj], None if prec is None else prec[obj]),
        })

    duree = f"{time.perf_counter() - t0:.1f}".replace(".", ",")
    ecrire_index(dossier / "index.html", mois_txt=mois_lisible(mois), lignes=lignes)
    print(f"{len(lignes)} rapports dans {dossier} ({duree} s)")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--mois", default="2024-12", help="mois au format AAAA-MM")
    main(p.parse_args().mois)
