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


def test_repartition_par_groupe_lignes_a_100():
    df = pd.DataFrame({
        "AITrust": ["Yes, including important tasks", "I do not trust it"] * 20 + ["Not sure"] * 5,
        "Age": ["A"] * 40 + ["B"] * 5,
    })
    tab, tailles = axe_3.repartition_par_groupe(df, "Age")
    assert list(tab.index) == ["A"] and tailles["A"] == 40
    assert round(tab.loc["A"].sum(), 6) == 100


def test_repartition_croisee_ordre_et_seuil():
    df = pd.DataFrame({"Age": ["X"] * 30 + ["Y"] * 3, "Tranche": ["b", "a"] * 15 + ["a"] * 3})
    tab, tailles = axe_5.repartition_croisee(df, "Age", "Tranche", ordre_colonnes=["a", "b"])
    assert list(tab.columns) == ["a", "b"] and list(tab.index) == ["X"]
    assert tab.loc["X", "a"] == 50


def test_part_par_groupe_et_seuil():
    df = pd.DataFrame({"AITrust": ["Yes, including important tasks"] * 10 + ["I do not trust it"] * 30 + ["Not sure"] * 5,
                       "Age": ["A"] * 40 + ["B"] * 5})
    res = axe_3.part_par_groupe(df, "AITrust", axe_3.CONFIANCE, "Age")
    assert list(res["groupe"]) == ["A"] and res.loc[0, "pct"] == 25.0
    assert res.loc[0, "IC bas"] < 25 < res.loc[0, "IC haut"]


def test_comparer_zones_axe3():
    monde = pd.DataFrame({"AITrust": ["Yes, including important tasks"] * 500 + ["I do not trust it"] * 500})
    france = pd.DataFrame({"AITrust": ["Yes, including important tasks"] * 100 + ["I do not trust it"] * 400})
    res = axe_3.comparer_zones(monde, france, {"Confiance": ("AITrust", axe_3.CONFIANCE)})
    assert res.loc[0, "pct A"] == 50 and res.loc[0, "pct B"] == 20 and res.loc[0, "écart établi"]


def test_controle_recodage_signale_les_inconnues():
    df = pd.DataFrame({"AITrust": ["I do not trust it", "réponse inconnue"]})
    res = axe_3.controle_recodage(df)
    ligne = res[res["question"] == "AITrust"].iloc[0]
    assert ligne["réponses"] == 2 and ligne["non reconnues"] == 1


def test_outils_par_groupe():
    df = pd.DataFrame({
        "AISelect": ["General-purpose AI chat tools;AI coding assistants or coding agents"] * 20
                    + ["I don’t use AI tools"] * 20 + [None] * 5,
        "Age": ["A"] * 45,
    })
    tab, tailles = axe_5.outils_par_groupe(df, "Age")
    assert tailles["A"] == 40
    assert tab.loc["A", "Au moins un outil d'IA"] == 50 and tab.loc["A", "Assistants de code"] == 50
    assert tab.loc["A", "Outils internes"] == 0


def test_comparer_zones_axe5():
    base = {"Age": ["25-34 years old"] * 100, "Employment": ["Employed"] * 100, "YearsCode": ["3"] * 100}
    monde = pd.DataFrame({**base, "AISelect": ["General-purpose AI chat tools"] * 100})
    france = pd.DataFrame({**base, "AISelect": ["I don’t use AI tools"] * 100})
    res = axe_5.comparer_zones(monde, france).set_index("indicateur")
    assert res.loc["Au moins un outil d'IA", "pct A"] == 100 and res.loc["Au moins un outil d'IA", "pct B"] == 0
    assert res.loc["Au moins un outil d'IA", "écart établi"]
    assert not res.loc["18-34 ans", "écart établi"]
