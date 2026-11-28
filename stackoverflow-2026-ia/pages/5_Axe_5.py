import sys, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import streamlit as st
import plotly.express as px
from src import data, population
from src.axes import axe_5
from ui_style import appliquer, hero

st.set_page_config(page_title="Axe 5 - Profil", layout="wide")
appliquer()
hero("Axe 5", "Profil des répondants",
     "Qui répond à l'enquête : âge, études, statut, rôle et taille d'entreprise.")

@st.cache_data
def charger():
    return data.charger_reponses(2026)

df = charger()
france = st.sidebar.toggle("France seulement", value=False)
if france:
    df = population.filtrer_france(df)
st.sidebar.caption(f"Répondants : {len(df):,}".replace(",", " "))

part_j, n_age = axe_5.part_jeunes(df)
part_s = axe_5.part_salaries(df)
med = axe_5.annees_pratique_mediane(df)

c1, c2, c3 = st.columns(3)
c1.metric("Part 18-34 ans", f"{part_j:.1f} %" if n_age else "n.d.")
c2.metric("Part salariés", f"{part_s:.1f} %" if part_s == part_s else "n.d.")
c3.metric("Années de pratique (médiane)", f"{med:.0f}" if med == med else "n.d.")

onglet_age, onglet_etudes, onglet_role = st.tabs(["Âge", "Études et statut", "Rôle et entreprise"])

with onglet_age:
    table, n = axe_5.distribution(df, "Age")
    table = table.set_index("Age").reindex([o for o in axe_5.ORDRE_AGE if o in table["Age"].values]).reset_index()
    fig = px.bar(table, x="Age", y="Part (%)", text="Part (%)", color_discrete_sequence=["#6841B8"])
    fig.update_layout(template="plotly_white", xaxis_title=None)
    st.plotly_chart(fig, use_container_width=True)
    st.caption(f"Base : {n:,} répondants ayant indiqué leur âge.".replace(",", " "))

with onglet_etudes:
    col_a, col_b = st.columns(2)
    for col, colonne in ((col_a, "Education"), (col_b, "Employment")):
        table, n = axe_5.distribution(df, colonne)
        fig = px.bar(table.head(8).iloc[::-1], x="Part (%)", y=colonne, orientation="h",
                     text="Part (%)", color_discrete_sequence=["#6841B8"])
        fig.update_layout(template="plotly_white", yaxis_title=None)
        col.plotly_chart(fig, use_container_width=True)
        col.caption(f"Base : {n:,} répondants.".replace(",", " "))

with onglet_role:
    col_a, col_b = st.columns(2)
    for col, colonne in ((col_a, "Role"), (col_b, "OrgSize")):
        table, n = axe_5.distribution(df, colonne)
        fig = px.bar(table.head(8).iloc[::-1], x="Part (%)", y=colonne, orientation="h",
                     text="Part (%)", color_discrete_sequence=["#6841B8"])
        fig.update_layout(template="plotly_white", yaxis_title=None)
        col.plotly_chart(fig, use_container_width=True)
        col.caption(f"Base : {n:,} répondants.".replace(",", " "))

with st.expander("Méthode, population et limites"):
    st.markdown(
        "- Les parts sont calculées sur les répondants ayant répondu à chaque question.\n"
        "- « Employment » peut contenir plusieurs réponses : une même personne peut apparaître dans plusieurs catégories.\n"
        "- Les années de pratique non numériques (ex. « Less than 1 year ») sont exclues de la médiane.\n"
        "- Les libellés sont ceux du CSV, sans regroupement."
    )
