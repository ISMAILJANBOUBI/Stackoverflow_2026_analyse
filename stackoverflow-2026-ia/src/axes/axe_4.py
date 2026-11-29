"""Axe 4 — Utilité perçue et freins : logique d'analyse (pandas), sans Streamlit.

Question de l'axe : à quoi l'IA sert-elle vraiment aux développeurs, et qu'est-ce qui les freine ?

Colonnes BRUTES de l'enquête 2026 utilisées (voir survey_results_schema_2026.csv) :
- AIImpact_1..7   utilité perçue de l'IA pour 7 tâches (matrice, une réponse par tâche)
- AISat_1..7      effet de l'IA sur la satisfaction pour ces mêmes 7 tâches (matrice)
- Disruption      erreurs de l'IA qui ont coûté le plus de temps (choix multiples, séparés par « ; »)
- AIAvoid         le répondant évite-t-il l'IA, et pour quelle raison principale (choix unique)
- JobEaseAI_1..8 / JobDifficultyAI_1..7 : l'IA est-elle une raison de ce qui a rendu le travail
  plus facile / plus difficile (matrice, posée seulement sur le facteur choisi par le répondant)
- profils : Age, OrgSize, Education, YearsCode, Industry, WorkSetting, Country

Principe : chaque fonction reçoit un DataFrame et renvoie un nombre ou un DataFrame.
Les parts sont toujours calculées sur les répondants qui ont répondu à la question,
et l'effectif est renvoyé avec la part pour pouvoir l'afficher sous la figure.
"""
from __future__ import annotations

import math
import re

import numpy as np
import pandas as pd

SEP = ";"
SEUIL_MIN = 30  # effectif minimal pour afficher un groupe dans une comparaison

# ------------------------------------------------------------------ les 7 tâches
# Le suffixe _k est le même pour AIImpact et AISat (même liste de tâches dans le questionnaire).
TACHES = {
    "1": "Conception",
    "2": "Implémentation",
    "3": "Revue de code",
    "4": "Débogage / refactorisation",
    "5": "Documentation",
    "6": "Exploration d'architecture",
    "7": "Communication",
}

# ------------------------------------------------------------------ règles de recodage
# Motif (regex, sur le texte en minuscules) -> modalité en français. La PREMIÈRE règle qui
# correspond l'emporte : l'ordre compte (« very useful » doit passer avant « useful »).
# « . » remplace l'apostrophe, droite (') ou typographique (’) selon les lignes du CSV.
UTILITE = [
    (r"^very useful", "Très utile"),
    (r"^useful", "Utile"),
    (r"impractical|not useful", "Peu ou pas utile"),
    (r"no strong opinion", "Sans avis"),
    (r"not applicable", "Non applicable"),
]
ORDRE_UTILITE = ["Très utile", "Utile", "Sans avis", "Peu ou pas utile", "Non applicable"]
UTILE = {"Très utile", "Utile"}

SATISFACTION = [
    (r"greatly improved", "Nettement améliorée"),
    (r"somewhat improved", "Plutôt améliorée"),
    (r"no change", "Inchangée"),
    (r"somewhat decreased", "Plutôt dégradée"),
    (r"greatly decreased", "Nettement dégradée"),
]
ORDRE_SATISFACTION = ["Nettement améliorée", "Plutôt améliorée", "Inchangée",
                      "Plutôt dégradée", "Nettement dégradée"]
AMELIOREE = {"Nettement améliorée", "Plutôt améliorée"}
DEGRADEE = {"Plutôt dégradée", "Nettement dégradée"}

EVITEMENT = [
    (r"do not avoid|don.t avoid", "N'évite pas l'IA"),
    (r"job skills|replace", "Peur de perdre ses compétences ou d'être remplacé"),
    (r"moral|ethic", "Raisons morales ou éthiques"),
    (r"privacy|security", "Confidentialité ou sécurité"),
    (r"environment", "Raisons environnementales"),
    (r"training|difficult", "Difficulté ou manque de formation"),
    (r"other", "Autre raison"),
]
ORDRE_EVITEMENT = [libelle for _, libelle in EVITEMENT]
N_EVITE_PAS = "N'évite pas l'IA"

