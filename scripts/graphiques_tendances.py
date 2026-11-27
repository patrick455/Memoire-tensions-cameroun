"""Graphiques descriptifs des tendances du conflit au Cameroun (export ACLED agrégé par semaine).

Usage : python scripts/graphiques_tendances.py  (depuis la racine du dépôt)
Lit le CSV ACLED de ACLED_DATA/ sans le modifier ; écrit les figures (PNG + PDF)
et les tableaux récapitulatifs (CSV) dans resultats/tendances_conflit/.
"""
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from matplotlib.colors import LinearSegmentedColormap

ICI = Path(__file__).resolve().parent
RACINE = ICI.parent
SORTIE = RACINE / "resultats" / "tendances_conflit"
SORTIE.mkdir(parents=True, exist_ok=True)
SOURCE = RACINE / "ACLED_DATA" / "ACLED Data_2026-10-12_event_date_from_2016-09-01_event_date_to_2026-10-12.csv"

TYPES = {  # ordre fixe = ordre des couleurs
    "Violence against civilians": "Violence contre les civils",
    "Battles": "Combats",
    "Strategic developments": "Développements stratégiques",
    "Riots": "Émeutes",
    "Protests": "Manifestations",
    "Explosions/Remote violence": "Explosions / violence à distance",
}
COUL = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]
GRIS = "#9c9c9c"
TXT, TXT2, GRILLE = "#191919", "#666666", "#e6e6e6"
REGIONS_CLES = ["Nord-Ouest", "Sud-Ouest", "Extrême-Nord"]
SEQ = LinearSegmentedColormap.from_list("bleu", ["#f4f8fd", "#cce3fd", "#84b9f3", "#338ced", "#1b64be", "#0e3d7e"])

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 9.5, "axes.edgecolor": TXT2, "axes.labelcolor": TXT2,
    "xtick.color": TXT2, "ytick.color": TXT2, "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "axes.grid.axis": "y", "grid.color": GRILLE, "grid.linewidth": 0.8,
    "axes.axisbelow": True, "axes.titlesize": 10.5, "axes.titleweight": "bold", "axes.titlecolor": TXT,
    "axes.titlelocation": "left", "legend.frameon": False, "savefig.dpi": 300, "savefig.bbox": "tight",
})
SOURCE_TXT = "Source : ACLED, export du 12/10/2026 (données agrégées par semaine), calculs de l'auteur."


def charger():
    d = pd.read_csv(SOURCE)
    d = d[d["country"] == "Cameroon"].copy()          # retire 2 lignes « International Waters »
    d["semaine"] = pd.to_datetime(d["week"])
    d["mois"] = d["semaine"].dt.to_period("M").dt.to_timestamp()
    d["annee"] = d["semaine"].dt.year
    d["region"] = d["admin1"].replace({"Extreme-Nord": "Extrême-Nord"})
    d["type"] = d["event_type"].map(TYPES)
    # Mois complets uniquement : septembre 2016 à septembre 2026
    d = d[(d["mois"] >= "2016-09-01") & (d["mois"] <= "2026-09-01")]
    return d


def sauver(fig, nom, y=-0.01):
    fig.text(0.01, y, SOURCE_TXT, fontsize=7.5, color=TXT2, ha="left", va="top")
    for ext in ("png", "pdf"):
        fig.savefig(SORTIE / f"{nom}.{ext}")
    plt.close(fig)


def axe_temps(ax):
    ax.xaxis.set_major_locator(mdates.YearLocator())
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    ax.margins(x=0.01)


def fig1_mensuel(d):
    m = d.groupby("mois")[["events", "fatalities"]].sum()
    m = m.reindex(pd.date_range(m.index.min(), m.index.max(), freq="MS"), fill_value=0)
    m.to_csv(SORTIE / "tab_mensuel_total.csv", index_label="mois")
    fig, axes = plt.subplots(2, 1, figsize=(8, 5.6), sharex=True)
    for ax, col, titre, c in [(axes[0], "events", "Nombre d'événements par mois", COUL[0]),
                              (axes[1], "fatalities", "Nombre de décès par mois", COUL[7])]:
        ax.bar(m.index, m[col], width=24, color=c, alpha=0.35, linewidth=0, label="Valeur mensuelle")
        ax.plot(m.index, m[col].rolling(6, center=True).mean(), color=c, lw=2, label="Moyenne mobile 6 mois")
        ax.set_title(titre)
        ax.set_ylim(bottom=0)
        pic = m[col].idxmax()
        ax.annotate(f"{m[col].max():,}".replace(",", " ") + f"\n{pic:%m/%Y}", (pic, m[col].max()),
                    xytext=(-6, 0), textcoords="offset points", fontsize=8, color=TXT2, va="top", ha="right")
    axes[0].legend(loc="upper left", fontsize=8)
    axe_temps(axes[1])
    fig.tight_layout()
    sauver(fig, "fig1_evenements_deces_par_mois")


