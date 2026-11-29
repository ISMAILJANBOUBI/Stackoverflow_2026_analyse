import sys, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import streamlit as st
import plotly.express as px
import pandas as pd
from src import data, population
from src.axes import axe_5
from src.theme import perimetre_france, appliquer_theme, entete, carte_kpi, style_figure, bloc_retenir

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
france = perimetre_france()
if france:
    df = population.filtrer_france(df)
st.sidebar.caption(f"Répondants : {fmt(len(df))}")
zone = "France" if france else "Monde"
st.caption(f"Zone : {zone} · Enquête 2026 · Répondants volontaires : résultats non représentatifs de l'ensemble des développeurs.")

ORDRE_ETUDES = [
    "Primary/elementary school",
    "Secondary school (e.g. American high school, German Realschule or Gymnasium, etc.)",
    "Some college/university study without earning a degree", "Associate degree (A.A., A.S., etc.)",
    "Bachelor's degree (B.A., B.S., B.Eng., etc.)", "Master's degree (M.A., M.S., M.Eng., MBA, etc.)",
    "Professional degree (JD, MD, Ph.D, Ed.D, etc.)", "Other, please specify",
]
ORDRE_GROUPES = {"Tranche": axe_5.ORDRE_EXP, "Age": axe_5.ORDRE_AGE, "OrgSize": ORDRE_TAILLE, "Education": ORDRE_ETUDES}


def legende(sous_df, colonne):
    """Population derrière une figure : qui, quelle année, combien de répondants."""
    base = sous_df[sous_df[colonne].notna()]
    return population.decrire(base, f"Répondants ({zone})", 2026, colonne).libelle()


# ---------- Calculs ----------
df2 = df.assign(Tranche=axe_5.tranche_experience(df))
repond_ia = axe_5.utilise_ia(df2).notna()
part_j, n_age = axe_5.part_jeunes(df)
part_s = axe_5.part_salaries(df)
med = axe_5.annees_pratique_mediane(df)
part_ia, n_ia = axe_5.part_utilisateurs_ia(df)
age_t, _ = axe_5.distribution(df, "Age")
exp_t, n_exp = axe_5.repartition_experience(df)
cr = axe_5.ajouter_ic(axe_5.croisement_ia(df2, "Tranche"))

# ---------- KPI ----------
k1, k2, k3 = st.columns(3)
with k1:
    carte_kpi("Répondants", fmt(len(df)), f"Répondants ({zone}) · enquête 2026", VIOLET)
with k2:
    carte_kpi("Utilisateurs d'IA", f"{part_ia:.1f} %" if n_ia else "n.d.",
              f"Utilisent au moins un outil d'IA · base : {fmt(n_ia)} répondants", ORANGE)
with k3:
    carte_kpi("Jeunes développeurs", f"{part_j:.1f} %" if n_age else "n.d.",
              f"Âgés de 18 à 34 ans · base : {fmt(n_age)} répondants", VIOLET_2)
k4, k5, k6 = st.columns(3)
with k4:
    carte_kpi("Salariés", f"{part_s:.1f} %" if part_s == part_s else "n.d.",
              f"Statut « salarié » · base : {fmt(df['Employment'].notna().sum())} répondants", VERT)
with k5:
    carte_kpi("Expérience médiane", f"{med:.0f} ans" if med == med else "n.d.",
              f"Années de pratique du code · base : {fmt(n_exp)} répondants", VIOLET)
with k6:
    carte_kpi("Âge le plus fréquent", fr(age_t.iloc[0]["Age"]) if len(age_t) else "n.d.",
              f"Tranche d'âge la plus représentée · base : {fmt(df['Age'].notna().sum())} répondants", VIOLET_2)

# ---------- Onglets ----------
t1, t2, t3, t4 = st.tabs(["Qui sont-ils ?", "Expérience", "Profils et IA", "À retenir"])