ERREURS = [
    (r"plausible but wrong", "Code plausible mais faux"),
    (r"hard.to.review", "Code généré difficile à relire"),
    (r"missing context", "Contexte manquant"),
    (r"hallucinat", "Paquet ou configuration inventés"),
    (r"stale internal|incorrect or stale", "Connaissances internes fausses ou périmées"),
    (r"outdated api", "API obsolètes"),
    (r"poor debugging", "Mauvaise piste de débogage"),
    (r"security|privacy", "Problème de sécurité ou de confidentialité"),
    (r"licens", "Doute sur la licence ou la source"),
    (r"^other", "Autre"),
]

# « contributed, but were not the main reason » contient « main reason » : on teste « contributed » d'abord.
ROLE_IA = [
    (r"contributed", "L'IA a contribué"),
    (r"main reason", "L'IA est la raison principale"),
    (r"not a reason", "L'IA n'y est pour rien"),
    (r"not sure", "Ne sait pas"),
]
IA_IMPLIQUEE = {"L'IA a contribué", "L'IA est la raison principale"}

# Facteurs proposés (seuls ceux qui ont des réponses dans le fichier 2026 sont listés)
FACTEURS_FACILE = {
    "1": "Priorités ou besoins clairs",
    "2": "Accès aux bons outils",
    "3": "Systèmes et environnements fiables",
    "4": "Documentation, partage de connaissances",
    "5": "Soutien des collègues ou managers",
    "6": "Assez de temps ou de moyens",
    "8": "Meilleurs processus et coordination",
}
FACTEURS_DIFFICILE = {
    "1": "Priorités ou besoins flous",
    "2": "Pas accès aux bons outils",
    "3": "Systèmes et environnements peu fiables",
    "4": "Documentation insuffisante",
    "5": "Manque de soutien",
    "6": "Manque de temps ou de moyens",
    "7": "Processus inefficaces",
}

# Tranches d'expérience (YearsCode) : choix de regroupement, identique à l'axe 5
ORDRE_EXPERIENCE = ["Débutant (0-4 ans)", "Intermédiaire (5-9 ans)",
                    "Confirmé (10-19 ans)", "Expérimenté (20 ans et +)"]


# ================================================================== utilitaires
def _regle(texte: str, regles: list[tuple[str, str]]):
    for motif, libelle in regles:
        if re.search(motif, texte):
            return libelle
    return np.nan


def recoder(serie: pd.Series, regles: list[tuple[str, str]]) -> pd.Series:
    """Réponses brutes -> modalités françaises. NaN si vide OU si aucune règle ne correspond."""
    return serie.map(lambda v: np.nan if pd.isna(v) else _regle(str(v).strip().lower(), regles))


def non_reconnus(serie: pd.Series, regles: list[tuple[str, str]], multichoix: bool = False) -> pd.Series:
    """Réponses non vides qu'aucune règle ne reconnaît (effectif par libellé).
    Sert de contrôle : une règle manquante ferait disparaître des réponses en silence."""
    valeurs = eclater(serie) if multichoix else serie.dropna().astype(str)
    reco = recoder(valeurs, regles)
    return valeurs[reco.isna()].value_counts()


def eclater(serie: pd.Series) -> pd.Series:
    """Choix multiples « a;b;c » -> une ligne par choix ; l'index du répondant est conservé."""
    s = serie.dropna().astype(str).str.split(SEP).explode().str.strip()
    return s[s != ""]


