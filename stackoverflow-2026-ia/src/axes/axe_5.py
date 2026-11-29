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


# ---------- Expérience et usage de l'IA ----------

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
    """True si la personne utilise au moins un outil d'IA, False si « I don't use AI tools », NaN si non répondu.
    L'apostrophe du CSV est typographique (’), d'où le « . » dans le motif."""
    s = df["AISelect"].dropna().astype(str)
    return (~s.str.contains(r"I don.t use AI tools", regex=True)).reindex(df.index)


def croisement_ia(df, colonne):
    """Part des utilisateurs d'IA par groupe de `colonne`. Ne garde que les groupes d'au moins SEUIL_MIN répondants."""
    base = pd.DataFrame({"groupe": df[colonne], "ia": utilise_ia(df)}).dropna()
    base["ia"] = base["ia"].astype(float)
    res = base.groupby("groupe", observed=True)["ia"].agg(["size", "mean"]).reset_index()
    res = res[res["size"] >= SEUIL_MIN].copy()
    res["mean"] = (res["mean"] * 100).round(1)
    res = res.rename(columns={"groupe": "Groupe", "size": "Effectif", "mean": "Part utilisateurs IA (%)"})
    return res.sort_values("Part utilisateurs IA (%)", ascending=False).reset_index(drop=True)


def ajouter_ic(cr):
    """Ajoute un intervalle de confiance à 95 % (approximation normale) à la part d'utilisateurs d'IA."""
    t = cr.copy()
    p = t["Part utilisateurs IA (%)"] / 100
    marge = 1.96 * (p * (1 - p) / t["Effectif"]) ** 0.5 * 100
    t["IC bas (%)"] = (t["Part utilisateurs IA (%)"] - marge).round(1)
    t["IC haut (%)"] = (t["Part utilisateurs IA (%)"] + marge).round(1)
    return t


def matrice_ia(df, ligne, colonne, top=8):
    """Part d'utilisateurs d'IA (%) pour chaque couple ligne × colonne. Cellules de moins de SEUIL_MIN masquées."""
    base = pd.DataFrame({"l": df[ligne], "c": df[colonne], "ia": utilise_ia(df)}).dropna()
    base["ia"] = base["ia"].astype(float)
    lignes = base["l"].value_counts().head(top).index
    base = base[base["l"].isin(lignes)]
    g = base.groupby(["l", "c"], observed=True)["ia"].agg(["size", "mean"]).reset_index()
    g = g[g["size"] >= SEUIL_MIN]
    pivot = g.pivot(index="l", columns="c", values="mean") * 100
    effectifs = g.pivot(index="l", columns="c", values="size")
    return pivot.round(1), effectifs


def part_utilisateurs_ia(df):
    """(% d'utilisateurs d'au moins un outil d'IA, effectif ayant répondu à AISelect)."""
    ia = utilise_ia(df).dropna().astype(float)
    return (ia.mean() * 100 if len(ia) else float("nan")), len(ia)


# Variables proposées au lecteur pour croiser l'usage de l'IA (réponse unique uniquement)
CROISEMENTS_IA = {
    "Tranche": "Tranche d'expérience",
    "Age": "Tranche d'âge",
    "Role": "Rôle principal",
    "Education": "Niveau d'études",
    "OrgSize": "Taille de l'entreprise",
}


def repartition_croisee(df, ligne, colonne, ordre_colonnes=None, min_n=SEUIL_MIN):
    """Répartition (%) de `colonne` dans chaque groupe de `ligne` (chaque ligne = 100 %).
    Renvoie (tableau, effectif par groupe) ; groupes de moins de min_n répondants écartés."""
    d = pd.DataFrame({"l": df[ligne], "c": df[colonne]}).dropna()
    tailles = d["l"].value_counts()
    tailles = tailles[tailles >= min_n]
    d = d[d["l"].isin(tailles.index)]
    if d.empty:
        return pd.DataFrame(), tailles
    tab = pd.crosstab(d["l"], d["c"], normalize="index") * 100
    if ordre_colonnes:
        tab = tab.reindex(columns=[c for c in ordre_colonnes if c in tab.columns])
    return tab, tailles


