"""Axe 3 — Confiance dans l'IA. Responsable : Ayoub CHABBA."""
import sys
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src import data, population  # noqa: E402
from src.axes import axe_3  # noqa: E402
from ui_style import appliquer, hero  # noqa: E402

VIOLET = "#6841B8"
PALETTE = ["#2B1757", "#6A3FBF", "#8D6DE0", "#B9A3EE", "#D9C8FF", "#F6F3FF"]

# Traduction des libellés de profil (le CSV est en anglais)
TRAD = {
    "Under 18 years old": "Moins de 18 ans", "18-24 years old": "18-24 ans",
    "25-34 years old": "25-34 ans", "35-44 years old": "35-44 ans",
    "45-54 years old": "45-54 ans", "55-64 years old": "55-64 ans",
    "65 years or older": "65 ans et plus", "Prefer not to say": "Préfère ne pas répondre",
    "Just me - I am a freelancer, sole proprietor, etc.": "Moi seul (freelance)",
    "Less than 20 employees": "Moins de 20 salariés", "20 to 99 employees": "20 à 99 salariés",
    "100 to 499 employees": "100 à 499 salariés", "500 to 999 employees": "500 à 999 salariés",
    "1,000 to 4,999 employees": "1 000 à 4 999 salariés", "5,000 to 9,999 employees": "5 000 à 9 999 salariés",
    "10,000 or more employees": "10 000 salariés ou plus",
    "I don't know": "Je ne sais pas", "I don’t know": "Je ne sais pas",
    "Bachelor's degree (B.A., B.S., B.Eng., etc.)": "Licence",
    "Master's degree (M.A., M.S., M.Eng., MBA, etc.)": "Master",
    "Some college/university study without earning a degree": "Études sup. sans diplôme",
    "Secondary school (e.g. American high school, German Realschule or Gymnasium, etc.)": "Lycée / secondaire",
    "Professional degree (JD, MD, Ph.D, Ed.D, etc.)": "Diplôme professionnel / doctorat",
    "Associate degree (A.A., A.S., etc.)": "Bac+2 (associate)",
    "Primary/elementary school": "École primaire", "Other, please specify": "Autre",
}
ORDRE_TAILLE = ["Moi seul (freelance)", "Moins de 20 salariés", "20 à 99 salariés", "100 à 499 salariés",
                "500 à 999 salariés", "1 000 à 4 999 salariés", "5 000 à 9 999 salariés",
                "10 000 salariés ou plus", "Je ne sais pas"]
COLONNES_FR = {"groupe": "Groupe", "n_groupe": "Effectif", "solde": "Solde",
               "IC bas": "IC 95 % bas", "IC haut": "IC 95 % haut", "modalité": "Modalité", "n": "Effectif", "pct": "Part (%)"}


def fr(valeur):
    return TRAD.get(str(valeur), str(valeur))


def tableau(t):
    """Tableau lisible : colonnes en français, valeurs arrondies."""
    return t.rename(columns=COLONNES_FR).round(1)


def solde_fr(colonne):
    """Solde par groupe avec intervalle de confiance et libellés traduits."""
    s = axe_3.ajouter_ic(axe_3.solde_par_groupe(df, colonne))
    s["groupe"] = s["groupe"].map(fr)
    return s

st.set_page_config(page_title="Axe 3 · Confiance", page_icon="◆", layout="wide")
appliquer()

st.markdown("""
<style>
.badge {display:inline-block;background:#6841B8;color:#fff;border-radius:12px;padding:3px 12px;font-size:13px;font-weight:600;}
.kpi {display:flex;gap:14px;align-items:center;background:#fff;border-radius:18px;padding:16px 18px;box-shadow:0 4px 18px rgba(75,31,143,.10);}
.kpi-icon {width:52px;height:52px;min-width:52px;border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:24px;}
.kpi-val {font-size:30px;font-weight:700;color:#2B1757;line-height:1.1;}
.kpi-lab {font-size:13px;color:#5b5470;}
.retenir-item {display:flex;gap:10px;align-items:flex-start;font-size:14px;color:#2B1757;line-height:1.4;}
.callout {background:#2B1757;color:#fff;border-radius:16px;padding:18px 20px;font-size:15px;line-height:1.6;}
</style>
""", unsafe_allow_html=True)


