import sys, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import streamlit as st
import plotly.express as px
import pandas as pd
from src import data, population
from src.axes import axe_5
from src.theme import appliquer_theme, entete, carte_kpi, style_figure, bloc_retenir

st.set_page_config(page_title="Axe 5 - Profil", layout="wide")
appliquer_theme()
entete("AXE 5 · ANALYSE 2026", "Axe 5 : Profil des développeurs",
       "Qui répond à l'enquête, depuis combien de temps il code, et comment ce profil se relie à l'usage de l'IA ?")

VIOLET, VIOLET_2, VERT, ORANGE = "#6841B8", "#8D6DE0", "#3FAF7F", "#E8925A"

TRAD = {
    "Under 18 years old": "Moins de 18 ans", "18-24 years old": "18-24 ans",
    "25-34 years old": "25-34 ans", "35-44 years old": "35-44 ans",
    "45-54 years old": "45-54 ans", "55-64 years old": "55-64 ans",
    "65 years or older": "65 ans et plus", "Prefer not to say": "Préfère ne pas répondre",
    "Employed": "Salarié", "Independent contractor, freelancer, or self-employed": "Indépendant / freelance",
    "Student": "Étudiant", "Not employed": "Sans emploi", "Retired": "Retraité",
    "I prefer not to say": "Préfère ne pas répondre",
    "Bachelor's degree (B.A., B.S., B.Eng., etc.)": "Licence",
    "Master's degree (M.A., M.S., M.Eng., MBA, etc.)": "Master",
    "Some college/university study without earning a degree": "Études sup. sans diplôme",
    "Secondary school (e.g. American high school, German Realschule or Gymnasium, etc.)": "Lycée / secondaire",
    "Professional degree (JD, MD, Ph.D, Ed.D, etc.)": "Diplôme professionnel / doctorat",
    "Associate degree (A.A., A.S., etc.)": "Bac+2 (associate)",
    "Primary/elementary school": "École primaire", "Other, please specify": "Autre",
    "Developer, full-stack": "Développeur full-stack", "Developer, back-end": "Développeur back-end",
    "Architect, software or solutions": "Architecte logiciel",
    "Developer, desktop or enterprise applications": "Développeur desktop / entreprise",
    "Developer, front-end": "Développeur front-end",
    "Developer, embedded applications or devices": "Développeur embarqué",
    "Academic researcher": "Chercheur académique", "Developer, mobile": "Développeur mobile",
    "Engineering manager": "Manager ingénierie", "Other": "Autre",
    "Just me - I am a freelancer, sole proprietor, etc.": "Moi seul (freelance)",
    "Less than 20 employees": "Moins de 20 salariés", "20 to 99 employees": "20 à 99 salariés",
    "100 to 499 employees": "100 à 499 salariés", "500 to 999 employees": "500 à 999 salariés",
    "1,000 to 4,999 employees": "1 000 à 4 999 salariés", "5,000 to 9,999 employees": "5 000 à 9 999 salariés",
    "10,000 or more employees": "10 000 salariés ou plus",
    "I don't know": "Je ne sais pas", "I don’t know": "Je ne sais pas",
}
ORDRE_TAILLE = [
    "Just me - I am a freelancer, sole proprietor, etc.", "Less than 20 employees",
    "20 to 99 employees", "100 to 499 employees", "500 to 999 employees",
    "1,000 to 4,999 employees", "5,000 to 9,999 employees", "10,000 or more employees",
    "I don't know",
]


def fr(valeur):
    return TRAD.get(str(valeur), str(valeur))


def traduire(table, colonne):
    t = table.copy()
    t[colonne] = t[colonne].map(fr)
    return t


def fmt(n):
    return f"{n:,}".replace(",", " ")


def barres(table, colonne, n=8):
    t = table.head(n).iloc[::-1]
    fig = px.bar(t, x="Part (%)", y=colonne, orientation="h", text="Part (%)",
                 color_discrete_sequence=[VIOLET])
    fig.update_traces(texttemplate="%{text} %", textposition="outside", cliponaxis=False)
    fig.update_layout(template="plotly_white", yaxis_title=None, xaxis_title="% des répondants",
                      height=max(260, 40 * len(t) + 80), margin=dict(l=10, r=40, t=10, b=10))
    return style_figure(fig)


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

# ---------- Calculs ----------
df2 = df.assign(Tranche=axe_5.tranche_experience(df))
part_j, n_age = axe_5.part_jeunes(df)
part_s = axe_5.part_salaries(df)
med = axe_5.annees_pratique_mediane(df)
ia = axe_5.utilise_ia(df).dropna().astype(float)
part_ia = ia.mean() * 100 if len(ia) else float("nan")
age_t, _ = axe_5.distribution(df, "Age")
exp_t, n_exp = axe_5.repartition_experience(df)
cr = axe_5.ajouter_ic(axe_5.croisement_ia(df2, "Tranche"))

# ---------- KPI ----------
k1, k2, k3 = st.columns(3)
with k1:
    carte_kpi("Répondants", fmt(len(df)), "Répondants dans le périmètre", VIOLET)