def fig2_types(d):
    t = d.pivot_table(index="mois", columns="type", values="events", aggfunc="sum", fill_value=0)
    t = t.reindex(columns=list(TYPES.values()))
    t = t.reindex(pd.date_range(t.index.min(), t.index.max(), freq="MS"), fill_value=0)
    t.to_csv(SORTIE / "tab_mensuel_evenements_par_type.csv", index_label="mois")
    f = d.pivot_table(index="mois", columns="type", values="fatalities", aggfunc="sum", fill_value=0)
    f.reindex(columns=list(TYPES.values())).to_csv(SORTIE / "tab_mensuel_deces_par_type.csv", index_label="mois")
    fig, axes = plt.subplots(3, 2, figsize=(8.5, 7), sharex=True, sharey=True)
    for i, (ax, typ) in enumerate(zip(axes.flat, TYPES.values())):
        ax.fill_between(t.index, t[typ], color=COUL[i], alpha=0.18, linewidth=0)
        ax.plot(t.index, t[typ], color=COUL[i], lw=1.4)
        ax.set_title(typ, fontsize=9.5)
        axe_temps(ax)
        ax.xaxis.set_major_locator(mdates.YearLocator(2))
    fig.suptitle("Nombre d'événements par mois, selon le type d'événement", x=0.01, ha="left",
                 fontweight="bold", color=TXT, fontsize=11)
    fig.tight_layout()
    sauver(fig, "fig2_evenements_par_type_mensuel")


def regroupe(d):
    return d["region"].where(d["region"].isin(REGIONS_CLES), "Autres régions")


def fig3_regions_annee(d):
    d = d.assign(reg=regroupe(d))
    ordre = REGIONS_CLES + ["Autres régions"]
    couleurs = COUL[:3] + [GRIS]
    fig, axes = plt.subplots(1, 2, figsize=(9, 4))
    for ax, col, titre in [(axes[0], "events", "Événements par an"), (axes[1], "fatalities", "Décès par an")]:
        p = d.pivot_table(index="annee", columns="reg", values=col, aggfunc="sum", fill_value=0)[ordre]
        p.to_csv(SORTIE / f"tab_annuel_{'evenements' if col == 'events' else 'deces'}_par_region.csv")
        bas = 0
        for r, c in zip(ordre, couleurs):
            ax.bar(p.index, p[r], bottom=bas, color=c, width=0.75, edgecolor="white", linewidth=1, label=r)
            bas = bas + p[r]
        ax.set_title(titre)
        ax.set_xticks(p.index)
        ax.set_xticklabels([f"{a}*" if a in (2016, 2026) else str(a) for a in p.index], rotation=45)
    h, l = axes[0].get_legend_handles_labels()
    fig.legend(h, l, loc="lower center", bbox_to_anchor=(0.5, -0.06), ncol=4, fontsize=8.5)
    fig.tight_layout()
    fig.text(0.01, -0.10, "* Année partielle : 2016 à partir de septembre, 2026 jusqu'à fin septembre.",
             fontsize=7.5, color=TXT2)
    sauver(fig, "fig3_evenements_deces_par_region_annee", y=-0.13)


def fig4_carte_chaleur(d):
    for col, nom, titre in [("events", "fig4a_heatmap_evenements_region_annee", "Événements par région et par an"),
                            ("fatalities", "fig4b_heatmap_deces_region_annee", "Décès par région et par an")]:
        p = d.pivot_table(index="region", columns="annee", values=col, aggfunc="sum", fill_value=0)
        p = p.loc[p.sum(axis=1).sort_values(ascending=False).index]
        fig, ax = plt.subplots(figsize=(8.5, 4.2))
        im = ax.imshow(p.values, cmap=SEQ, aspect="auto")
        ax.grid(False)
        ax.set_xticks(range(p.shape[1]), [f"{a}*" if a in (2016, 2026) else str(a) for a in p.columns])
        ax.set_yticks(range(p.shape[0]), p.index)
        seuil = p.values.max() * 0.55
        for i in range(p.shape[0]):
            for j in range(p.shape[1]):
                v = p.values[i, j]
                ax.text(j, i, f"{v:,}".replace(",", " "), ha="center", va="center", fontsize=7.5,
                        color="white" if v > seuil else TXT)
        for s in ax.spines.values():
            s.set_visible(False)
        ax.tick_params(length=0)
        ax.set_title(titre + "  (* année partielle)")
        fig.colorbar(im, ax=ax, shrink=0.8, pad=0.01).outline.set_visible(False)
        fig.tight_layout()
        sauver(fig, nom)


def fig5_types_par_region(d):
    d = d.assign(reg=regroupe(d))
    ordre = REGIONS_CLES + ["Autres régions"]
    fig, axes = plt.subplots(1, 2, figsize=(9.5, 4), sharey=True)
    for ax, col, titre in [(axes[0], "events", "Événements (total 2016-2026)"),
                           (axes[1], "fatalities", "Décès (total 2016-2026)")]:
        p = d.pivot_table(index="reg", columns="type", values=col, aggfunc="sum", fill_value=0)
        p = p.reindex(index=ordre, columns=list(TYPES.values()), fill_value=0)
        p.to_csv(SORTIE / f"tab_total_{'evenements' if col == 'events' else 'deces'}_region_type.csv")
        gauche = 0
        for i, typ in enumerate(TYPES.values()):
            ax.barh(p.index, p[typ], left=gauche, color=COUL[i], height=0.65, edgecolor="white",
                    linewidth=1, label=typ)
            gauche = gauche + p[typ]
        ax.set_title(titre)
        ax.grid(axis="x"); ax.grid(axis="y", visible=False)
        ax.invert_yaxis() if ax is axes[0] else None
    h, l = axes[0].get_legend_handles_labels()
    fig.tight_layout()
    fig.legend(h, l, loc="upper center", bbox_to_anchor=(0.5, 0.02), ncol=3, fontsize=8.5)
    sauver(fig, "fig5_types_par_region", y=-0.13)


if __name__ == "__main__":
    donnees = charger()
    fig1_mensuel(donnees)
    fig2_types(donnees)
    fig3_regions_annee(donnees)
    fig4_carte_chaleur(donnees)
    fig5_types_par_region(donnees)
    print("Figures écrites dans", ICI)
    print(donnees[["events", "fatalities"]].sum())