@st.cache_data(show_spinner="Chargement de l'enquête…")
def charger():
    return data.charger_reponses(2026)


try:
    brut = charger()
except (FileNotFoundError, ValueError) as erreur:
    st.error(str(erreur))
    st.stop()

france = st.sidebar.toggle("France seulement")
df = population.filtrer_france(brut) if france else brut
zone = "France" if france else "Monde"
MENTION = population.MENTION_VOLONTAIRES


def pct_de(colonne, modalites):
    recodees = axe_3.recoder(df[colonne], colonne).dropna()
    n = len(recodees)
    return (100 * recodees.isin(modalites).mean() if n else float("nan")), n


def legende(colonne):
    utiles = df[axe_3.recoder(df[colonne], colonne).notna()]
    return population.decrire(utiles, f"Répondants ({zone})", 2026, colonne).libelle()


def barres(table):
    fig = px.bar(table, x="pct", y="modalité", orientation="h",
                 text=table["pct"].map(lambda v: f"{v:.0f} %"))
    fig.update_traces(marker_color=VIOLET, textposition="outside", cliponaxis=False)
    fig.update_yaxes(categoryorder="array", categoryarray=table["modalité"][::-1].tolist(), title="")
    fig.update_xaxes(title="% des répondants", ticksuffix=" %")
    fig.update_layout(margin=dict(l=10, r=30, t=10, b=10), height=max(300, 50 * len(table) + 80))
    return fig


def kpi(icone, couleur, valeur, libelle):
    st.markdown(
        f'<div class="kpi"><div class="kpi-icon" style="background:{couleur}">{icone}</div>'
        f'<div><div class="kpi-val">{valeur}</div><div class="kpi-lab">{libelle}</div></div></div>',
        unsafe_allow_html=True)


# En-tête
hero("Axe 3", "Confiance dans l'IA", "Peut-on confier son travail à l'intelligence artificielle ? Comment les développeurs perçoivent l'IA, lui font confiance et l'utilisent sur des tâches complexes.")
st.caption(f"Zone : {zone} · Enquête 2026 · {MENTION}")


# Ordres naturels pour les profils
ORDRE_PROFIL = {
    "Age": ["Moins de 18 ans", "18-24 ans", "25-34 ans", "35-44 ans", "45-54 ans",
            "55-64 ans", "65 ans et plus", "Préfère ne pas répondre"],
    "OrgSize": ORDRE_TAILLE,
    "Education": ["École primaire", "Lycée / secondaire", "Études sup. sans diplôme", "Bac+2 (associate)",
                  "Licence", "Master", "Diplôme professionnel / doctorat", "Autre"],
}


def graphe_confiance(t, ordre=None):
    """% qui font confiance par groupe, avec intervalle de confiance à 95 % en trait noir."""
    t = t.copy()
    t["err_haut"] = t["IC haut"] - t["% confiants"]
    t["err_bas"] = t["% confiants"] - t["IC bas"]
    fig = px.bar(t, x="% confiants", y="groupe", orientation="h",
                 error_x="err_haut", error_x_minus="err_bas",
                 text=t["% confiants"].map(lambda v: f"{v:.0f} %"),
                 hover_data={"n_groupe": True, "% méfiants": ":.1f", "solde": ":+.1f",
                             "IC bas": ":.1f", "IC haut": ":.1f", "err_haut": False, "err_bas": False})
    fig.update_traces(marker_color=VIOLET, textposition="inside", insidetextanchor="start",
                      textfont_color="white", error_x_color="#2B1757")
    if ordre:
        fig.update_yaxes(categoryorder="array", categoryarray=[g for g in ordre if g in t["groupe"].values][::-1])
    else:
        fig.update_yaxes(categoryorder="total ascending")
    fig.update_yaxes(title="")
    fig.update_xaxes(title="% qui font confiance (très ou plutôt confiant)", ticksuffix=" %")
    fig.update_layout(margin=dict(l=10, r=30, t=10, b=10), height=max(300, 40 * len(t) + 80))
    return fig


