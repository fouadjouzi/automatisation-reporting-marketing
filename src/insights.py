# Transforme les chiffres en quelques phrases lisibles pour le client.
#
# Dans le vrai workflow, ces commentaires étaient rédigés avec l'IA puis relus.
# Ici ce sont des règles simples (résultat reproductible) ; brancher un LLM
# se fait dans `passe_ia()`.
#
# Plusieurs formulations par message (graine fixe par client et par mois), pour
# que vingt rapports lus à la suite ne se répètent pas mot pour mot.

import random

import pandas as pd

from src.ab_test import conclusion


def _nb(x, dec=0):
    return f"{x:,.{dec}f}".replace(",", "\u00a0").replace(".", ",")


def _pct(x):
    return f"{x * 100:.0f}\u00a0%"

FORMULES_HAUSSE = [
    "Bonne dynamique : {obj} en hausse de {v} par rapport au mois dernier.",
    "{Obj} : +{v} sur le mois.",
    "Le mois se termine avec {v} de {obj} en plus.",
]
FORMULES_BAISSE = [
    "{Obj} en recul de {v} par rapport au mois dernier.",
    "Mois plus calme : {v} de {obj} en moins.",
    "On perd {v} de {obj} sur le mois, à surveiller.",
]


def _variation(nouveau, ancien):
    if ancien is None or pd.isna(ancien) or ancien == 0:
        return None
    return nouveau / ancien - 1


def commentaires(client, kpi_mois, kpi_prec, par_campagne, par_age, ab):
    r = random.Random(f"{client['client_id']}-{kpi_mois['mois']}")  # varié mais reproductible
    obj = client["objectif"]
    notes = []

    if kpi_prec is not None:
        v = _variation(kpi_mois[obj], kpi_prec[obj])
        if v is not None:
            modele = r.choice(FORMULES_HAUSSE if v >= 0 else FORMULES_BAISSE)
            notes.append(modele.format(obj=obj, Obj=obj.capitalize(), v=_pct(abs(v))))

        cle, libelle = ("cout_contact_da", "Coût par contact") if obj == "contacts" else ("cout_vente_da", "Coût par vente")
        v = _variation(kpi_mois[cle], kpi_prec[cle])
        if v is not None and abs(v) >= 0.05:
            sens = "en hausse" if v > 0 else "en baisse"
            notes.append(f"{libelle} {sens} de {_pct(abs(v))}.")

    if obj == "contacts":
        top = par_campagne.sort_values("cout_contact_da").iloc[0]
        notes.append(f"Campagne la plus rentable : {top['plateforme']} / {top['campagne']}, "
                     f"à {_nb(top['cout_contact_da'])} DA le contact.")
        meilleur_age = par_age.sort_values("cout_contact_da").iloc[0]["age"]
    else:
        top = par_campagne.sort_values("roas", ascending=False).iloc[0]
        notes.append(f"Meilleur retour : {top['plateforme']} / {top['campagne']}, "
                     f"{_nb(top['roas'], 1)} DA de chiffre d'affaires pour 1 DA investi.")
        meilleur_age = par_age.sort_values("taux_conv", ascending=False).iloc[0]["age"]
    notes.append(f"Ce mois-ci, ce sont les {meilleur_age} ans qui répondent le mieux.")

    if ab is not None:
        notes.append(conclusion(ab))
    return notes


def passe_ia(notes, nom_client):
    # TODO : envoyer notes + KPI à un LLM pour reformuler dans le ton du client.
    # Laissé hors ligne dans cette démo.
    return notes
