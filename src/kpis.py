from pathlib import Path

import numpy as np
import pandas as pd

RAW = Path(__file__).resolve().parents[1] / "data" / "raw"
A_SOMMER = ["impressions", "clics", "depense_da", "contacts", "ventes", "ca_da"]


def charger():
    """Renvoie (ads, clients). Une ligne d'ads = un client, une plateforme, une
    campagne, un visuel, une tranche d'âge et une ville, pour un mois."""
    clients = pd.read_csv(RAW / "clients.csv")
    ads = pd.read_csv(RAW / "ads_monthly.csv", dtype={"mois": str})
    return ads, clients


def _div(a, b):
    # division "sans drame" : NaN plutôt qu'infini quand le dénominateur vaut 0
    return a / b.replace(0, np.nan)


def ajouter_kpis(df):
    df = df.copy()
    df["ctr"] = _div(df["clics"], df["impressions"])
    df["cpc_da"] = _div(df["depense_da"], df["clics"])
    df["cout_contact_da"] = _div(df["depense_da"], df["contacts"])
    df["cout_vente_da"] = _div(df["depense_da"], df["ventes"])
    df["taux_conv"] = _div(df["ventes"], df["clics"])
    df["roas"] = _div(df["ca_da"], df["depense_da"])
    return df


def resumer(ads, par):
    """Agrège par les dimensions demandées puis calcule les KPI.
    Important : on somme d'abord, on divise ensuite (jamais de moyenne de ratios)."""
    return ajouter_kpis(ads.groupby(par, as_index=False)[A_SOMMER].sum())