def ic95(pct: float, n: int) -> tuple[float, float]:
    """Intervalle de confiance à 95 % d'une part exprimée en % (méthode de Wilson, comme l'axe 2).
    Wilson reste correct pour les petits effectifs (France) et les parts proches de 0 ou 100 %."""
    if not n or pd.isna(pct):
        return (np.nan, np.nan)
    p, z = pct / 100, 1.96
    centre = (p + z ** 2 / (2 * n)) / (1 + z ** 2 / n)
    demi = z * math.sqrt(p * (1 - p) / n + z ** 2 / (4 * n ** 2)) / (1 + z ** 2 / n)
    return (100 * max(0.0, centre - demi), 100 * min(1.0, centre + demi))


def _avec_ic(table: pd.DataFrame, col_pct: str, col_n: str) -> pd.DataFrame:
    t = table.copy()
    bornes = [ic95(p, n) for p, n in zip(t[col_pct], t[col_n])]
    t["IC bas"] = [b[0] for b in bornes]
    t["IC haut"] = [b[1] for b in bornes]
    return t


def ecart_etabli(a: pd.Series, b: pd.Series) -> bool:
    """Vrai si les intervalles de confiance de deux lignes (colonnes « IC bas », « IC haut ») sont disjoints."""
    return bool(a["IC bas"] > b["IC haut"] or a["IC haut"] < b["IC bas"])


def colonnes_presentes(df: pd.DataFrame, prefixe: str, suffixes) -> dict[str, str]:
    """{suffixe: nom de colonne} pour les colonnes prefixe_suffixe présentes dans le fichier."""
    return {k: f"{prefixe}_{k}" for k in suffixes if f"{prefixe}_{k}" in df.columns}


def effectif_matrice(df: pd.DataFrame, prefixe: str, suffixes) -> int:
    """Nombre de répondants ayant répondu à au moins une ligne d'une question matrice."""
    cols = list(colonnes_presentes(df, prefixe, suffixes).values())
    return int(df[cols].notna().any(axis=1).sum()) if cols else 0


# ================================================================== 1. utilité par tâche
def _utilite_tache(df: pd.DataFrame, k: str, exclure_na: bool) -> pd.Series:
    rep = recoder(df[f"AIImpact_{k}"], UTILITE).dropna()
    return rep[rep != "Non applicable"] if exclure_na else rep


def utilite_par_tache(df: pd.DataFrame, exclure_na: bool = True) -> pd.DataFrame:
    """Répartition des réponses d'utilité pour chaque tâche (format long, une ligne par tâche × modalité).
    exclure_na=True : la base de chaque tâche exclut ceux pour qui la tâche n'est « pas applicable »."""
    lignes = []
    for k, tache in TACHES.items():
        if f"AIImpact_{k}" not in df.columns:
            continue
        rep = _utilite_tache(df, k, exclure_na)
        n = len(rep)
        modalites = [m for m in ORDRE_UTILITE if not (exclure_na and m == "Non applicable")]
        for m in modalites:
            nb = int((rep == m).sum())
            lignes.append({"tâche": tache, "modalité": m, "n": nb, "n_tâche": n,
                           "pct": 100 * nb / n if n else 0.0})
    return pd.DataFrame(lignes, columns=["tâche", "modalité", "n", "n_tâche", "pct"])


def synthese_utilite(df: pd.DataFrame, exclure_na: bool = True) -> pd.DataFrame:
    """Par tâche : % qui jugent l'IA utile ou très utile, % peu ou pas utile, effectif et IC 95 %.
    Triée de la tâche la plus utile à la moins utile."""
    lignes = []
    for k, tache in TACHES.items():
        if f"AIImpact_{k}" not in df.columns:
            continue
        rep = _utilite_tache(df, k, exclure_na)
        n = len(rep)
        lignes.append({"tâche": tache, "n_tâche": n,
                       "% utile": 100 * rep.isin(UTILE).mean() if n else np.nan,
                       "% peu utile": 100 * (rep == "Peu ou pas utile").mean() if n else np.nan})
    t = pd.DataFrame(lignes, columns=["tâche", "n_tâche", "% utile", "% peu utile"])
    return _avec_ic(t, "% utile", "n_tâche").sort_values("% utile", ascending=False).reset_index(drop=True)


