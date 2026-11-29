"""Tests de l'axe 4 (utilité perçue et freins) sur de petites données fictives.
Les libellés anglais sont ceux de l'enquête 2026 (restitution officielle de Stack Overflow)."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src" / "axes"))
import axe_4  # noqa: E402

TU, U, PU, SA, NA = ("Very useful", "Useful", "More impractical than useful, not useful",
                     "No strong opinion", "Not applicable")


# ------------------------------------------------------------ recodage
@pytest.mark.parametrize("brut,attendu", [
    (TU, "Très utile"), (U, "Utile"), (PU, "Peu ou pas utile"), (SA, "Sans avis"), (NA, "Non applicable"),
])
def test_recodage_utilite(brut, attendu):
    # piège : « More impractical than useful, not useful » contient « useful »
    assert axe_4.recoder(pd.Series([brut]), axe_4.UTILITE).iloc[0] == attendu


@pytest.mark.parametrize("brut,attendu", [
    ("Yes, AI or AI agents contributed, but were not the main reason", "L'IA a contribué"),
    ("Yes, AI or AI agents were the main reason", "L'IA est la raison principale"),
    ("No, AI or AI agents were not a reason", "L'IA n'y est pour rien"),
    ("I’m not sure", "Ne sait pas"),
])
def test_recodage_role_ia(brut, attendu):
    # piège : « contributed, but were not the main reason » contient « main reason »
    assert axe_4.recoder(pd.Series([brut]), axe_4.ROLE_IA).iloc[0] == attendu


def test_recodage_evitement():
    s = pd.Series(["I do not avoid using AI at work or school",
                   "Concern over losing job skills or training an AI to replace you",
                   "Issues with privacy or security", "Environmental concerns", None])
    assert list(axe_4.recoder(s, axe_4.EVITEMENT)[:4]) == [
        "N'évite pas l'IA", "Peur de perdre ses compétences ou d'être remplacé",
        "Confidentialité ou sécurité", "Raisons environnementales"]


def test_reponse_inconnue_signalee():
    s = pd.Series(["Very useful", "Totalement inattendu", None])
    assert pd.isna(axe_4.recoder(s, axe_4.UTILITE).iloc[1])
    assert axe_4.non_reconnus(s, axe_4.UTILITE).to_dict() == {"Totalement inattendu": 1}


# ------------------------------------------------------------ utilité
def df_utilite():
    return pd.DataFrame({"AIImpact_2": [TU, U, PU, NA, None],
                         "AIImpact_7": [PU, PU, U, SA, NA]})


def test_synthese_utilite_exclut_non_applicable():
    s = axe_4.synthese_utilite(df_utilite(), exclure_na=True).set_index("tâche")
    assert s.loc["Implémentation", "n_tâche"] == 3          # NA et vide exclus
    assert s.loc["Implémentation", "% utile"] == pytest.approx(200 / 3)
    assert s.loc["Communication", "% utile"] == pytest.approx(25)
    assert s.index[0] == "Implémentation"                   # triée de la plus utile à la moins utile


def test_synthese_utilite_garde_non_applicable():
    s = axe_4.synthese_utilite(df_utilite(), exclure_na=False).set_index("tâche")
    assert s.loc["Implémentation", "n_tâche"] == 4
    assert s.loc["Implémentation", "% utile"] == pytest.approx(50)


def test_repartition_utilite_somme_100():
    t = axe_4.utilite_par_tache(df_utilite())
    assert t.groupby("tâche")["pct"].sum().tolist() == pytest.approx([100, 100])
    assert "Non applicable" not in set(t["modalité"])


# ------------------------------------------------------------ satisfaction
def test_solde_satisfaction():
    df = pd.DataFrame({"AISat_1": ["Greatly improved", "Somewhat improved", "No change", "Greatly decreased"]})
    s = axe_4.synthese_satisfaction(df).iloc[0]
    assert s["% améliorée"] == 50 and s["% dégradée"] == 25 and s["solde"] == 25


# ------------------------------------------------------------ freins
def test_erreurs_couteuses_choix_multiples():
    df = pd.DataFrame({"Disruption": ["Plausible but wrong code;Missing context",
                                      "Plausible but wrong code", None, "Outdated APIs"]})
    t, n = axe_4.erreurs_couteuses(df)
    t = t.set_index("erreur")
    assert n == 3                                            # répondants ayant répondu
    assert t.loc["Code plausible mais faux", "pct"] == pytest.approx(200 / 3)
    assert t["pct"].sum() > 100                              # choix multiples


def test_part_evite_et_raisons():
    df = pd.DataFrame({"AIAvoid": ["I do not avoid using AI at work or school"] * 2
                       + ["Moral or ethical concerns", "Environmental concerns", None]})
    pct, n = axe_4.part_evite(df)
    assert n == 4 and pct == 50
    r, n_evite = axe_4.raisons_evitement(df)
    assert n_evite == 2
    assert r["pct"].sum() == pytest.approx(100)


def test_role_ia_et_cause_travail():
    df = pd.DataFrame({
        "JobEaseAI_2": ["Yes, AI or AI agents were the main reason",
                        "Yes, AI or AI agents contributed, but were not the main reason", None, None],
        "JobEaseAI_5": [None, None, "No, AI or AI agents were not a reason", None],
    })
    t = axe_4.role_ia(df, "facile").set_index("facteur")
    assert t.loc["Accès aux bons outils", "% IA impliquée"] == 100
    assert t.loc["Soutien des collègues ou managers", "% IA impliquée"] == 0
    pct, n = axe_4.ia_cause_travail(df)["facile"]
    assert n == 3 and pct == pytest.approx(200 / 3)


# ------------------------------------------------------------ profils et comparaison
def test_indicateur_par_groupe_masque_petits_groupes():
    df = pd.DataFrame({"AIImpact_2": [U] * 30 + [PU] * 10 + [U] * 5,
                       "Age": ["25-34 years old"] * 40 + ["65 years or older"] * 5})
    t = axe_4.indicateur_par_groupe(df, "utile_2", "Age", min_n=30)
    assert list(t["groupe"]) == ["25-34 years old"]
    assert t.loc[0, "pct"] == 75
    assert t.loc[0, "IC bas"] < 75 < t.loc[0, "IC haut"]


def test_indicateur_erreur_par_repondant():
    df = pd.DataFrame({"Disruption": ["Missing context;Outdated APIs", "Outdated APIs", None]})
    x = axe_4.INDICATEURS["err_Contexte manquant"][1](df)
    assert x.iloc[0] == 1 and x.iloc[1] == 0 and np.isnan(x.iloc[2])


def test_comparer_france_monde():
    df = pd.DataFrame({"AIImpact_2": [U] * 100 + [PU] * 100 + [U] * 20,
                       "Country": ["France"] * 100 + ["Germany"] * 100 + [None] * 20})
    c = axe_4.comparer_france_monde(df, ["utile_2"]).iloc[0]
    assert c["% France"] == 100 and c["% reste du monde"] == 0
    assert c["n reste du monde"] == 100                      # sans pays : écartés
    assert c["écart établi"]


def test_ic95_wilson():
    bas, haut = axe_4.ic95(50.0, 100)
    assert bas == pytest.approx(40.4, abs=0.1) and haut == pytest.approx(59.6, abs=0.1)
    assert all(np.isnan(axe_4.ic95(50.0, 0)))


def test_tranche_experience():
    t = axe_4.tranche_experience(pd.DataFrame({"YearsCode": ["3", "12", "40", "beaucoup"]}))
    assert list(t[:3]) == ["Débutant (0-4 ans)", "Confirmé (10-19 ans)", "Expérimenté (20 ans et +)"]
    assert pd.isna(t.iloc[3])


def test_controle_recodage_rien_perdu():
    df = pd.DataFrame({"AIImpact_1": [TU, "???"], "AIAvoid": ["Moral or ethical concerns", None]})
    c = axe_4.controle_recodage(df).set_index("question")
    assert c.loc["AIImpact_1", "non reconnues"] == 1
    assert c.loc["AIAvoid", "non reconnues"] == 0


def test_comparer_profil_groupes_disjoints():
    df = pd.DataFrame({"AIImpact_2": [U] * 40 + [PU] * 40, "Age": ["A"] * 40 + ["B"] * 40})
    c = axe_4.comparer_profil(df, df["Age"] == "A", ["utile_2"]).iloc[0]
    assert c["% profil"] == 100 and c["% autres"] == 0
    assert c["n profil"] == 40 and c["n autres"] == 40
    assert c["écart établi"]


def test_comparer_profil_petit_groupe_jamais_etabli():
    df = pd.DataFrame({"AIImpact_2": [U] * 10 + [PU] * 100, "Age": ["A"] * 10 + ["B"] * 100})
    c = axe_4.comparer_profil(df, df["Age"] == "A", ["utile_2"]).iloc[0]
    assert not c["écart établi"]  # moins de 30 répondants dans le profil