with t1:
    st.markdown("#### Qui répond à l'enquête ?")
    ordre = [o for o in axe_5.ORDRE_AGE if o in age_t["Age"].values]
    age_fr = age_t.set_index("Age").reindex(ordre).reset_index()
    age_fr["Age"] = age_fr["Age"].map(fr)
    fig = px.bar(age_fr, x="Age", y="Part (%)", text="Part (%)", color_discrete_sequence=[VIOLET])
    fig.update_traces(texttemplate="%{text} %", textposition="outside", cliponaxis=False)
    fig.update_layout(template="plotly_white", xaxis_title=None, yaxis_title="% des répondants", height=340)
    st.plotly_chart(style_figure(fig), width="stretch")
    st.caption(legende(df, "Age"))
    c1, c2 = st.columns(2)
    for col, colonne, titre in ((c1, "Employment", "Statut professionnel"), (c2, "Education", "Niveau d'études")):
        table, n = axe_5.distribution(df, colonne)
        col.markdown(f"**{titre}**")
        col.plotly_chart(barres(traduire(table, colonne), colonne), width="stretch")
        col.caption(legende(df, colonne))
    c3, c4 = st.columns(2)
    table, n = axe_5.distribution(df, "Role")
    c3.markdown("**Rôle principal (10 plus fréquents)**")
    c3.plotly_chart(barres(traduire(table, "Role"), "Role", n=10), width="stretch")
    c3.caption(legende(df, "Role"))
    table, n = axe_5.distribution(df, "OrgSize")
    table = traduire(table, "OrgSize")
    ordre_fr = list(dict.fromkeys(fr(o) for o in ORDRE_TAILLE))
    table = table[table["OrgSize"].isin(ordre_fr)].copy()
    table["rang"] = table["OrgSize"].map(ordre_fr.index)
    table = table.sort_values("rang")
    c4.markdown("**Taille de l'entreprise (du plus petit au plus grand)**")
    c4.plotly_chart(barres(table, "OrgSize", n=10), width="stretch")
    c4.caption(legende(df, "OrgSize"))

with t2:
    st.markdown("#### Depuis combien de temps les répondants codent-ils ?")
    c1, c2 = st.columns(2)
    with c1:
        st.markdown("**Tranches d'expérience en programmation**")
        st.plotly_chart(barres(exp_t, "Tranche", n=4), width="stretch")
        st.caption(legende(df2, "Tranche"))
    with c2:
        st.markdown("**Distribution détaillée**")
        annees = pd.to_numeric(df["YearsCode"], errors="coerce").dropna().clip(upper=50)
        fig = px.histogram(annees, nbins=50, color_discrete_sequence=[VIOLET_2])
        fig.update_layout(template="plotly_white", xaxis_title="Années de pratique (plafonnées à 50)",
                          yaxis_title="Répondants", showlegend=False, height=340)
        st.plotly_chart(style_figure(fig), width="stretch")
        st.caption(legende(df2, "Tranche"))
        st.caption("Les pics réguliers (5, 10, 15, 20 ans…) suggèrent que beaucoup de répondants arrondissent leur réponse.")

