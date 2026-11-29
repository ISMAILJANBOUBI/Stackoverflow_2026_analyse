"""Axe 3 — Confiance dans l'IA : opinion, confiance dans les réponses, tâches complexes.

Logique pure (pandas), sans Streamlit. Travaille sur les colonnes BRUTES de l'enquête 2026.
Colonnes : AITrust, AISentiment, AIComplex.
"""
from __future__ import annotations

import re

import numpy as np
import pandas as pd

QUESTIONS = {
    "AITrust": "Confiance dans les réponses de l'IA",
    "AISentiment": "Opinion sur l'IA",
    "AIComplex": "IA et tâches complexes",
}

# Règles de recodage : motif (minuscules, regex) -> modalité en français. La première règle qui correspond gagne.
RECODAGE: dict[str, list[tuple[str, str]]] = {
    "AITrust": [
        (r"including important", "Très confiant"),
        (r"but not important", "Plutôt confiant"),
        (r"easily verify", "Confiant si vérifiable"),
        (r"low-risk", "Confiance limitée"),
        (r"do not trust", "Plutôt méfiant"),
        (r"not sure", "Ne sait pas / pas d'usage"),
    ],
    "AISentiment": [
        (r"very unfavorable", "Très défavorable"),
        (r"somewhat unfavorable", "Défavorable"),
        (r"very favorable", "Très favorable"),
        (r"somewhat favorable", "Favorable"),
        (r"neutral", "Neutre"),
        (r"not sure", "Ne sait pas"),
    ],
    "AIComplex": [
        (r"don.?t use|don.?t know", "Pas d'usage / ne sait pas"),  # apostrophe droite ou typographique
        (r"very well", "Très bien"),
        (r"good, but not great", "Bien"),
        (r"neither good", "Ni bien ni mal"),
        (r"very poor", "Très mal"),
        (r"bad at", "Mal"),
    ],
}

ORDRE: dict[str, list[str]] = {
    "AITrust": ["Très confiant", "Plutôt confiant", "Confiant si vérifiable", "Confiance limitée",
                "Plutôt méfiant", "Ne sait pas / pas d'usage"],
    "AISentiment": ["Très favorable", "Favorable", "Neutre", "Défavorable", "Très défavorable", "Ne sait pas"],
    "AIComplex": ["Très bien", "Bien", "Ni bien ni mal", "Mal", "Très mal", "Pas d'usage / ne sait pas"],
}

CONFIANCE = {"Très confiant", "Plutôt confiant"}
MEFIANCE = {"Plutôt méfiant"}


def recoder(serie: pd.Series, colonne: str) -> pd.Series:
    """Réponses brutes -> modalités en français ; NaN si aucune règle ne correspond."""
    regles = RECODAGE[colonne]

    def une_valeur(valeur):
        if pd.isna(valeur):
            return np.nan
        texte = str(valeur).strip().lower()
        for motif, libelle in regles:
            if re.search(motif, texte):
                return libelle
        return np.nan

    return serie.map(une_valeur)


def distribution(df: pd.DataFrame, colonne: str) -> tuple[pd.DataFrame, int]:
    """Parts par modalité (sur les répondants ayant répondu) et effectif correspondant."""
    recodees = recoder(df[colonne], colonne).dropna()
    n = len(recodees)
    compte = recodees.value_counts().reindex(ORDRE[colonne], fill_value=0)
    table = pd.DataFrame({"modalité": compte.index, "n": compte.values})
    table["pct"] = 100 * table["n"] / n if n else 0.0
    return table, n


def part_confiance(df: pd.DataFrame) -> tuple[float, float, int]:
    """(% qui font confiance, % qui se méfient, effectif) sur la question de confiance."""
    recodees = recoder(df["AITrust"], "AITrust").dropna()
    n = len(recodees)
    if n == 0:
        return np.nan, np.nan, 0
    return (100 * recodees.isin(CONFIANCE).mean(), 100 * recodees.isin(MEFIANCE).mean(), n)


def solde_par_groupe(df: pd.DataFrame, groupe: str, min_n: int = 30) -> pd.DataFrame:
    """Solde de confiance (% confiants − % méfiants) par groupe, groupes de moins de min_n écartés."""
    d = pd.DataFrame({"h": recoder(df["AITrust"], "AITrust"), "groupe": df[groupe]}).dropna()
    lignes = []
    for nom, sous in d.groupby("groupe", observed=True):
        if len(sous) < min_n:
            continue
        confiants = 100 * sous["h"].isin(CONFIANCE).mean()
        mefiants = 100 * sous["h"].isin(MEFIANCE).mean()
        lignes.append({"groupe": str(nom), "n_groupe": len(sous),
                       "% confiants": confiants, "% méfiants": mefiants, "solde": confiants - mefiants})
    return pd.DataFrame(lignes, columns=["groupe", "n_groupe", "% confiants", "% méfiants", "solde"]) \
        .sort_values("solde", ascending=False).reset_index(drop=True)


def intervalle(pct: float, n: int) -> tuple[float, float]:
    """Intervalle de confiance à 95 % d'une part en % (approximation normale)."""
    if not n:
        return np.nan, np.nan
    p = pct / 100
    marge = 1.96 * np.sqrt(p * (1 - p) / n) * 100
    return max(0.0, pct - marge), min(100.0, pct + marge)


def ajouter_ic(solde: pd.DataFrame) -> pd.DataFrame:
    """Ajoute l'intervalle de confiance à 95 % de « % confiants » à un tableau issu de solde_par_groupe."""
    t = solde.copy()
    bornes = [intervalle(p, n) for p, n in zip(t["% confiants"], t["n_groupe"])]
    t["IC bas"] = [b[0] for b in bornes]
    t["IC haut"] = [b[1] for b in bornes]
    return t


def ecart_etabli(haut: pd.Series, bas: pd.Series) -> bool:
    """True si les intervalles de confiance de deux groupes ne se chevauchent pas."""
    return bool(haut["IC bas"] > bas["IC haut"])


def croisement(df: pd.DataFrame, ligne: str, colonne: str) -> pd.DataFrame:
    """Part (%) des modalités de `colonne` au sein de chaque modalité de `ligne` (chaque ligne fait 100 %)."""
    d = pd.DataFrame({"l": recoder(df[ligne], ligne), "c": recoder(df[colonne], colonne)}).dropna()
    tab = pd.crosstab(d["l"], d["c"], normalize="index") * 100
    return tab.reindex(index=ORDRE[ligne], columns=ORDRE[colonne]).fillna(0)


def part_modalites(df: pd.DataFrame, colonne: str, modalites: set[str]) -> tuple[float, int]:
    """(% des répondants dont la réponse recodée est dans `modalites`, effectif ayant répondu)."""
    recodees = recoder(df[colonne], colonne).dropna()
    n = len(recodees)
    return (100 * recodees.isin(modalites).mean() if n else np.nan), n
