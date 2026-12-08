# Mise en page des rapports clients : un fichier HTML autonome par client,
# graphiques intégrés en images (le rapport s'ouvre même hors ligne).
#
# Charte : papier crème, encre bleu nuit, terre cuite pour ce qui compte,
# olive pour le reste.

import base64
import io
import logging
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
logging.getLogger("matplotlib.font_manager").setLevel(logging.ERROR)  # pas de spam si une police manque
import matplotlib.pyplot as plt
import pandas as pd
from jinja2 import Template

ENCRE, TERRE, OLIVE, SABLE, PAPIER = "#1E2A2F", "#C8553D", "#6B7F3A", "#E3D5B8", "#F6F1E7"
MOIS_FR = ["janv.", "févr.", "mars", "avr.", "mai", "juin", "juil.", "août", "sept.", "oct.", "nov.", "déc."]
MOIS_LONG = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août",
             "septembre", "octobre", "novembre", "décembre"]

plt.rcParams.update({
    "font.family": ["Segoe UI", "Arial", "Helvetica", "DejaVu Sans"],
    "font.size": 10,
    "axes.edgecolor": ENCRE,
    "axes.labelcolor": ENCRE,
    "xtick.color": ENCRE,
    "ytick.color": ENCRE,
    "figure.facecolor": PAPIER,
    "axes.facecolor": PAPIER,
})


def mois_lisible(m):  # "2024-10" -> "octobre 2024"
    annee, num = m.split("-")
    return f"{MOIS_LONG[int(num) - 1]} {annee}"


def nb(x, dec=0):  # 1234567.8 -> "1 234 568"
    return f"{x:,.{dec}f}".replace(",", "\u00a0").replace(".", ",")


def _png(fig):
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=120, bbox_inches="tight", facecolor=PAPIER)
    plt.close(fig)
    return base64.b64encode(buf.getvalue()).decode()


def _epure(ax, garder=("left", "bottom")):
    for cote in ("top", "right", "left", "bottom"):
        ax.spines[cote].set_visible(cote in garder)
    ax.tick_params(length=0)


def graphe_tendance(mensuel, obj):
    x = [MOIS_FR[int(m[-2:]) - 1] for m in mensuel["mois"]]
    fig, ax = plt.subplots(figsize=(8.6, 3))
    ax.fill_between(x, mensuel["depense_da"] / 1000, color=SABLE, step="mid", alpha=0.9)
    ax.set_ylabel("dépense (milliers DA)", fontsize=9)
    _epure(ax, garder=("bottom",))
    ax2 = ax.twinx()
    ax2.plot(x, mensuel[obj], color=TERRE, lw=2.2, marker="o", ms=5, mfc=PAPIER, mew=2)
    _epure(ax2, garder=())
    ax2.set_yticks([])
    i = int(mensuel[obj].values.argmax())
    ax2.annotate("meilleur mois", xy=(i, mensuel[obj].iloc[i]), xytext=(i - 0.6, mensuel[obj].max() * 1.04),
                 color=TERRE, fontsize=9, ha="right", arrowprops=dict(arrowstyle="-", color=TERRE, lw=0.8))
    ax2.set_ylim(0, mensuel[obj].max() * 1.15)
    ax2.text(len(x) - 0.6, mensuel[obj].iloc[-1], f"  {nb(mensuel[obj].iloc[-1])} {obj}",
             color=TERRE, va="center", fontsize=9, fontweight="bold")
    return _png(fig)


def graphe_campagnes(par_campagne, obj):
    cle, titre = ("cout_contact_da", "coût par contact (DA) — plus c'est bas, mieux c'est") if obj == "contacts" \
        else ("roas", "DA de chiffre d'affaires pour 1 DA investi")
    d = par_campagne.sort_values(cle, ascending=(cle == "roas"))
    noms = d["plateforme"].str.replace(" Ads", "") + " · " + d["campagne"]
    best = d[cle].idxmin() if cle == "cout_contact_da" else d[cle].idxmax()
    couleurs = [TERRE if i == best else OLIVE for i in d.index]
    fig, ax = plt.subplots(figsize=(8.6, 2.2))
    ax.hlines(noms, 0, d[cle], color=couleurs, lw=2)
    ax.scatter(d[cle], noms, color=couleurs, s=70, zorder=3)
    for n, v in zip(noms, d[cle]):
        ax.text(v, n, f"   {nb(v, 1 if cle == 'roas' else 0)}", va="center", fontsize=9, color=ENCRE)
    ax.set_title(titre, loc="left", fontsize=9, color="#6b6b6b")
    ax.set_xticks([])
    _epure(ax, garder=())
    return _png(fig)


def graphe_audience(par_age, par_ville, obj):
    fig, (a, b) = plt.subplots(1, 2, figsize=(8.6, 2.3), gridspec_kw={"wspace": 0.45})
    for ax, d, col, titre in ((a, par_age, "age", "par tranche d'âge"), (b, par_ville, "ville", "par ville")):
        d = d.sort_values(obj)
        couleurs = [TERRE if v == d[obj].max() else SABLE for v in d[obj]]
        ax.barh(d[col], d[obj], color=couleurs, height=0.55)
        for y, v in zip(d[col], d[obj]):
            ax.text(v, y, f" {nb(v)}", va="center", fontsize=9)
        ax.set_title(f"{obj} {titre}", loc="left", fontsize=9, color="#6b6b6b")
        ax.set_xticks([])
        _epure(ax, garder=())
    return _png(fig)


def _delta(nouveau, ancien, cout=False):
    # cout=True : une baisse est une bonne nouvelle ; cout=None : ni bon ni mauvais (le budget)
    if ancien is None or pd.isna(ancien) or ancien == 0 or pd.isna(nouveau):
        return None
    v = nouveau / ancien - 1
    bon = None if cout is None else (v < 0 if cout else v >= 0)
    return {"txt": f"{'▲' if v >= 0 else '▼'} {abs(v) * 100:.0f}\u00a0%", "bon": bon}


def chiffres_cles(cur, prec, obj):
    p = (lambda k: None if prec is None else prec[k])
    hero = {"valeur": nb(cur[obj]), "libelle": obj, "delta": _delta(cur[obj], p(obj))}
    if obj == "contacts":
        tickets = [("coût par contact", f"{nb(cur['cout_contact_da'])} DA", "cout_contact_da", True),
                   ("taux de clic", f"{cur['ctr'] * 100:.2f}\u00a0%".replace(".", ","), "ctr", False)]
    else:
        tickets = [("coût par vente", f"{nb(cur['cout_vente_da'])} DA", "cout_vente_da", True),
                   ("retour sur dépense", f"{nb(cur['roas'], 1)} x", "roas", False)]
    tickets.insert(0, ("budget dépensé", f"{nb(cur['depense_da'])} DA", "depense_da", None))
    return hero, [{"libelle": l, "valeur": v, "delta": _delta(cur[k], p(k), c)} for l, v, k, c in tickets]


GABARIT = Template(open(Path(__file__).with_name("gabarit_rapport.html"), encoding="utf-8").read())
GABARIT_INDEX = Template(open(Path(__file__).with_name("gabarit_index.html"), encoding="utf-8").read())


def ecrire_rapport(chemin, **ctx):
    chemin.parent.mkdir(parents=True, exist_ok=True)
    chemin.write_text(GABARIT.render(**ctx), encoding="utf-8")


def ecrire_index(chemin, **ctx):
    chemin.write_text(GABARIT_INDEX.render(**ctx), encoding="utf-8")