with t3:
    st.markdown("#### L'usage de l'IA varie-t-il selon le profil ?")
    st.caption("Associations observées, pas des causes. Seuls les groupes d'au moins 30 répondants sont affichés. "
               "Les traits noirs indiquent l'intervalle de confiance à 95 %.")
    choix = {k: v for k, v in axe_5.CROISEMENTS_IA.items() if k in df2.columns}
    variable = st.selectbox("Croiser l'usage de l'IA avec", list(choix), format_func=choix.get, key="a5_croisement")
    cr_v = axe_5.ajouter_ic(axe_5.croisement_ia(df2, variable))
    if variable != "Tranche":
        cr_v = cr_v[~cr_v["Groupe"].isin(["Prefer not to say", "I don't know", "I don’t know"])]
    if len(cr_v):
        t = cr_v.copy()
        if variable in ORDRE_GROUPES:
            ordre_v = [o for o in ORDRE_GROUPES[variable] if o in t["Groupe"].values]
            t = t.set_index("Groupe").reindex(ordre_v).reset_index()
        else:
            t = t.head(10)  # rôles : les 10 parts les plus élevées, la plus haute en premier
        t["Groupe"] = [f"{fr(g)} · {v:.1f} %" for g, v in zip(t["Groupe"], t["Part utilisateurs IA (%)"])]
        t["err_haut"] = t["IC haut (%)"] - t["Part utilisateurs IA (%)"]
        t["err_bas"] = t["Part utilisateurs IA (%)"] - t["IC bas (%)"]
        fig = px.bar(t, x="Part utilisateurs IA (%)", y="Groupe", orientation="h",
                     error_x="err_haut", error_x_minus="err_bas", color_discrete_sequence=[VIOLET],
                     hover_data={"Effectif": True, "IC bas (%)": True, "IC haut (%)": True,
                                 "err_haut": False, "err_bas": False})
        fig.update_traces(error_x_color="#2B1757")
        bas = max(0, float(t["IC bas (%)"].min()) - 5)
        fig.update_yaxes(categoryorder="array", categoryarray=list(t["Groupe"])[::-1], title="")
        fig.update_layout(template="plotly_white", xaxis_title="% d'utilisateurs d'IA",
                          xaxis_range=[bas, 100], height=max(300, 42 * len(t) + 90),
                          margin=dict(l=10, r=20, t=10, b=10))
        st.plotly_chart(style_figure(fig), width="stretch")
        st.caption(legende(df2[repond_ia], variable))
        st.caption(f"Attention : l'axe horizontal commence à {bas:.0f} % pour rendre les écarts visibles.")
        haut_v, bas_v = cr_v.iloc[0], cr_v.iloc[-1]
        if len(cr_v) >= 2:
            etabli_v = haut_v["IC bas (%)"] > bas_v["IC haut (%)"]
            st.markdown(f"**Lecture** : de {bas_v['Part utilisateurs IA (%)']} % ({fr(bas_v['Groupe'])}) "
                        f"à {haut_v['Part utilisateurs IA (%)']} % ({fr(haut_v['Groupe'])}). "
                        + ("Les intervalles ne se chevauchent pas : l'écart est établi." if etabli_v
                           else "Les intervalles se chevauchent : l'écart n'est pas établi."))
    else:
        st.info("Aucun groupe n'atteint 30 répondants pour ce croisement.")

    st.markdown("#### Quels rôles utilisent l'IA, selon l'expérience ?")
    piv, eff = axe_5.matrice_ia(df2, "Role", "Tranche")
    if piv.size:
        piv = piv[[c for c in axe_5.ORDRE_EXP if c in piv.columns]]
        piv.index = [fr(i) for i in piv.index]
        fig = px.imshow(piv, text_auto=".0f", aspect="auto",
                        color_continuous_scale=[[0, "#B9A3EE"], [1, "#2B1757"]],
                        labels=dict(x="Tranche d'expérience", y="Rôle", color="% utilisateurs IA"))
        fig.update_traces(textfont=dict(color="white", size=13))
        fig.update_layout(template="plotly_white", height=max(320, 42 * len(piv) + 120))
        st.plotly_chart(style_figure(fig), width="stretch")
        st.caption(legende(df2[repond_ia & df2["Role"].notna()], "Tranche"))
        st.caption(f"Part (%) d'utilisateurs d'IA par rôle (8 plus fréquents) et tranche d'expérience · "
                   f"{fmt(int(eff.sum().sum()))} répondants dans les cases affichées · cases vides : moins de 30 répondants.")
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
        "- Les libellés sont traduits en français ; les intitulés d'origine restent ceux du CSV.\n"
        "- Le périmètre (Monde ou France) est gardé en session : il reste le même en passant d'un axe à l'autre.\n"
        "- « Préfère ne pas répondre » et « Je ne sais pas » sont exclus des comparaisons entre groupes."
    )