with k2:
    carte_kpi("Utilisateurs d'IA", f"{part_ia:.1f} %" if len(ia) else "n.d.",
                 f"Utilisent au moins un outil d'IA (base : {fmt(len(ia))})", ORANGE)
with k3:
    carte_kpi("Jeunes développeurs", f"{part_j:.1f} %" if n_age else "n.d.", "Âgés de 18 à 34 ans", VIOLET_2)
k4, k5, k6 = st.columns(3)
with k4:
    carte_kpi("Salariés", f"{part_s:.1f} %" if part_s == part_s else "n.d.", "Statut professionnel « salarié »", VERT)
with k5:
    carte_kpi("Expérience médiane", f"{med:.0f} ans" if med == med else "n.d.",
                 "Médiane des années de pratique du code", VIOLET)
with k6:
    carte_kpi("Âge le plus fréquent", fr(age_t.iloc[0]["Age"]) if len(age_t) else "n.d.",
                 "Tranche d'âge la plus représentée", VIOLET_2)

# ---------- Onglets ----------
t1, t2, t3, t4 = st.tabs(["Qui sont-ils ?", "Expérience", "Expérience et IA", "À retenir"])

with t1:
    st.markdown("#### Qui répond à l'enquête ?")
    ordre = [o for o in axe_5.ORDRE_AGE if o in age_t["Age"].values]
    age_fr = age_t.set_index("Age").reindex(ordre).reset_index()
    age_fr["Age"] = age_fr["Age"].map(fr)
    fig = px.bar(age_fr, x="Age", y="Part (%)", text="Part (%)", color_discrete_sequence=[VIOLET])
    fig.update_traces(texttemplate="%{text} %", textposition="outside", cliponaxis=False)
    fig.update_layout(template="plotly_white", xaxis_title=None, yaxis_title="% des répondants", height=340)
    st.plotly_chart(style_figure(fig), width="stretch")
    c1, c2 = st.columns(2)
    for col, colonne, titre in ((c1, "Employment", "Statut professionnel"), (c2, "Education", "Niveau d'études")):
        table, n = axe_5.distribution(df, colonne)
        col.markdown(f"**{titre}**")
        col.plotly_chart(barres(traduire(table, colonne), colonne), width="stretch")
        col.caption(f"Base : {fmt(n)} répondants.")
    c3, c4 = st.columns(2)
    table, n = axe_5.distribution(df, "Role")
    c3.markdown("**Rôle principal (10 plus fréquents)**")
    c3.plotly_chart(barres(traduire(table, "Role"), "Role", n=10), width="stretch")
    c3.caption(f"Base : {fmt(n)} répondants.")
    table, n = axe_5.distribution(df, "OrgSize")
    table = traduire(table, "OrgSize")
    ordre_fr = list(dict.fromkeys(fr(o) for o in ORDRE_TAILLE))
    table = table[table["OrgSize"].isin(ordre_fr)].copy()
    table["rang"] = table["OrgSize"].map(ordre_fr.index)
    table = table.sort_values("rang")
    c4.markdown("**Taille de l'entreprise (du plus petit au plus grand)**")
    c4.plotly_chart(barres(table, "OrgSize", n=10), width="stretch")
    c4.caption(f"Base : {fmt(n)} répondants.")

with t2:
    st.markdown("#### Depuis combien de temps les répondants codent-ils ?")
    c1, c2 = st.columns(2)
    with c1:
        st.markdown("**Tranches d'expérience en programmation**")
        st.plotly_chart(barres(exp_t, "Tranche", n=4), width="stretch")
        st.caption(f"Base : {fmt(n_exp)} répondants ayant indiqué leur nombre d'années.")
    with c2:
        st.markdown("**Distribution détaillée**")
        annees = pd.to_numeric(df["YearsCode"], errors="coerce").dropna().clip(upper=50)
        fig = px.histogram(annees, nbins=50, color_discrete_sequence=[VIOLET_2])
        fig.update_layout(template="plotly_white", xaxis_title="Années de pratique (plafonnées à 50)",
                          yaxis_title="Répondants", showlegend=False, height=340)
        st.plotly_chart(style_figure(fig), width="stretch")
        st.caption("Les pics réguliers (5, 10, 15, 20 ans…) suggèrent que beaucoup de répondants arrondissent leur réponse.")

