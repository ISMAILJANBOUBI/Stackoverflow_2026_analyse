"""Axe 5 : profil des répondants (calculs uniquement)."""
import pandas as pd

LIBELLES = {
    "Age": "Tranche d'âge",
    "Education": "Niveau d'études",
    "Employment": "Statut d'emploi",
    "Role": "Rôle",
    "OrgSize": "Taille de l'entreprise",
}

ORDRE_AGE = [
    "Under 18 years old", "18-24 years old", "25-34 years old",
    "35-44 years old", "45-54 years old", "55-64 years old",
    "65 years or older", "Prefer not to say",
]

MULTI = {"Employment"}  # réponses multiples séparées par ";"


def distribution(df, colonne):
    """Retourne (tableau, nb_repondants). Part calculée sur les répondants ayant répondu."""
    n = int(df[colonne].notna().sum())
    serie = df[colonne].dropna().astype(str)
    if colonne in MULTI:
        serie = serie.str.split(";").explode().str.strip()
    serie = serie[serie != ""]
    table = serie.value_counts().rename_axis(colonne).reset_index(name="Effectif")
    table["Part (%)"] = (table["Effectif"] / n * 100).round(1) if n else 0.0
    return table, n


def part_jeunes(df):
    """Part des 18-34 ans parmi les répondants ayant indiqué leur âge (hors « Prefer not to say »)."""
    age = df["Age"].dropna()
    age = age[age != "Prefer not to say"]
    if age.empty:
        return float("nan"), 0
    jeunes = age.isin(["18-24 years old", "25-34 years old"]).sum()
    return jeunes / len(age) * 100, len(age)


def part_salaries(df):
    """Part des répondants dont le statut d'emploi contient « Employed »."""
    emp = df["Employment"].dropna().astype(str)
    if emp.empty:
        return float("nan")
    return emp.str.split(";").apply(lambda l: "Employed" in [x.strip() for x in l]).mean() * 100


def annees_pratique_mediane(df):
    """Médiane des années de pratique (YearsCode), en ignorant les valeurs non numériques."""
    s = pd.to_numeric(df["YearsCode"], errors="coerce").dropna()
    return float(s.median()) if not s.empty else float("nan")
