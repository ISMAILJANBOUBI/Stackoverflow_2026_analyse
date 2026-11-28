import sys, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import streamlit as st
import plotly.express as px
import pandas as pd
from src import data, population
from src.axes import axe_5
from ui_style import appliquer, hero

st.set_page_config(page_title="Axe 5 - Profil", layout="wide")
appliquer()
hero("Axe 5", "Profil des développeurs",
     "Qui sont les répondants, quelle est leur expérience, et comment leur profil se relie-t-il à l'usage de l'IA ?")

VIOLET, VIOLET_2, VERT, ORANGE = "#6841B8", "#8D6DE0", "#3FAF7F", "#E8925A"


def kpi(couleur, valeur, libelle):
    st.markdown(
        f"""<div style="background:#fff;border-radius:16px;padding:18px 20px;box-shadow:0 2px 10px rgba(43,23,87,.08);display:flex;gap:14px;align-items:center;">
        <div style="width:44px;height:44px;min-width:44px;border-radius:50%;background:{couleur};display:flex;align-items:center;justify-content:center;color:#fff;font-size:18px;">●</div>
        <div><div style="font-size:26px;font-weight:700;color:#2B1757;">{valeur}</div>
        <div style="font-size:13px;color:#5b5470;">{libelle}</div></div></div>""",
        unsafe_allow_html=True)


def barres(table, colonne, n=8):
    t = table.head(n).iloc[::-1]
    fig = px.bar(t, x="Part (%)", y=colonne, orientation="h", text="Part (%)",
                 color_discrete_sequence=[VIOLET])
    fig.update_traces(texttemplate="%{text} %", textposition="outside")
    fig.update_layout(template="plotly_white", yaxis_title=None, xaxis_title="% des répondants",
                      height=max(260, 40 * len(t) + 80), margin=dict(l=10, r=20, t=10, b=10))
    return fig


def fmt(n):
    return f"{n:,}".replace(",", " ")


@st.cache_data
def charger():
    return data.charger_reponses(2026)


df = charger()
france = st.sidebar.toggle("France seulement", value=False)
if france:
    df = population.filtrer_france(df)
st.sidebar.caption(f"Répondants : {fmt(len(df))}")
zone = "France" if france else "Monde"
st.caption(f"Zone : {zone} · Enquête 2026 · Répondants volontaires : résultats non représentatifs de l'ensemble des développeurs.")

part_j, n_age = axe_5.part_jeunes(df)
part_s = axe_5.part_salaries(df)
med = axe_5.annees_pratique_mediane(df)
ia = axe_5.utilise_ia(df).dropna().astype(float)
part_ia = ia.mean() * 100 if len(ia) else float("nan")
age_t, _ = axe_5.distribution(df, "Age")
exp_t, n_exp = axe_5.repartition_experience(df)
df2 = df.assign(Tranche=axe_5.tranche_experience(df))

k1, k2, k3, k4 = st.columns(4)
with k1: kpi(VIOLET, fmt(len(df)), "Répondants dans le périmètre")
with k2: kpi(VIOLET_2, f"{part_j:.1f} %" if n_age else "n.d.", "Âgés de 18 à 34 ans")
with k3: kpi(VERT, f"{part_s:.1f} %" if part_s == part_s else "n.d.", "Salariés (statut « Employed »)")
with k4: kpi(ORANGE, f"{part_ia:.1f} %" if len(ia) else "n.d.", f"Utilisent un outil d'IA (base : {fmt(len(ia))})")

k5, k6 = st.columns(2)
with k5: kpi(VIOLET, f"{med:.0f} ans" if med == med else "n.d.", "Médiane des années de pratique du code")
with k6: kpi(VERT, age_t.iloc[0]["Age"] if len(age_t) else "n.d.", "Tranche d'âge la plus représentée")

t1, t2, t3, t4 = st.tabs(["Qui sont-ils", "Expérience", "Profils et IA", "À retenir"])

