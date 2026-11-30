import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src" / "axes"))
import axe_2  # noqa: E402


def test_eclater_multichoix():
    s = pd.Series(["A;B", None, "B"])
    assert sorted(axe_2.eclater(s).tolist()) == ["A", "B", "B"]


def test_parts_multichoix_base_et_exclusion_other():
    df = pd.DataFrame({"col": ["A;B", "A", "Other, please specify", None]})
    table, n = axe_2.parts_multichoix(df, "col")
    assert n == 3
    assert table.set_index("outil").loc["A", "pct"] == pytest.approx(200 / 3)
    assert "Other, please specify" not in table["outil"].values


def test_frequence_somme_100_par_type():
    df = pd.DataFrame({"AIFreq_1": ["Daily", "Weekly", "Daily", None],
                       "AIFreq_2": ["Monthly or Infrequent", None, None, None]})
    freq = axe_2.frequence_par_type(df)
    for _, groupe in freq.groupby("type"):
        assert groupe["pct"].sum() == pytest.approx(100)
    assert axe_2.part_quotidienne(df)[0] == pytest.approx(200 / 3)


def test_fidelite():
    df = pd.DataFrame({"u": ["A"] * 40 + ["B"] * 10, "adm": ["A"] * 10 + [None] * 40})
    fid = axe_2.fidelite(df, "u", "adm", min_n=30)
    assert fid["outil"].tolist() == ["A"]          # B a moins de 30 utilisateurs
    assert fid["% fidélité"].iloc[0] == pytest.approx(25)
    assert fid["IC bas"].iloc[0] < 25 < fid["IC haut"].iloc[0]


def test_nettoyage_nb_outils():
    s = pd.Series(["2", "1e15", "-1", "2.5", None, "31", "30"])
    propre = axe_2.nettoyer_nb_outils(s)
    assert propre.dropna().tolist() == [2.0, 30.0]


def test_distribution_nb_outils():
    df = pd.DataFrame({"AIToolCount": [1, 2, 2, 7, 1e15]})
    table, n, med = axe_2.distribution_nb_outils(df)
    assert n == 4 and med == 2
    assert table.set_index("classe").loc["5 et +", "n"] == 1


@pytest.mark.parametrize("brut,attendu", [
    ("No", "Pas de changement"),
    ("Yes — better output quality", "Meilleure qualité des réponses"),
    ("Yes — lower cost", "Coût plus faible"),
    ("Yes — something new", "Autre raison"),
])
def test_recoder_changement(brut, attendu):
    assert axe_2.recoder_changement(brut) == attendu


def test_changement_outil():
    df = pd.DataFrame({"AIToolSwitch": ["No", "Yes — lower cost", "Yes — lower cost", None]})
    pct, n, raisons = axe_2.changement_outil(df)
    assert n == 3 and pct == pytest.approx(200 / 3)
    assert raisons["pct"].sum() == pytest.approx(100)


def test_ic95_bornes():
    bas, haut = axe_2.ic95(50, 100)
    assert 40 < bas < 50 < haut < 60
    assert np.isnan(axe_2.ic95(50, 0)[0])


def test_ecart_etabli():
    fr = pd.DataFrame({"c": ["M"] * 300 + ["X"] * 700})
    rdm = pd.DataFrame({"c": ["M"] * 100 + ["X"] * 900})
    ec = axe_2.ecarts_etablis(axe_2.comparer_zones(fr, rdm, "c", ["M"]))
    assert ec["écart (pts)"].iloc[0] == pytest.approx(20)
    assert bool(ec["écart établi"].iloc[0])


@pytest.mark.parametrize("role,famille", [
    ("Developer, back-end", "Développeurs"),
    ("Data scientist", "Données et IA"),
    ("DevOps engineer or professional", "Infra, ops et sécurité"),
    ("Engineering manager", "Architectes et managers"),
    ("Student", "Étudiants et recherche"),
    ("Retired", "Autres rôles"),
])
def test_famille_role(role, famille):
    assert axe_2.famille_role(role) == famille


def test_outils_par_role():
    df = pd.DataFrame({
        "Role": ["Developer, mobile"] * 40 + ["Data scientist"] * 40 + ["Student"] * 5,
        "AICodeAgentHaveWorkedWith": ["A;B"] * 20 + ["A"] * 20 + ["B"] * 40 + ["A"] * 5,
    })
    tab, tailles = axe_2.outils_par_role(df, top=2, min_n=30)
    assert list(tab.index) == ["Développeurs", "Données et IA"]   # Étudiants : moins de 30
    assert tab.loc["Développeurs", "A"] == pytest.approx(100)
    assert tab.loc["Développeurs", "B"] == pytest.approx(50)
    assert tab.loc["Données et IA", "A"] == pytest.approx(0)
    assert tailles["Développeurs"] == 40


def test_quotidien_par_experience():
    df = pd.DataFrame({"YearsCode": [2] * 10 + [30] * 20 + [7] * 3,
                       "AIFreq_1": ["Daily"] * 5 + ["Weekly"] * 5 + ["Daily"] * 20 + ["Daily"] * 3})
    res = axe_2.quotidien_par_experience(df).set_index("tranche")
    assert res.loc["Débutant (0-4 ans)", "pct"] == pytest.approx(50)
    assert res.loc["Expérimenté (20 ans et +)", "pct"] == pytest.approx(100)
    assert "Intermédiaire (5-9 ans)" not in res.index              # moins de 10 répondants