# Indicateurs clés
conf, n_conf = pct_de("AITrust", axe_3.CONFIANCE)
cond, _ = pct_de("AITrust", {"Confiant si vérifiable"})
fav, _ = pct_de("AISentiment", {"Très favorable", "Favorable"})
bien, _ = pct_de("AIComplex", {"Très bien", "Bien"})
k1, k2, k3, k4 = st.columns(4)
with k1:
    kpi("●", "#6841B8", f"{conf:.0f} %", "font confiance (très ou plutôt confiant)")
with k2:
    kpi("●", "#E8925A", f"{cond:.0f} %", "confiance si la réponse est vérifiable")
with k3:
    kpi("●", "#3FAF7F", f"{fav:.0f} %", "ont une opinion favorable de l'IA")
with k4:
    kpi("●", "#8D6DE0", f"{bien:.0f} %", "jugent l'IA bien à très bien sur tâches complexes")

# Repères
st.write("")
r1, r2, r3 = st.columns(3)
taille = max(len(df), 1)
r1.metric("Répondants dans le périmètre", f"{len(df):,}".replace(",", " "))
r2.metric("Ont répondu à la question de confiance", f"{n_conf:,}".replace(",", " "),
          f"{100 * n_conf / taille:.0f} % du périmètre")
r3.metric("Pays représentés", f"{df['Country'].nunique():,}".replace(",", " ")
          if "Country" in df.columns else "—")

st.write("")
o1, o2, o3, o4 = st.tabs(["Vue d'ensemble", "Opinion et confiance", "Confiance selon le profil", "À retenir"])

# ---------- Onglet 1 : vue d'ensemble ----------
with o1:
    st.markdown("#### Les développeurs font-ils confiance à l'IA ?")
    c1, c2 = st.columns(2)
    with c1:
        with st.container(border=True):
            st.markdown("**Confiance dans les réponses de l'IA**")
            table, _ = axe_3.distribution(df, "AITrust")
            st.plotly_chart(barres(table), key="a3_trust")
            st.caption(legende("AITrust"))
            with st.expander("Voir les données"):
                st.dataframe(tableau(table), hide_index=True)
    with c2:
        with st.container(border=True):
            st.markdown("**Opinion sur l'IA**")
            table, _ = axe_3.distribution(df, "AISentiment")
            fig = px.pie(table, names="modalité", values="n", hole=0.6, color_discrete_sequence=PALETTE)
            fig.update_traces(textinfo="percent", textposition="outside", sort=False)
            fig.update_layout(margin=dict(l=10, r=10, t=10, b=10), height=380,
                              legend=dict(orientation="v", font=dict(size=12)))
            fig.add_annotation(text=f"<b>{fav:.0f} %</b><br>favorable", x=0.5, y=0.5,
                               xref="paper", yref="paper", showarrow=False, font=dict(size=18, color="#2B1757"))
            st.plotly_chart(fig, key="a3_sent")
            st.caption(legende("AISentiment"))
            with st.expander("Voir les données"):
                st.dataframe(tableau(table), hide_index=True)
    with st.container(border=True):
        st.markdown("**IA et tâches complexes**")
        table, _ = axe_3.distribution(df, "AIComplex")
        st.plotly_chart(barres(table), key="a3_complex")
        st.caption(legende("AIComplex"))
        with st.expander("Voir les données"):
            st.dataframe(tableau(table), hide_index=True)

