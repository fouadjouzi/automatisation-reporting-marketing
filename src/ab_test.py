# Test A/B sur les visuels : le CTR du visuel B est-il vraiment différent de A ?
#
# Test du khi-deux sur un tableau 2x2 (visuel x cliqué / pas cliqué).
# Avec ces volumes, c'est équivalent à un test z de comparaison de deux proportions.
#
# NB : avec des centaines de milliers d'impressions, un écart de 2-3 % devient
# "significatif". D'où le seuil de gain minimum : significatif ne veut pas dire utile.

import pandas as pd
from scipy.stats import chi2_contingency

SEUIL = 0.05
GAIN_MINIMUM = 0.05  # en dessous de +5 % de CTR, ça ne vaut pas un changement de budget


def test_visuels(ads, seuil=SEUIL):
    resultats = []
    for cid, g in ads.groupby("client_id"):
        tot = g.groupby("visuel")[["impressions", "clics"]].sum()
        if not {"A", "B"} <= set(tot.index):
            continue
        a, b = tot.loc["A"], tot.loc["B"]
        tableau = [[a.clics, a.impressions - a.clics], [b.clics, b.impressions - b.clics]]
        p = chi2_contingency(tableau, correction=False)[1]
        ctr_a, ctr_b = a.clics / a.impressions, b.clics / b.impressions
        resultats.append({
            "client_id": cid,
            "ctr_a": ctr_a,
            "ctr_b": ctr_b,
            "ecart_b_vs_a": ctr_b / ctr_a - 1,
            "p_value": p,
            "significatif": p < seuil,
        })
    return pd.DataFrame(resultats)


def conclusion(r):
    if not r["significatif"]:
        p = f"{r['p_value']:.2f}".replace(".", ",")
        return (f"Pas de différence nette entre les visuels A et B (p = {p}). "
                "On continue le test avant de toucher au budget.")
    if abs(r["ecart_b_vs_a"]) < GAIN_MINIMUM:
        return (f"Écart statistiquement réel mais faible ({r['ecart_b_vs_a'] * 100:+.0f}\u00a0% de CTR pour B) : "
                "pas de quoi changer le budget à lui seul.")
    gagnant = "B" if r["ecart_b_vs_a"] > 0 else "A"
    return (f"Le visuel {gagnant} fait clairement mieux ({r['ecart_b_vs_a'] * 100:+.0f}\u00a0% de CTR pour B, "
            f"p < 0,05) : on bascule le budget sur le visuel {gagnant}.")
