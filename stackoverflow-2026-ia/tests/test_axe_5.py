import sys, pathlib
import pandas as pd
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "src" / "axes"))
import axe_5

def df_test():
    return pd.DataFrame({
        "Age": ["18-24 years old", "25-34 years old", "45-54 years old", "Prefer not to say", None],
        "Employment": ["Employed;Student", "Student", "Employed", None, None],
        "YearsCode": ["5", "10.0", "Less than 1 year", None, "20"],
        "Education": [None] * 5, "Role": [None] * 5, "OrgSize": [None] * 5,
    })

def test_part_jeunes():
    part, n = axe_5.part_jeunes(df_test())
    assert n == 3
    assert round(part, 1) == 66.7

def test_part_salaries():
    assert round(axe_5.part_salaries(df_test()), 1) == 66.7

def test_mediane_ignore_non_numerique():
    assert axe_5.annees_pratique_mediane(df_test()) == 10.0

def test_distribution_multi_part_sur_repondants():
    table, n = axe_5.distribution(df_test(), "Employment")
    assert n == 3
    assert table.loc[table["Employment"] == "Employed", "Part (%)"].iloc[0] == 66.7