# ================================================================== 2. satisfaction par tâche
def satisfaction_par_tache(df: pd.DataFrame) -> pd.DataFrame:
    """Répartition de l'effet de l'IA sur la satisfaction, par tâche (format long)."""
    lignes = []
    for k, tache in TACHES.items():
        if f"AISat_{k}" not in df.columns:
            continue
        rep = recoder(df[f"AISat_{k}"], SATISFACTION).dropna()
        n = len(rep)
        for m in ORDRE_SATISFACTION:
            nb = int((rep == m).sum())
            lignes.append({"tâche": tache, "modalité": m, "n": nb, "n_tâche": n,
                           "pct": 100 * nb / n if n else 0.0})
    return pd.DataFrame(lignes, columns=["tâche", "modalité", "n", "n_tâche", "pct"])


def synthese_satisfaction(df: pd.DataFrame) -> pd.DataFrame:
    """Par tâche : % satisfaction améliorée, % dégradée et solde (améliorée − dégradée, en points)."""
    lignes = []
    for k, tache in TACHES.items():
        if f"AISat_{k}" not in df.columns:
            continue
        rep = recoder(df[f"AISat_{k}"], SATISFACTION).dropna()
        n = len(rep)
        amel = 100 * rep.isin(AMELIOREE).mean() if n else np.nan
        degr = 100 * rep.isin(DEGRADEE).mean() if n else np.nan
        lignes.append({"tâche": tache, "n_tâche": n, "% améliorée": amel, "% dégradée": degr,
                       "solde": amel - degr})
    return pd.DataFrame(lignes, columns=["tâche", "n_tâche", "% améliorée", "% dégradée", "solde"]) \
        .sort_values("solde", ascending=False).reset_index(drop=True)


def utilite_vs_satisfaction(df: pd.DataFrame, exclure_na: bool = True) -> pd.DataFrame:
    """Une ligne par tâche : % utile (axe x) et solde de satisfaction (axe y), pour le nuage de points."""
    u = synthese_utilite(df, exclure_na)[["tâche", "% utile", "n_tâche"]]
    s = synthese_satisfaction(df)[["tâche", "solde", "n_tâche"]]
    return u.merge(s, on="tâche", suffixes=(" utilité", " satisfaction"))


# ================================================================== 3. freins
def erreurs_couteuses(df: pd.DataFrame) -> tuple[pd.DataFrame, int]:
    """Erreurs de l'IA citées comme les plus coûteuses en temps (choix multiples).
    Part = répondants citant l'erreur / répondants ayant répondu à la question.
    Le total dépasse 100 % : un répondant peut citer plusieurs erreurs."""
    n = int(df["Disruption"].notna().sum())
    rep = recoder(eclater(df["Disruption"]), ERREURS).dropna()
    # une même personne ne compte qu'une fois par erreur (deux libellés peuvent tomber dans la même modalité)
    paires = pd.DataFrame({"repondant": rep.index, "erreur": rep.values}).drop_duplicates()
    compte = paires["erreur"].value_counts()
    t = pd.DataFrame({"erreur": compte.index, "n": compte.values})
    t["pct"] = 100 * t["n"] / n if n else 0.0
    t["n_question"] = n  # même base pour toutes les erreurs
    t = _avec_ic(t, "pct", "n_question").drop(columns="n_question")
    return t.sort_values("pct", ascending=False).reset_index(drop=True), n


def evitement(df: pd.DataFrame) -> tuple[pd.DataFrame, int]:
    """Répartition des réponses à AIAvoid (n'évite pas / raison principale d'évitement)."""
    rep = recoder(df["AIAvoid"], EVITEMENT).dropna()
    n = len(rep)
    compte = rep.value_counts().reindex(ORDRE_EVITEMENT, fill_value=0)
    t = pd.DataFrame({"réponse": compte.index, "n": compte.values})
    t["pct"] = 100 * t["n"] / n if n else 0.0
    return t, n