# ---------- Onglet 2 : opinion x confiance ----------
with o2:
    st.markdown("#### Avoir une opinion favorable, est-ce faire confiance ?")
    with st.container(border=True):
        st.markdown("**Confiance selon l'opinion sur l'IA** (chaque ligne totalise 100 %)")
        tab = axe_3.croisement(df, "AISentiment", "AITrust")
        fig3 = px.imshow(tab, text_auto=".0f", aspect="auto",
                         color_continuous_scale=["#F3EEFB", "#6841B8", "#2D1B59"],
                         labels=dict(x="Confiance", y="Opinion", color="%"))
        fig3.update_layout(margin=dict(l=10, r=10, t=10, b=10), height=380)
        st.plotly_chart(fig3, key="a3_croise")
        utiles = df[axe_3.recoder(df["AISentiment"], "AISentiment").notna()
                    & axe_3.recoder(df["AITrust"], "AITrust").notna()]
        st.caption(population.decrire(utiles, f"Répondants ({zone})", 2026, "AITrust").libelle())
        conf_ligne = tab[[c for c in axe_3.CONFIANCE if c in tab.columns]].sum(axis=1)
        if {"Très favorable", "Défavorable"} <= set(conf_ligne.index):
            tf = conf_ligne["Très favorable"]
            suite = (" Même chez les plus favorables, la confiance sans condition reste minoritaire."
                     if tf < 50 else "")
            st.markdown(
                f"**Lecture** : parmi les répondants très favorables à l'IA, {tf:.0f} % lui font confiance, "
                f"contre {conf_ligne['Défavorable']:.0f} % chez les défavorables.{suite} "
                "Il s'agit d'une association, non d'une cause.")
        with st.expander("Voir les données"):
            st.dataframe(tab.round(1), width="content")

# ---------- Onglet 3 : profils ----------
with o3:
    st.markdown("#### La confiance varie-t-elle selon le profil ?")
    PROFILS = {"Age": "Âge", "OrgSize": "Taille de l'organisation", "Education": "Niveau d'études", "Country": "Pays"}
    disponibles = {k: v for k, v in PROFILS.items() if k in df.columns}
    if not disponibles:
        st.info("Aucune colonne de profil disponible dans le fichier.")
    else:
        with st.container(border=True):
            profil = st.selectbox("Profil", list(disponibles), format_func=disponibles.get, key="a3_profil")
            solde_p = solde_fr(profil)
            solde_p = solde_p[~solde_p["groupe"].isin(["Je ne sais pas", "Préfère ne pas répondre"])]
            if solde_p.empty:
                st.info("Aucun groupe de ce profil n'atteint 30 répondants.")
            else:
                # Pays : 15 groupes les plus nombreux pour rester lisible
                affiche = solde_p.nlargest(15, "n_groupe") if profil == "Country" else solde_p
                st.plotly_chart(graphe_confiance(affiche, ORDRE_PROFIL.get(profil)), key="a3_profil_fig")
                note = "15 pays les plus représentés · " if profil == "Country" else ""
                st.caption(f"Répondants ({zone}) · Enquête 2026 · {disponibles[profil]} · {note}"
                           "groupes de 30 répondants ou plus · trait noir = intervalle de confiance à 95 %.")
                tri = affiche.sort_values("% confiants", ascending=False)
                haut, bas = tri.iloc[0], tri.iloc[-1]
                if len(tri) >= 2:
                    etabli = axe_3.ecart_etabli(haut, bas)
                    st.markdown(
                        f"**Lecture** : de {bas['% confiants']:.1f} % ({bas['groupe']}) à {haut['% confiants']:.1f} % "
                        f"({haut['groupe']}). " + ("Les intervalles ne se chevauchent pas : l'écart est établi."
                                                  if etabli else
                                                  "Les intervalles se chevauchent : l'écart n'est pas établi."))
                with st.expander("Voir les données (solde et intervalle de confiance à 95 %)"):
                    st.dataframe(tableau(solde_p), hide_index=True)

