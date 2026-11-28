import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src" / "axes"))
import axe_3  # noqa: E402


@pytest.mark.parametrize("brut,attendu", [
    ("I trust it for many tasks, including important work decisions", "Très confiant"),
    ("I trust it for low-risk work tasks only", "Confiance limitée"),
    ("I do not trust it for most work tasks", "Plutôt méfiant"),
])
def test_recodage_confiance(brut, attendu):
    assert axe_3.recoder(pd.Series([brut]), "AITrust").iloc[0] == attendu


def test_reponse_inconnue_devient_manquante():
    assert pd.isna(axe_3.recoder(pd.Series(["Autre chose"]), "AITrust").iloc[0])


def test_distribution_somme_100_et_effectif():
    df = pd.DataFrame({"AITrust": ["I trust it for low-risk work tasks only"] * 2
                       + ["I do not trust it for most work tasks"] + [None]})
    table, n = axe_3.distribution(df, "AITrust")
    assert n == 3
    assert table["pct"].sum() == pytest.approx(100)


def test_part_confiance():
    df = pd.DataFrame({"AITrust": ["I trust it for many tasks, including important work decisions",
                                   "I do not trust it for most work tasks",
                                   "Not sure / I do not use AI tools", None]})
    conf, mefi, n = axe_3.part_confiance(df)
    assert n == 3
    assert conf == pytest.approx(100 / 3)
    assert mefi == pytest.approx(100 / 3)


def test_solde_ignore_petits_groupes():
    df = pd.DataFrame({"AITrust": ["I trust it for many tasks, including important work decisions"] * 30
                       + ["I do not trust it for most work tasks"] * 5,
                       "RemoteWork": ["Remote"] * 30 + ["In-person"] * 5})
    s = axe_3.solde_par_groupe(df, "RemoteWork", min_n=30)
    assert list(s["groupe"]) == ["Remote"]
    assert s["solde"].iloc[0] == pytest.approx(100)