def part_evite(df: pd.DataFrame) -> tuple[float, int]:
    """(% de répondants qui évitent l'IA, pour une raison quelconque ; effectif ayant répondu)."""
    rep = recoder(df["AIAvoid"], EVITEMENT).dropna()
    return (100 * (rep != N_EVITE_PAS).mean() if len(rep) else np.nan), len(rep)


def raisons_evitement(df: pd.DataFrame) -> tuple[pd.DataFrame, int]:
    """Raisons d'évitement, en % de ceux qui évitent l'IA (on retire « N'évite pas l'IA »)."""
    t, _ = evitement(df)
    t = t[t["réponse"] != N_EVITE_PAS].copy()
    n = int(t["n"].sum())
    t["pct"] = 100 * t["n"] / n if n else 0.0
    return t.sort_values("pct", ascending=False).reset_index(drop=True), n


def role_ia(df: pd.DataFrame, sens: str = "facile") -> pd.DataFrame:
    """Pour chaque facteur qui a rendu le travail plus facile (ou plus difficile) :
    part des répondants pour qui l'IA a contribué ou en est la raison principale.
    La question n'est posée que sur le facteur choisi : les effectifs varient fortement d'un facteur à l'autre."""
    prefixe, facteurs = ("JobEaseAI", FACTEURS_FACILE) if sens == "facile" else ("JobDifficultyAI", FACTEURS_DIFFICILE)
    lignes = []
    for k, col in colonnes_presentes(df, prefixe, facteurs).items():
        rep = recoder(df[col], ROLE_IA).dropna()
        n = len(rep)
        if n == 0:
            continue
        lignes.append({"facteur": facteurs[k], "n_facteur": n,
                       "% raison principale": 100 * (rep == "L'IA est la raison principale").mean(),
                       "% a contribué": 100 * (rep == "L'IA a contribué").mean(),
                       "% IA impliquée": 100 * rep.isin(IA_IMPLIQUEE).mean()})
    t = pd.DataFrame(lignes, columns=["facteur", "n_facteur", "% raison principale", "% a contribué", "% IA impliquée"])
    return _avec_ic(t, "% IA impliquée", "n_facteur").sort_values("% IA impliquée", ascending=False) \
        .reset_index(drop=True)


def ia_cause_travail(df: pd.DataFrame) -> dict[str, tuple[float, int]]:
    """% de répondants pour qui l'IA a joué dans ce qui a rendu le travail plus facile / plus difficile
    (tous facteurs confondus : chaque répondant n'a répondu que pour son facteur principal)."""
    res = {}
    for sens, prefixe, facteurs in (("facile", "JobEaseAI", FACTEURS_FACILE),
                                    ("difficile", "JobDifficultyAI", FACTEURS_DIFFICILE)):
        cols = list(colonnes_presentes(df, prefixe, facteurs).values())
        if not cols:
            res[sens] = (np.nan, 0)
            continue
        rep = pd.concat([recoder(df[c], ROLE_IA) for c in cols], axis=1)
        repondu = rep.notna().any(axis=1)
        implique = rep.isin(IA_IMPLIQUEE).any(axis=1)
        n = int(repondu.sum())
        res[sens] = (100 * implique[repondu].mean() if n else np.nan, n)
    return res


# ================================================================== 4. indicateurs par profil
def _indic_utile(k: str):
    def f(df):
        rep = recoder(df[f"AIImpact_{k}"], UTILITE)
        rep = rep.where(rep != "Non applicable")
        return rep.isin(UTILE).astype(float).where(rep.notna())
    return f


def _indic_amelioree(k: str):
    def f(df):
        rep = recoder(df[f"AISat_{k}"], SATISFACTION)
        return rep.isin(AMELIOREE).astype(float).where(rep.notna())
    return f