# ---------- Outils d'IA, comparaisons et exploration ----------

OUTILS_IA = {
    "General-purpose AI chat tools": "Chats IA généralistes",
    "AI coding assistants or coding agents": "Assistants de code",
    "AI agents or automated workflows": "Agents / workflows",
    "Internal AI tools built by my company": "Outils internes",
}


def _intervalle(pct, n):
    """Intervalle de confiance à 95 % d'une part en % (approximation normale)."""
    if not n:
        return float("nan"), float("nan")
    p = pct / 100
    marge = 1.96 * (p * (1 - p) / n) ** 0.5 * 100
    return max(0.0, pct - marge), min(100.0, pct + marge)


def indicateurs_outils(df):
    """Tableau booléen par répondant ayant répondu à AISelect : utilise chaque outil, et au moins un outil."""
    s = df["AISelect"].dropna().astype(str)
    res = pd.DataFrame(index=s.index)
    res["Au moins un outil d'IA"] = ~s.str.contains(r"I don.t use AI tools", regex=True)
    for brut, libelle in OUTILS_IA.items():
        res[libelle] = s.str.contains(brut, regex=False)
    return res


def outils_par_groupe(df, groupe, min_n=SEUIL_MIN):
    """% d'utilisateurs de chaque outil d'IA dans chaque groupe (groupes de moins de min_n écartés).
    Renvoie (tableau groupes × outils en %, effectif par groupe)."""
    ind = indicateurs_outils(df)
    g = df.loc[ind.index, groupe]
    ind = ind[g.notna()]
    g = g[g.notna()]
    tailles = g.value_counts()
    tailles = tailles[tailles >= min_n]
    garder = g.isin(tailles.index)
    if not garder.any():
        return pd.DataFrame(), tailles
    tab = ind[garder].groupby(g[garder], observed=True).mean() * 100
    return tab, tailles


def comparer_zones(df_a, df_b):
    """Compare deux périmètres (ex. Monde et France) sur les indicateurs de profil et d'usage de l'IA.
    Chaque ligne : % et intervalle de confiance des deux zones, et si l'écart est établi."""
    def mesures(d):
        res = {}
        p, n = part_jeunes(d)
        res["18-34 ans"] = (p, n)
        emp = d["Employment"].dropna().astype(str)
        res["Salariés"] = ((emp.str.split(";").apply(lambda l: "Employed" in [x.strip() for x in l]).mean() * 100)
                           if len(emp) else float("nan"), len(emp))
        tr = tranche_experience(d).dropna()
        res["Débutants (0-4 ans)"] = ((tr == ORDRE_EXP[0]).mean() * 100 if len(tr) else float("nan"), len(tr))
        res["Expérimentés (20 ans et +)"] = ((tr == ORDRE_EXP[3]).mean() * 100 if len(tr) else float("nan"), len(tr))
        ind = indicateurs_outils(d)
        for col in ind.columns:
            res[col] = (ind[col].mean() * 100 if len(ind) else float("nan"), len(ind))
        return res
    a, b = mesures(df_a), mesures(df_b)
    lignes = []
    for libelle in a:
        pa, na = a[libelle]
        pb, nb = b[libelle]
        ba, ha = _intervalle(pa, na)
        bb, hb = _intervalle(pb, nb)
        lignes.append({"indicateur": libelle, "pct A": pa, "n A": na, "IC bas A": ba, "IC haut A": ha,
                       "pct B": pb, "n B": nb, "IC bas B": bb, "IC haut B": hb,
                       "écart établi": bool(na and nb and (bb > ha or ba > hb))})
    return pd.DataFrame(lignes)
