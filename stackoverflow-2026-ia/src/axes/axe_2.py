"""Axe 2 — Outils d'IA : quels outils, à quelle fréquence, lesquels fidélisent.

Logique pure (pandas), sans Streamlit. Travaille sur les colonnes BRUTES de l'enquête 2026.
Colonnes : AIFreq_1..4, AICodeAgent*, LLM*, AIToolCount, AIToolSwitch.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

SEP = ";"

# --- Fréquence d'usage par type d'outil (question matrice AIFreq) ---
TYPES_OUTILS = {
    "AIFreq_1": "Assistants / agents de code",
    "AIFreq_2": "Chatbots généralistes",
    "AIFreq_3": "Agents et workflows automatisés",
    "AIFreq_4": "Outils internes à l'entreprise",
}
FREQUENCES = {
    "Daily": "Tous les jours",
    "Weekly": "Chaque semaine",
    "Monthly or Infrequent": "Mensuel ou rarement",
}
ORDRE_FREQ = list(FREQUENCES.values())

# --- Raisons de changement d'outil (AIToolSwitch) ---
RAISONS_CHANGEMENT = {
    "better output quality": "Meilleure qualité des réponses",
    "organization required": "Imposé ou recommandé par l'organisation",
    "better integration": "Meilleure intégration à l'environnement",
    "lower cost": "Coût plus faible",
    "better support for agents": "Meilleur support des agents / automatisation",
    "too expensive, limited": "Ancien outil trop cher, limité ou indisponible",
    "security, privacy": "Sécurité, confidentialité, conformité",
    "preferred model": "Accès à un modèle / fournisseur préféré",
    "specific feature": "Une fonctionnalité précise",
    "another reason": "Autre raison",
}

# Bornes de nettoyage du nombre d'outils (saisie libre : on écarte les valeurs aberrantes)
MAX_OUTILS = 30


# ---------------------------------------------------------------- utilitaires
def ic95(pct: float, n: int) -> tuple[float, float]:
    """Intervalle de confiance à 95 % d'une proportion (en %), approximation de Wilson."""
    if n <= 0 or pd.isna(pct):
        return (np.nan, np.nan)
    p, z = pct / 100, 1.96
    centre = (p + z**2 / (2 * n)) / (1 + z**2 / n)
    demi = z * math.sqrt(p * (1 - p) / n + z**2 / (4 * n**2)) / (1 + z**2 / n)
    return (100 * max(0.0, centre - demi), 100 * min(1.0, centre + demi))


def eclater(serie: pd.Series) -> pd.Series:
    """Réponses à choix multiples « a;b;c » -> une ligne par choix (index du répondant conservé)."""
    return serie.dropna().astype(str).str.split(SEP).explode().str.strip().loc[lambda s: s != ""]


# ---------------------------------------------------------------- fréquence
def frequence_par_type(df: pd.DataFrame) -> pd.DataFrame:
    """Pour chaque type d'outil : part des utilisateurs par fréquence (sur ceux qui utilisent ce type)."""
    lignes = []
    for col, type_outil in TYPES_OUTILS.items():
        if col not in df.columns:
            continue
        rep = df[col].map(FREQUENCES).dropna()
        n = len(rep)
        for freq in ORDRE_FREQ:
            k = int((rep == freq).sum())
            lignes.append({"type": type_outil, "fréquence": freq, "n": k, "n_type": n,
                           "pct": 100 * k / n if n else 0.0})
    return pd.DataFrame(lignes, columns=["type", "fréquence", "n", "n_type", "pct"])


def part_quotidienne(df: pd.DataFrame, col: str = "AIFreq_1") -> tuple[float, int]:
    """% d'usage quotidien d'un type d'outil, parmi ceux qui l'utilisent, et effectif."""
    rep = df[col].map(FREQUENCES).dropna()
    return (100 * (rep == "Tous les jours").mean() if len(rep) else np.nan), len(rep)


# ---------------------------------------------------------------- choix multiples
def parts_multichoix(df: pd.DataFrame, col: str, top: int | None = None) -> tuple[pd.DataFrame, int]:
    """Part des répondants (ayant répondu à la question) citant chaque outil."""
    n = int(df[col].notna().sum())
    compte = eclater(df[col]).value_counts()
    compte = compte[~compte.index.str.startswith("Other")]
    if top:
        compte = compte.head(top)
    table = pd.DataFrame({"outil": compte.index, "n": compte.values})
    table["pct"] = 100 * table["n"] / n if n else 0.0
    return table, n