with t3:
    st.markdown("#### Les profils expérimentés utilisent-ils davantage l'IA ?")
    st.caption("Associations observées, pas des causes. Seuls les groupes d'au moins 30 répondants sont affichés. "
               "Les traits noirs indiquent l'intervalle de confiance à 95 %.")
    if len(cr):
        t = cr.set_index("Groupe").reindex([o for o in axe_5.ORDRE_EXP if o in cr["Groupe"].values]).reset_index()
        t["err_haut"] = t["IC haut (%)"] - t["Part utilisateurs IA (%)"]
        t["err_bas"] = t["Part utilisateurs IA (%)"] - t["IC bas (%)"]
        fig = px.bar(t, x="Groupe", y="Part utilisateurs IA (%)", text="Part utilisateurs IA (%)",
                     error_y="err_haut", error_y_minus="err_bas", color_discrete_sequence=[VIOLET])
        fig.update_traces(texttemplate="%{text} %", textposition="inside", insidetextanchor="end",
                          textfont_color="white", error_y_color="#2B1757")
        bas = max(0, float(t["IC bas (%)"].min()) - 5)
        fig.update_layout(template="plotly_white", xaxis_title=None, yaxis_title="% d'utilisateurs d'IA",
                          yaxis_range=[bas, 100], height=360, margin=dict(l=10, r=20, t=10, b=10))
        st.plotly_chart(style_figure(fig), width="stretch")
        st.caption(f"Attention : l'axe vertical commence à {bas:.0f} % pour rendre les écarts visibles. "
                   "Effectifs : " + " · ".join(f"{g} : {fmt(int(e))}" for g, e in zip(t["Groupe"], t["Effectif"])))
    st.markdown("#### Quels rôles utilisent l'IA, selon l'expérience ?")
    piv, _ = axe_5.matrice_ia(df2, "Role", "Tranche")
    if piv.size:
        piv = piv[[c for c in axe_5.ORDRE_EXP if c in piv.columns]]
        piv.index = [fr(i) for i in piv.index]
        fig = px.imshow(piv, text_auto=".0f", aspect="auto",
                        color_continuous_scale=[[0, "#B9A3EE"], [1, "#2B1757"]],
                        labels=dict(x="Tranche d'expérience", y="Rôle", color="% utilisateurs IA"))
        fig.update_traces(textfont=dict(color="white", size=13))
        fig.update_layout(template="plotly_white", height=max(320, 42 * len(piv) + 120))
        st.plotly_chart(style_figure(fig), width="stretch")
        st.caption("Part (%) d'utilisateurs d'IA par rôle (8 plus fréquents) et tranche d'expérience. "
                   "Cases vides : moins de 30 répondants.")
    else:
        st.info("Effectifs insuffisants pour cette matrice.")

with t4:
    chiffres = []
    if part_ia == part_ia:
        chiffres.append((f"{part_ia:.1f} %", "des répondants utilisent au moins un outil d'IA.", "#6841B8"))
    if len(age_t):
        chiffres.append((f"{age_t.iloc[0]['Part (%)']} %",
                         f"ont {fr(age_t.iloc[0]['Age'])}, la tranche d'âge la plus représentée.", "#6841B8"))
    if n_exp:
        top = exp_t.sort_values("Part (%)").iloc[-1]
        chiffres.append((f"{top['Part (%)']} %", f"sont « {top['Tranche']} » en programmation.", "#F39B38"))
    message = "L'usage de l'IA est répandu chez tous les profils de développeurs."
    detail = ""
    if len(cr) >= 2:
        hi, lo = cr.iloc[0], cr.iloc[-1]
        ecart = hi["Part utilisateurs IA (%)"] - lo["Part utilisateurs IA (%)"]
        etabli = hi["IC bas (%)"] > lo["IC haut (%)"]
        message = (f"Débutants comme expérimentés utilisent l'IA : l'écart entre tranches d'expérience "
                   f"n'est que de {ecart:.1f} points" + (", statistiquement établi mais modeste." if etabli
                                                        else ", et il n'est pas statistiquement établi."))
        verdict = ("les intervalles de confiance ne se chevauchent pas : l'écart est statistiquement établi, mais reste modeste"
                   if etabli else "les intervalles de confiance se chevauchent : l'écart n'est pas établi")
        detail = (f"Selon la tranche d'expérience, la part d'utilisateurs d'IA va de "
                  f"{lo['Part utilisateurs IA (%)']} % ({lo['Groupe']}) à {hi['Part utilisateurs IA (%)']} % ({hi['Groupe']}). "
                  f"Au seuil de 95 %, {verdict}. Il s'agit d'une association, non d'une cause.")
    bloc_retenir(chiffres, message)
    if detail:
        st.markdown(f'<div class="retenir-item">● <div>{detail}</div></div>', unsafe_allow_html=True)

with st.expander("Méthode, population et limites"):
    st.markdown(
        "- Les parts sont calculées sur les répondants ayant répondu à chaque question.\n"
        "- « Utilise un outil d'IA » : toute réponse à AISelect autre que « I don't use AI tools ».\n"
        "- « Statut professionnel » peut contenir plusieurs réponses : une même personne peut apparaître dans plusieurs catégories.\n"
        "- Les tranches d'expérience (0-4, 5-9, 10-19, 20+ ans) sont un choix de regroupement, pas un seuil officiel.\n"
        "- Les années de pratique sont souvent arrondies (5, 10, 20 ans…), ce qui se voit dans l'histogramme.\n"
        "- Les intervalles de confiance à 95 % utilisent une approximation normale, valable pour ces effectifs.\n"
        "- Les croisements avec l'IA n'affichent que les groupes d'au moins 30 répondants.\n"
        "- Les libellés sont traduits en français ; les intitulés d'origine restent ceux du CSV."
    )
