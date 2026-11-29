"""Tests des fonctions ajoutées aux axes 3 et 5 : intervalles de confiance, parts, croisements."""
import pathlib
import sys

import pandas as pd

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "src" / "axes"))
import axe_3  # noqa: E402
import axe_5  # noqa: E402


def test_intervalle_encadre_la_part():
    bas, haut = axe_3.intervalle(25.0, 400)
    assert bas < 25.0 < haut
    assert round(haut - bas, 1) == 8.5  # 2 × 1,96 × racine(0,25 × 0,75 / 400) × 100


def test_intervalle_effectif_nul():
    bas, haut = axe_3.intervalle(25.0, 0)
    assert bas != bas and haut != haut  # NaN


def test_ecart_etabli():
    haut = pd.Series({"IC bas": 30.0, "IC haut": 40.0})
    bas = pd.Series({"IC bas": 10.0, "IC haut": 20.0})
    assert axe_3.ecart_etabli(haut, bas)
    assert not axe_3.ecart_etabli(pd.Series({"IC bas": 15.0}), bas)


def test_recodage_apostrophe_typographique():
    serie = pd.Series(["I don’t use AI for complex tasks", "I don't know"])
    assert list(axe_3.recoder(serie, "AIComplex")) == ["Pas d'usage / ne sait pas"] * 2


def test_part_modalites():
    df = pd.DataFrame({"AITrust": ["Yes, including important tasks", "I do not trust it", None]})
    part, n = axe_3.part_modalites(df, "AITrust", axe_3.CONFIANCE)
    assert n == 2 and part == 50.0


def test_utilise_ia_apostrophe_typographique():
    df = pd.DataFrame({"AISelect": ["I don’t use AI tools", "General-purpose AI chat tools", None]})
    part, n = axe_5.part_utilisateurs_ia(df)
    assert n == 2 and part == 50.0


def test_croisement_ia_masque_petits_groupes():
    df = pd.DataFrame({
        "Role": ["A"] * 40 + ["B"] * 10,
        "AISelect": ["General-purpose AI chat tools"] * 30 + ["I don’t use AI tools"] * 20,
    })
    cr = axe_5.croisement_ia(df, "Role")
    assert list(cr["Groupe"]) == ["A"]  # B n'a que 10 répondants
    assert cr.loc[0, "Part utilisateurs IA (%)"] == 75.0


def test_tranches_experience():
    df = pd.DataFrame({"YearsCode": ["0", "4", "5", "19", "20", "Less than 1 year"]})
    t = axe_5.tranche_experience(df)
    assert list(t[:5]) == ["Débutant (0-4 ans)", "Débutant (0-4 ans)", "Intermédiaire (5-9 ans)",
                           "Confirmé (10-19 ans)", "Expérimenté (20 ans et +)"]
    assert pd.isna(t.iloc[5])  # valeur non numérique exclue