def _indic_evite(df):
    rep = recoder(df["AIAvoid"], EVITEMENT)
    return (rep != N_EVITE_PAS).astype(float).where(rep.notna())


def _indic_erreur(libelle: str):
    def f(df):
        repondu = df["Disruption"].notna()
        rep = recoder(eclater(df["Disruption"]), ERREURS)
        cite = pd.Series(False, index=df.index)
        cite.loc[rep[rep == libelle].index.unique()] = True
        return cite.astype(float).where(repondu)
    return f


def _construire_indicateurs() -> dict:
    ind = {}
    for k, tache in TACHES.items():
        ind[f"utile_{k}"] = (f"Jugent l'IA utile : {tache.lower()}", _indic_utile(k), f"AIImpact_{k}")
    for k, tache in TACHES.items():
        ind[f"sat_{k}"] = (f"Satisfaction améliorée : {tache.lower()}", _indic_amelioree(k), f"AISat_{k}")
    ind["evite"] = ("Disent éviter l'IA (toutes raisons)", _indic_evite, "AIAvoid")
    for _, libelle in ERREURS[:-1]:
        ind[f"err_{libelle}"] = (f"Citent l'erreur : {libelle.lower()}", _indic_erreur(libelle), "Disruption")
    return ind


# clé -> (libellé affiché, fonction df -> Series 1/0/NaN, colonne brute nécessaire)
INDICATEURS = _construire_indicateurs()


def indicateurs_disponibles(df: pd.DataFrame) -> dict[str, str]:
    """{clé: libellé} des indicateurs dont la colonne existe dans le fichier."""
    return {k: v[0] for k, v in INDICATEURS.items() if v[2] in df.columns}


def valeur_indicateur(df: pd.DataFrame, cle: str) -> tuple[float, int]:
    """(% de « oui » pour l'indicateur, effectif ayant répondu)."""
    x = INDICATEURS[cle][1](df).dropna()
    return (100 * x.mean() if len(x) else np.nan), len(x)


def tranche_experience(df: pd.DataFrame) -> pd.Series:
    """YearsCode -> 4 tranches (0-4, 5-9, 10-19, 20 ans et +). Valeurs non numériques -> NaN."""
    annees = pd.to_numeric(df["YearsCode"], errors="coerce")
    return pd.cut(annees, bins=[-1, 4, 9, 19, 200], labels=ORDRE_EXPERIENCE)


def indicateur_par_groupe(df: pd.DataFrame, cle: str, groupe: pd.Series | str,
                          min_n: int = SEUIL_MIN) -> pd.DataFrame:
    """Part de « oui » de l'indicateur dans chaque groupe (groupes d'au moins min_n répondants), avec IC 95 %.
    `groupe` : nom d'une colonne de df, ou Series alignée sur df (ex. tranche_experience(df))."""
    g = df[groupe] if isinstance(groupe, str) else groupe
    d = pd.DataFrame({"x": INDICATEURS[cle][1](df), "groupe": g}).dropna()
    res = d.groupby("groupe", observed=True)["x"].agg(["size", "mean"]).reset_index()
    res.columns = ["groupe", "n_groupe", "pct"]
    res = res[res["n_groupe"] >= min_n].copy()
    res["groupe"] = res["groupe"].astype(str)
    res["pct"] = 100 * res["pct"]
    return _avec_ic(res, "pct", "n_groupe").sort_values("pct", ascending=False).reset_index(drop=True)