def fidelite(df: pd.DataFrame, col_utilise: str, col_admire: str, min_n: int = 30) -> pd.DataFrame:
    """Taux de fidélité = utilisateurs qui veulent continuer / utilisateurs (outils ≥ min_n utilisateurs).

    La colonne « Admired » de l'enquête = « utilisé l'an passé ET veut l'utiliser l'an prochain ».
    """
    n_rep = int(df[col_utilise].notna().sum())
    utilise = eclater(df[col_utilise]).value_counts()
    admire = eclater(df[col_admire]).value_counts()
    utilise = utilise[(utilise >= min_n) & ~utilise.index.str.startswith("Other")]
    table = pd.DataFrame({"outil": utilise.index, "utilisateurs": utilise.values})
    table["fidèles"] = [int(admire.get(o, 0)) for o in table["outil"]]
    table["% usage"] = 100 * table["utilisateurs"] / n_rep if n_rep else 0.0
    table["% fidélité"] = 100 * table["fidèles"] / table["utilisateurs"]
    bornes = [ic95(p, u) for p, u in zip(table["% fidélité"], table["utilisateurs"])]
    table["IC bas"] = [b[0] for b in bornes]
    table["IC haut"] = [b[1] for b in bornes]
    return table.sort_values("% fidélité", ascending=False).reset_index(drop=True)


# ---------------------------------------------------------------- nombre d'outils
def nettoyer_nb_outils(serie: pd.Series) -> pd.Series:
    """Saisie libre -> nombre entier entre 0 et MAX_OUTILS ; le reste devient manquant."""
    x = pd.to_numeric(serie, errors="coerce")
    return x.where((x >= 0) & (x <= MAX_OUTILS) & (x == x.round()))


def distribution_nb_outils(df: pd.DataFrame) -> tuple[pd.DataFrame, int, float]:
    """Répartition du nombre d'outils d'IA utilisés par semaine (classes 0 à « 5 et + »), effectif, médiane."""
    x = nettoyer_nb_outils(df["AIToolCount"]).dropna()
    n = len(x)
    classes = ["0", "1", "2", "3", "4", "5 et +"]
    etiquettes = x.clip(upper=5).astype(int).map(lambda v: "5 et +" if v >= 5 else str(v))
    compte = etiquettes.value_counts().reindex(classes, fill_value=0)
    table = pd.DataFrame({"classe": classes, "n": compte.values})
    table["pct"] = 100 * table["n"] / n if n else 0.0
    return table, n, (float(x.median()) if n else np.nan)


# ---------------------------------------------------------------- changement d'outil
def recoder_changement(valeur) -> str | float:
    """Réponse AIToolSwitch -> « Pas de changement » ou raison en français ; NaN si manquante."""
    if pd.isna(valeur):
        return np.nan
    texte = str(valeur).lower()
    if texte.strip() == "no":
        return "Pas de changement"
    for motif, libelle in RAISONS_CHANGEMENT.items():
        if motif in texte:
            return libelle
    return "Autre raison"


def changement_outil(df: pd.DataFrame) -> tuple[float, int, pd.DataFrame]:
    """% ayant changé d'outil dans l'année, effectif, et raisons (parmi ceux qui ont changé)."""
    rep = df["AIToolSwitch"].map(recoder_changement).dropna()
    n = len(rep)
    changes = rep[rep != "Pas de changement"]
    pct = 100 * len(changes) / n if n else np.nan
    compte = changes.value_counts()
    raisons = pd.DataFrame({"raison": compte.index, "n": compte.values})
    raisons["pct"] = 100 * raisons["n"] / len(changes) if len(changes) else 0.0
    return pct, n, raisons


# ---------------------------------------------------------------- France vs reste du monde
def comparer_zones(df_a: pd.DataFrame, df_b: pd.DataFrame, col: str, outils: list[str],
                   noms: tuple[str, str] = ("France", "Reste du monde")) -> pd.DataFrame:
    """Part citant chaque outil dans deux populations, avec IC 95 % et verdict « écart établi »."""
    lignes = []
    for nom, d in zip(noms, (df_a, df_b)):
        n = int(d[col].notna().sum())
        compte = eclater(d[col]).value_counts()
        for o in outils:
            pct = 100 * compte.get(o, 0) / n if n else np.nan
            bas, haut = ic95(pct, n)
            lignes.append({"outil": o, "zone": nom, "n_zone": n, "pct": pct, "IC bas": bas, "IC haut": haut})
    return pd.DataFrame(lignes)


def ecarts_etablis(comp: pd.DataFrame, noms: tuple[str, str] = ("France", "Reste du monde")) -> pd.DataFrame:
    """Par outil : écart en points et vrai si les IC 95 % des deux zones ne se chevauchent pas."""
    a = comp[comp["zone"] == noms[0]].set_index("outil")
    b = comp[comp["zone"] == noms[1]].set_index("outil")
    res = pd.DataFrame({"outil": a.index, f"% {noms[0]}": a["pct"].values, f"% {noms[1]}": b.loc[a.index, "pct"].values})
    res["écart (pts)"] = res[f"% {noms[0]}"] - res[f"% {noms[1]}"]
    res["écart établi"] = [(a.loc[o, "IC bas"] > b.loc[o, "IC haut"]) or (a.loc[o, "IC haut"] < b.loc[o, "IC bas"])
                           for o in a.index]
    return res