# ---------- Onglet 4 : à retenir ----------
with o4:
    st.markdown("#### Ce qu'il faut retenir")
    table_conf, _ = axe_3.distribution(df, "AITrust")
    top = table_conf.sort_values("pct", ascending=False).iloc[0]
    with st.container(border=True):
        a, b, c = st.columns(3)
        a.markdown(f'<div class="retenir-item">● <div>{fav:.0f} % ont une opinion favorable de l\'IA.</div></div>',
                   unsafe_allow_html=True)
        b.markdown(f'<div class="retenir-item">● <div>La réponse la plus citée sur la confiance est « {top["modalité"]} » ({top["pct"]:.0f} %).</div></div>',
                   unsafe_allow_html=True)
        c.markdown(f'<div class="retenir-item">● <div>{bien:.0f} % jugent l\'IA bien à très bien sur les tâches complexes.</div></div>',
                   unsafe_allow_html=True)

    s_org = solde_fr("OrgSize")
    s_org = s_org[s_org["groupe"] != "Je ne sais pas"].sort_values("% confiants", ascending=False)
    if len(s_org) >= 2:
        g_haut, g_bas = s_org.iloc[0], s_org.iloc[-1]
        verdict = ("les intervalles de confiance ne se chevauchent pas : l'écart est statistiquement établi"
                   if axe_3.ecart_etabli(g_haut, g_bas)
                   else "les intervalles de confiance se chevauchent : l'écart n'est pas établi")
        st.write("")
        st.markdown(
            f'<div class="retenir-item">● <div>Selon la taille de l\'organisation, la part de répondants qui font '
            f'confiance va de {g_bas["% confiants"]:.1f} % ({g_bas["groupe"]}) à {g_haut["% confiants"]:.1f} % '
            f'({g_haut["groupe"]}). Au seuil de 95 %, {verdict}. Il s\'agit d\'une association, non d\'une cause.</div></div>',
            unsafe_allow_html=True)

    st.write("")
    st.markdown(
        f'<div class="callout">L\'IA est largement adoptée et jugée favorablement ({fav:.0f} %), mais la confiance reste '
        f'conditionnée : {cond:.0f} % ne lui font confiance que si la réponse est vérifiable, et seuls {conf:.0f} % '
        f'déclarent lui faire confiance sans condition.</div>',
        unsafe_allow_html=True)

# ---------- Méthode ----------
st.write("")
with st.expander("Méthode, population et limites"):
    st.markdown(f"- **Population** : {zone}, enquête 2026, répondants volontaires. {MENTION}")
    st.markdown("- **Font confiance** : très confiants + plutôt confiants. « Se méfient » : plutôt méfiants. "
                "« Confiant si vérifiable », « Confiance limitée » et « Ne sait pas » ne sont dans aucun de ces deux groupes.")
    st.markdown("- **Solde** = % qui font confiance − % qui se méfient, calculé par groupe (30 répondants minimum).")
    st.markdown("- **Intervalles de confiance** : à 95 %, approximation normale, calculés sur « % confiants » "
                "par groupe. Deux groupes ne sont dits différents que si leurs intervalles ne se chevauchent pas.")
    st.markdown("- **Libellés** : les groupes de profil sont traduits en français ; les pays restent en anglais. "
                "« Je ne sais pas » est exclu des comparaisons par taille d'organisation.")
    st.markdown("- **Comparaison avec 2025** : non disponible. La question de confiance a changé de libellés entre les deux enquêtes.")
    st.markdown("- **Recodage** : les réponses de l'enquête sont ramenées aux modalités ci-dessous.")
    regles = pd.DataFrame(
        [(question, motif, libelle) for question, liste in axe_3.RECODAGE.items() for motif, libelle in liste],
        columns=["question", "motif (regex sur la réponse)", "modalité"])
    st.dataframe(regles, hide_index=True)