with t1:
    ordre = [o for o in axe_5.ORDRE_AGE if o in age_t["Age"].values]
    fig = px.bar(age_t.set_index("Age").reindex(ordre).reset_index(),
                 x="Age", y="Part (%)", text="Part (%)", color_discrete_sequence=[VIOLET])
    fig.update_traces(texttemplate="%{text} %", textposition="outside")
    fig.update_layout(template="plotly_white", xaxis_title=None, yaxis_title="% des répondants", height=340)
    st.plotly_chart(fig, use_container_width=True)
    c1, c2 = st.columns(2)
    for col, colonne in ((c1, "Employment"), (c2, "Education")):
        table, n = axe_5.distribution(df, colonne)
        col.markdown(f"**{axe_5.LIBELLES[colonne]}**")
        col.plotly_chart(barres(table, colonne), use_container_width=True)
        col.caption(f"Base : {fmt(n)} répondants.")
    c3, c4 = st.columns(2)
    for col, colonne in ((c3, "Role"), (c4, "OrgSize")):
        table, n = axe_5.distribution(df, colonne)
        col.markdown(f"**{axe_5.LIBELLES[colonne]}**")
        col.plotly_chart(barres(table, colonne, n=10), use_container_width=True)
        col.caption(f"Base : {fmt(n)} répondants.")

with t2:
    c1, c2 = st.columns(2)
    with c1:
        st.markdown("**Tranches d'expérience en programmation**")
        st.plotly_chart(barres(exp_t, "Tranche", n=4), use_container_width=True)
        st.caption(f"Base : {fmt(n_exp)} répondants ayant indiqué YearsCode.")
    with c2:
        st.markdown("**Distribution détaillée**")
        annees = pd.to_numeric(df["YearsCode"], errors="coerce").dropna().clip(upper=50)
        fig = px.histogram(annees, nbins=50, color_discrete_sequence=[VIOLET_2])
        fig.update_layout(template="plotly_white", xaxis_title="Années de pratique (plafonnées à 50)",
                          yaxis_title="Répondants", showlegend=False, height=340)
        st.plotly_chart(fig, use_container_width=True)

with t3:
    st.markdown("**Part des utilisateurs d'outils d'IA selon le profil**")
    st.caption("Associations observées, pas des causes. Seuls les groupes d'au moins 30 répondants sont affichés.")
    c1, c2 = st.columns(2)
    for col, colonne, titre in ((c1, "Tranche", "Expérience"), (c2, "Role", "Rôle")):
        cr = axe_5.croisement_ia(df2, colonne)
        col.markdown(f"**{titre}**")
        if len(cr):
            fig = px.bar(cr.iloc[::-1], x="Part utilisateurs IA (%)", y="Groupe", orientation="h",
                         text="Part utilisateurs IA (%)", color_discrete_sequence=[VIOLET])
            fig.update_traces(texttemplate="%{text} %", textposition="outside")
            fig.update_layout(template="plotly_white", yaxis_title=None, height=max(260, 40 * len(cr) + 80),
                              margin=dict(l=10, r=20, t=10, b=10))
            col.plotly_chart(fig, use_container_width=True)
            col.caption("Effectifs : " + " · ".join(f"{g} : {e}" for g, e in zip(cr["Groupe"], cr["Effectif"])))
        else:
            col.info("Effectifs insuffisants pour ce croisement.")

with t4:
    st.markdown("**Enseignements calculés à partir des données**")
    if len(age_t):
        st.markdown(f"- La tranche d'âge la plus représentée est « {age_t.iloc[0]['Age']} » "
                    f"({age_t.iloc[0]['Part (%)']} % des répondants ayant indiqué leur âge).")
    if len(exp_t) and n_exp:
        top = exp_t.sort_values("Part (%)").iloc[-1]
        st.markdown(f"- La tranche d'expérience la plus fréquente est « {top['Tranche']} » "
                    f"({top['Part (%)']} % des répondants ayant indiqué YearsCode).")
    cr = axe_5.croisement_ia(df2, "Tranche")
    if len(cr) >= 2:
        hi, lo = cr.iloc[0], cr.iloc[-1]
        st.markdown(f"- Parmi les tranches d'expérience, la part d'utilisateurs d'IA va de "
                    f"{lo['Part utilisateurs IA (%)']} % ({lo['Groupe']}) à {hi['Part utilisateurs IA (%)']} % ({hi['Groupe']}). "
                    "Il s'agit d'une association, non d'une cause.")

with st.expander("Méthode, population et limites"):
    st.markdown(
        "- Les parts sont calculées sur les répondants ayant répondu à chaque question.\n"
        "- « Employment » peut contenir plusieurs réponses : une même personne peut apparaître dans plusieurs catégories.\n"
        "- Les tranches d'expérience (0-4, 5-9, 10-19, 20+ ans) sont un choix de regroupement, pas un seuil officiel.\n"
        "- Les années de pratique non numériques sont exclues des calculs de médiane et de tranches.\n"
        "- Les croisements avec l'IA n'affichent que les groupes d'au moins 30 répondants.\n"
        "- Les libellés sont ceux du CSV."
    )
