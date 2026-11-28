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



ORDRE_EXP = [
    "Débutant (0-4 ans)", "Intermédiaire (5-9 ans)",
    "Confirmé (10-19 ans)", "Expérimenté (20 ans et +)",
]
SEUIL_MIN = 30  # effectif minimum pour comparer un groupe


def tranche_experience(df):
    """Regroupe YearsCode en 4 tranches (0-4, 5-9, 10-19, 20+ ans). Choix de regroupement, non normatif."""
    annees = pd.to_numeric(df["YearsCode"], errors="coerce")
    return pd.cut(annees, bins=[-1, 4, 9, 19, 200], labels=ORDRE_EXP)


def repartition_experience(df):
    """Retourne (tableau, nb_repondants) pour les 4 tranches d'expérience."""
    s = tranche_experience(df).dropna()
    n = len(s)
    table = (s.value_counts().reindex(ORDRE_EXP).fillna(0).astype(int)
             .rename_axis("Tranche").reset_index(name="Effectif"))
    table["Part (%)"] = (table["Effectif"] / n * 100).round(1) if n else 0.0
    return table, n


def utilise_ia(df):
    """True si la personne utilise au moins un outil d'IA, False si « I don't use AI tools », NaN si non répondu."""
    s = df["AISelect"].dropna().astype(str)
    return (~s.str.contains("I don't use AI tools", regex=False)).reindex(df.index)


def croisement_ia(df, colonne):
    """Part des utilisateurs d'IA par groupe de `colonne`. Ne garde que les groupes d'au moins SEUIL_MIN répondants."""
    base = pd.DataFrame({"groupe": df[colonne], "ia": utilise_ia(df)}).dropna()
    base["ia"] = base["ia"].astype(float)
    res = base.groupby("groupe", observed=True)["ia"].agg(["size", "mean"]).reset_index()
    res = res[res["size"] >= SEUIL_MIN].copy()
    res["mean"] = (res["mean"] * 100).round(1)
    res = res.rename(columns={"groupe": "Groupe", "size": "Effectif", "mean": "Part utilisateurs IA (%)"})
    return res.sort_values("Part utilisateurs IA (%)", ascending=False).reset_index(drop=True)