# ================================================================== 5. France / reste du monde
def comparer_france_monde(brut: pd.DataFrame, cles: list[str], colonne_pays: str = "Country",
                          france: str = "France") -> pd.DataFrame:
    """Pour chaque indicateur : % en France, % dans le reste du monde, écart en points,
    et « écart établi » si les IC 95 % ne se chevauchent pas. Calculé sur toutes les données
    (indépendant du filtre de périmètre). Les répondants sans pays sont écartés."""
    fr = brut[brut[colonne_pays] == france]
    rdm = brut[brut[colonne_pays].notna() & (brut[colonne_pays] != france)]
    lignes = []
    for cle in cles:
        pf, nf = valeur_indicateur(fr, cle)
        pm, nm = valeur_indicateur(rdm, cle)
        a = pd.Series(dict(zip(["IC bas", "IC haut"], ic95(pf, nf))))
        b = pd.Series(dict(zip(["IC bas", "IC haut"], ic95(pm, nm))))
        lignes.append({"indicateur": INDICATEURS[cle][0], "% France": pf, "n France": nf,
                       "% reste du monde": pm, "n reste du monde": nm, "écart (pts)": pf - pm,
                       "IC France bas": a["IC bas"], "IC France haut": a["IC haut"],
                       "IC monde bas": b["IC bas"], "IC monde haut": b["IC haut"],
                       "écart établi": (nf > 0 and nm > 0) and ecart_etabli(a, b)})
    return pd.DataFrame(lignes)


# ================================================================== contrôle du recodage
def controle_recodage(df: pd.DataFrame) -> pd.DataFrame:
    """Pour chaque question : réponses non vides, réponses non reconnues. Affiché dans la section Méthode."""
    lignes = []

    def ajouter(nom, serie, regles, multi=False):
        total = len(eclater(serie)) if multi else int(serie.notna().sum())
        inconnues = non_reconnus(serie, regles, multi)
        lignes.append({"question": nom, "réponses": total, "non reconnues": int(inconnues.sum()),
                       "exemples non reconnus": "; ".join(inconnues.index[:3])})

    for k in TACHES:
        if f"AIImpact_{k}" in df.columns:
            ajouter(f"AIImpact_{k}", df[f"AIImpact_{k}"], UTILITE)
        if f"AISat_{k}" in df.columns:
            ajouter(f"AISat_{k}", df[f"AISat_{k}"], SATISFACTION)
    if "AIAvoid" in df.columns:
        ajouter("AIAvoid", df["AIAvoid"], EVITEMENT)
    if "Disruption" in df.columns:
        ajouter("Disruption (choix)", df["Disruption"], ERREURS, multi=True)
    for prefixe, facteurs in (("JobEaseAI", FACTEURS_FACILE), ("JobDifficultyAI", FACTEURS_DIFFICILE)):
        for col in colonnes_presentes(df, prefixe, facteurs).values():
            ajouter(col, df[col], ROLE_IA)
    return pd.DataFrame(lignes, columns=["question", "réponses", "non reconnues", "exemples non reconnus"])


# ================================================================== 6. « Et vous ? » : un profil face aux autres
def comparer_profil(df: pd.DataFrame, masque: pd.Series, cles: list[str]) -> pd.DataFrame:
    """Pour chaque indicateur : % dans le profil choisi (masque vrai), % chez tous les autres répondants,
    écart en points et « écart établi » (IC 95 % disjoints). Les deux groupes sont disjoints."""
    masque = masque.fillna(False).astype(bool)
    profil, autres = df[masque], df[~masque]
    lignes = []
    for cle in cles:
        pp, npf = valeur_indicateur(profil, cle)
        pa, na = valeur_indicateur(autres, cle)
        bp, ba = ic95(pp, npf), ic95(pa, na)
        etabli = bool(npf >= SEUIL_MIN and na > 0 and (bp[0] > ba[1] or bp[1] < ba[0]))
        lignes.append({"indicateur": INDICATEURS[cle][0], "cle": cle, "% profil": pp, "n profil": npf,
                       "% autres": pa, "n autres": na, "écart (pts)": pp - pa, "écart établi": etabli})
    return pd.DataFrame(lignes, columns=["indicateur", "cle", "% profil", "n profil", "% autres", "n autres",
                                         "écart (pts)", "écart établi"])
