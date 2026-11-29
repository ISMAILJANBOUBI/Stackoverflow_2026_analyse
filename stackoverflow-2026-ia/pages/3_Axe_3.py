"""Axe 3 — Confiance dans l'IA. Responsable : Ayoub CHABBA."""
import sys
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src import data, population  # noqa: E402
from src.axes import axe_3  # noqa: E402
from src.theme import (perimetre_france, appliquer_theme, entete, carte_kpi, style_figure,  # noqa: E402
                       bloc_retenir, encadre, jauge)

VIOLET = "#6841B8"
# Même code couleur que l'Axe 1 : violets = favorable, oranges = défavorable
PALETTE = ["#6841B8", "#9272D2", "#C1AFE8", "#F3A348", "#E47B55", "#D9D5E2"]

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
appliquer_theme()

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

france = perimetre_france()
df = population.filtrer_france(brut) if france else brut
zone = "France" if france else "Monde"
MENTION = population.MENTION_VOLONTAIRES


def pct_de(colonne, modalites):
    return axe_3.part_modalites(df, colonne, modalites)


def fmt_n(n):
    return f"{int(n):,}".replace(",", " ")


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
    return style_figure(fig)


# En-tête
entete("AXE 3 · ANALYSE 2026", "Axe 3 : Confiance dans l'IA",
       "Peut-on confier son travail à l'IA ? Comment les développeurs la perçoivent, lui font confiance "
       "et l'utilisent sur des tâches complexes.")
st.caption(f"Zone : {zone} · Enquête 2026 · {MENTION}")


# Ordres naturels pour les profils
ORDRE_PROFIL = {
    "Age": ["Moins de 18 ans", "18-24 ans", "25-34 ans", "35-44 ans", "45-54 ans",
            "55-64 ans", "65 ans et plus", "Préfère ne pas répondre"],
    "OrgSize": ORDRE_TAILLE,
    "Education": ["École primaire", "Lycée / secondaire", "Études sup. sans diplôme", "Bac+2 (associate)",
                  "Licence", "Master", "Diplôme professionnel / doctorat", "Autre"],
}


COULEURS_CONFIANCE = {
    "Très confiant": "#2B1757", "Plutôt confiant": "#6841B8", "Confiant si vérifiable": "#9875E5",
    "Confiance limitée": "#C9B8F0", "Plutôt méfiant": "#F39B38", "Ne sait pas / pas d'usage": "#D9D5E2",
}


def graphe_confiance(t, ordre=None, moyenne=None):
    """% qui font confiance par groupe : un point par groupe, sa marge d'erreur (IC 95 %) et la moyenne du périmètre."""
    t = t.copy()
    t["err_haut"] = t["IC haut"] - t["% confiants"]
    t["err_bas"] = t["% confiants"] - t["IC bas"]
    fig = px.scatter(t, x="% confiants", y="groupe", error_x="err_haut", error_x_minus="err_bas",
                     text=t["% confiants"].map(lambda v: f"{v:.1f} %"),
                     hover_data={"n_groupe": True, "% méfiants": ":.1f", "solde": ":+.1f",
                                 "IC bas": ":.1f", "IC haut": ":.1f", "err_haut": False, "err_bas": False})
    fig.update_traces(marker=dict(size=14, color=VIOLET, line=dict(color="white", width=2)),
                      error_x=dict(color="#9875E5", thickness=3, width=0),
                      textposition="top center", textfont=dict(size=11, color="#30205E"))
    if moyenne is not None and moyenne == moyenne:
        fig.add_vline(x=moyenne, line_dash="dot", line_color="#F39B38",
                      annotation_text=f"Ensemble : {moyenne:.1f} %", annotation_position="top",
                      annotation_font=dict(color="#F39B38", size=11))
    if ordre:
        fig.update_yaxes(categoryorder="array", categoryarray=[g for g in ordre if g in t["groupe"].values][::-1])
    else:
        fig.update_yaxes(categoryorder="total ascending")
    fig.update_yaxes(title="")
    fig.update_xaxes(title="% qui font confiance (très ou plutôt confiant)", ticksuffix=" %")
    fig.update_layout(margin=dict(l=10, r=30, t=30, b=10), height=max(320, 48 * len(t) + 100))
    return style_figure(fig)


def graphe_repartition(tab, ordre=None):
    """Barres empilées à 100 % : toutes les réponses de confiance dans chaque groupe."""
    lignes = tab.reset_index().melt(id_vars=tab.index.name or "index", var_name="Réponse", value_name="Part (%)")
    lignes = lignes.rename(columns={tab.index.name or "index": "groupe"})
    fig = px.bar(lignes, x="Part (%)", y="groupe", color="Réponse", orientation="h",
                 color_discrete_map=COULEURS_CONFIANCE, category_orders={"Réponse": list(COULEURS_CONFIANCE)},
                 hover_data={"Part (%)": ":.1f"})
    fig.update_traces(texttemplate="%{x:.0f}", textposition="inside", insidetextanchor="middle",
                      textfont=dict(size=10))
    if ordre:
        fig.update_yaxes(categoryorder="array", categoryarray=[g for g in ordre if g in lignes["groupe"].values][::-1])
    fig.update_yaxes(title="")
    fig.update_xaxes(title="% des répondants du groupe", ticksuffix=" %", range=[0, 100])
    fig.update_layout(barmode="stack", legend=dict(orientation="h", y=-0.25, title=None),
                      margin=dict(l=10, r=10, t=10, b=10), height=max(340, 42 * tab.shape[0] + 140))
    return style_figure(fig)


# Indicateurs clés
conf, n_conf = pct_de("AITrust", axe_3.CONFIANCE)
cond, _ = pct_de("AITrust", {"Confiant si vérifiable"})
fav, _ = pct_de("AISentiment", {"Très favorable", "Favorable"})
bien, _ = pct_de("AIComplex", {"Très bien", "Bien"})
k1, k2, k3, k4 = st.columns(4)
with k1:
    carte_kpi("Confiance franche", f"{conf:.0f} %", "Très ou plutôt confiants", "#6841B8")
with k2:
    carte_kpi("Confiance sous condition", f"{cond:.0f} %", "Seulement si la réponse est vérifiable", "#F39B38")
with k3:
    carte_kpi("Opinion favorable", f"{fav:.0f} %", "Très favorables ou favorables à l'IA", "#9875E5")
with k4:
    carte_kpi("Tâches complexes", f"{bien:.0f} %", "Jugent l'IA bien à très bien", "#6841B8")

taille = max(len(df), 1)
r1, r2, r3 = st.columns(3)
with r1:
    carte_kpi("Répondants", f"{len(df):,}".replace(",", " "), "Répondants dans le périmètre", "#9875E5")
with r2:
    carte_kpi("Question de confiance", f"{n_conf:,}".replace(",", " "),
                 f"Ont répondu, soit {100 * n_conf / taille:.0f} % du périmètre", "#6841B8")
with r3:
    carte_kpi("Pays représentés", f"{df['Country'].nunique():,}".replace(",", " ") if "Country" in df.columns else "—",
                 "Pays des répondants", "#F39B38")


FAMILLES = {
    "Très confiant": "Fait confiance", "Plutôt confiant": "Fait confiance",
    "Confiant si vérifiable": "Sous condition", "Confiance limitée": "Sous condition",
    "Plutôt méfiant": "Méfiance", "Ne sait pas / pas d'usage": "Ne sait pas",
}
COULEURS_FAMILLES = {"Fait confiance": "#4B2A99", "Sous condition": "#9875E5", "Méfiance": "#F39B38",
                     "Ne sait pas": "#D9D5E2", "(?)": "#FFFFFF"}
COULEURS_OPINION = dict(zip(axe_3.ORDRE["AISentiment"], PALETTE))
INDICATEURS = {
    "Confiance franche": ("AITrust", axe_3.CONFIANCE),
    "Confiance sous condition": ("AITrust", {"Confiant si vérifiable", "Confiance limitée"}),
    "Méfiance": ("AITrust", axe_3.MEFIANCE),
    "Opinion favorable": ("AISentiment", {"Très favorable", "Favorable"}),
    "IA bien sur tâches complexes": ("AIComplex", {"Très bien", "Bien"}),
}
PROFILS = {"Age": "Âge", "OrgSize": "Taille de l'organisation", "Education": "Niveau d'études", "Country": "Pays"}
disponibles = {k: v for k, v in PROFILS.items() if k in df.columns}
EXCLUS = {"Je ne sais pas", "Préfère ne pas répondre"}


def groupes_traduits(t, colonne="groupe"):
    t = t.copy()
    t[colonne] = t[colonne].map(fr)
    return t[~t[colonne].isin(EXCLUS)]


st.write("")
o1, o2, o3, o4, o5, o6 = st.tabs(["Vue d'ensemble", "Opinion et confiance", "Profils", "France vs Monde",
                                  "Explorer", "À retenir"])

# ---------- Onglet 1 : vue d'ensemble ----------
with o1:
    st.markdown("#### Aimer l'IA, est-ce lui faire confiance ?")
    j1, j2, j3 = st.columns(3)
    with j1:
        st.plotly_chart(jauge(fav, "Opinion favorable", "#6841B8"), key="a3_j_fav")
        st.caption(legende("AISentiment"))
    with j2:
        st.plotly_chart(jauge(bien, "IA bien sur tâches complexes", "#9875E5"), key="a3_j_bien")
        st.caption(legende("AIComplex"))
    with j3:
        st.plotly_chart(jauge(conf, "Confiance franche", "#F39B38"), key="a3_j_conf")
        st.caption(legende("AITrust"))
    encadre(f"{fav:.0f} % des répondants ont une opinion favorable de l'IA, mais seulement {conf:.0f} % lui font "
            f"confiance franchement. L'écart entre les deux jauges est le cœur de cet axe : on apprécie l'IA, "
            f"on ne lui délègue pas les yeux fermés.")

    c1, c2 = st.columns(2)
    with c1:
        with st.container(border=True):
            st.markdown("**Confiance dans les réponses de l'IA** (centre : grande famille · extérieur : réponse)")
            table, _ = axe_3.distribution(df, "AITrust")
            soleil = table[table["n"] > 0].assign(famille=lambda t: t["modalité"].map(FAMILLES))
            fig = px.sunburst(soleil, path=["famille", "modalité"], values="n", color="famille",
                              color_discrete_map=COULEURS_FAMILLES)
            fig.update_traces(texttemplate="%{label}<br>%{percentRoot:.0%}", insidetextorientation="horizontal",
                              hovertemplate="%{label}<br>%{value} répondants<br>%{percentRoot:.1%}<extra></extra>",
                              marker=dict(line=dict(color="white", width=2)))
            fig.update_layout(height=420, margin=dict(l=0, r=0, t=10, b=0))
            st.plotly_chart(style_figure(fig), key="a3_soleil")
            st.caption(legende("AITrust"))
            with st.expander("Voir les données"):
                st.dataframe(tableau(table), hide_index=True)
    with c2:
        with st.container(border=True):
            st.markdown("**L'IA sur les tâches complexes**")
            table, _ = axe_3.distribution(df, "AIComplex")
            couleurs_complexe = {"Très bien": "#2B1757", "Bien": "#6841B8", "Ni bien ni mal": "#C9B8F0",
                                 "Mal": "#F39B38", "Très mal": "#E47B55", "Pas d'usage / ne sait pas": "#D9D5E2"}
            fig_c = barres(table)
            fig_c.update_traces(marker_color=[couleurs_complexe.get(m, VIOLET) for m in table["modalité"]])
            fig_c.update_layout(height=420)
            st.plotly_chart(fig_c, key="a3_complex")
            st.caption(legende("AIComplex"))
            with st.expander("Voir les données"):
                st.dataframe(tableau(table), hide_index=True)
    table_conf, _ = axe_3.distribution(df, "AITrust")
    top = table_conf.sort_values("pct", ascending=False).iloc[0]
    encadre(f"La réponse la plus fréquente est « {top['modalité']} » ({top['pct']:.0f} %) : la confiance existe, "
            f"mais sous condition de pouvoir vérifier.")

# ---------- Onglet 2 : opinion et confiance ----------
with o2:
    st.markdown("#### Avoir une opinion favorable, est-ce faire confiance ?")
    c1, c2 = st.columns([1, 1.5])
    with c1:
        with st.container(border=True):
            st.markdown("**Opinion sur l'IA**")
            table, _ = axe_3.distribution(df, "AISentiment")
            fig = px.pie(table, names="modalité", values="n", hole=0.62, color="modalité",
                         color_discrete_map=COULEURS_OPINION)
            fig.update_traces(textinfo="percent", textposition="outside", sort=False,
                              marker=dict(line=dict(color="white", width=2)))
            fig.update_layout(margin=dict(l=10, r=10, t=10, b=10), height=380,
                              legend=dict(orientation="h", y=-0.15, font=dict(size=11)))
            fig.add_annotation(text=f"<b>{fav:.0f} %</b><br>favorable", x=0.5, y=0.5,
                               xref="paper", yref="paper", showarrow=False, font=dict(size=18, color="#2B1757"))
            st.plotly_chart(style_figure(fig), key="a3_sent")
            st.caption(legende("AISentiment"))
    with c2:
        with st.container(border=True):
            st.markdown("**Confiance selon l'opinion** (chaque ligne totalise 100 %)")
            tab = axe_3.croisement(df, "AISentiment", "AITrust")
            fig3 = px.imshow(tab, text_auto=".0f", aspect="auto",
                             color_continuous_scale=["#F3EEFB", "#6841B8", "#2D1B59"],
                             labels=dict(x="Confiance", y="Opinion", color="%"))
            fig3.update_layout(margin=dict(l=10, r=10, t=10, b=10), height=380)
            st.plotly_chart(style_figure(fig3), key="a3_croise")
            utiles = df[axe_3.recoder(df["AISentiment"], "AISentiment").notna()
                        & axe_3.recoder(df["AITrust"], "AITrust").notna()]
            st.caption(population.decrire(utiles, f"Répondants ({zone})", 2026, "AITrust").libelle())
            with st.expander("Voir les données"):
                st.dataframe(tab.round(1), width="content")
    conf_ligne = tab[[c for c in axe_3.CONFIANCE if c in tab.columns]].sum(axis=1)
    if {"Très favorable", "Défavorable"} <= set(conf_ligne.index):
        tf = conf_ligne["Très favorable"]
        suite = " Même chez les plus favorables, la confiance sans condition reste minoritaire." if tf < 50 else ""
        encadre(f"Parmi les répondants très favorables à l'IA, {tf:.0f} % lui font confiance, contre "
                f"{conf_ligne['Défavorable']:.0f} % chez les défavorables.{suite} Association, pas cause.")

    with st.container(border=True):
        st.markdown("**Opinion et confiance par profil, en quatre quadrants** (taille des bulles = nombre de répondants)")
        choix_q = {k: v for k, v in disponibles.items() if k != "Country"}
        profil_q = st.selectbox("Profil", list(choix_q), format_func=choix_q.get, key="a3_quadrant")
        pf = axe_3.part_par_groupe(df, "AISentiment", {"Très favorable", "Favorable"}, profil_q)
        pc = axe_3.part_par_groupe(df, "AITrust", axe_3.CONFIANCE, profil_q)
        bulles = groupes_traduits(pf.merge(pc, on="groupe", suffixes=(" fav", " conf")))
        if bulles.empty:
            st.info("Aucun groupe n'atteint 30 répondants.")
        else:
            fig = px.scatter(bulles, x="pct fav", y="pct conf", size="n conf", text="groupe", size_max=45,
                             hover_data={"n conf": True, "pct fav": ":.1f", "pct conf": ":.1f"})
            fig.update_traces(marker=dict(color=VIOLET, opacity=0.75, line=dict(color="white", width=2)),
                              textposition="top center", textfont=dict(size=11, color="#30205E"))
            fig.add_vline(x=fav, line_dash="dot", line_color="#9875E5")
            fig.add_hline(y=conf, line_dash="dot", line_color="#9875E5")
            x0, x1 = bulles["pct fav"].min() - 5, bulles["pct fav"].max() + 5
            y0, y1 = bulles["pct conf"].min() - 4, bulles["pct conf"].max() + 4
            for x, y, texte, pos in [(x1, y1, "Favorables et confiants", "right"), (x0, y1, "Confiants mais réservés", "left"),
                                     (x1, y0, "Favorables mais prudents", "right"), (x0, y0, "Réservés et prudents", "left")]:
                fig.add_annotation(x=x, y=y, text=texte, showarrow=False, xanchor=pos,
                                   font=dict(size=10, color="#81769B"))
            fig.update_xaxes(title="% opinion favorable", ticksuffix=" %", range=[x0, x1])
            fig.update_yaxes(title="% qui font confiance", ticksuffix=" %", range=[y0, y1])
            fig.update_layout(height=440, margin=dict(l=10, r=10, t=10, b=10))
            st.plotly_chart(style_figure(fig), key="a3_bulles")
            base_q = df[df[profil_q].notna() & axe_3.recoder(df["AITrust"], "AITrust").notna()]
            st.caption(population.decrire(base_q, f"Répondants ({zone})", 2026, "AITrust").libelle())
            st.caption("Pointillés = valeurs de l'ensemble du périmètre · groupes de 30 répondants ou plus.")

# ---------- Onglet 3 : profils ----------
with o3:
    st.markdown("#### La confiance varie-t-elle selon le profil ?")
    with st.container(border=True):
        profil = st.selectbox("Profil", list(disponibles), format_func=disponibles.get, key="a3_profil")
        solde_p = solde_fr(profil)
        solde_p = solde_p[~solde_p["groupe"].isin(EXCLUS)]
        if solde_p.empty:
            st.info("Aucun groupe de ce profil n'atteint 30 répondants.")
        else:
            affiche = solde_p.nlargest(15, "n_groupe") if profil == "Country" else solde_p
            vue = st.radio("Affichage", ["Part qui fait confiance", "Toutes les réponses"],
                           horizontal=True, key="a3_vue_profil")
            if vue == "Part qui fait confiance":
                st.plotly_chart(graphe_confiance(affiche, ORDRE_PROFIL.get(profil), moyenne=conf), key="a3_profil_fig")
            else:
                tab_p, _ = axe_3.repartition_par_groupe(df, profil)
                tab_p.index = [fr(g) for g in tab_p.index]
                tab_p = tab_p.loc[[g for g in tab_p.index if g in set(affiche["groupe"])]]
                tab_p.index.name = "groupe"
                st.plotly_chart(graphe_repartition(tab_p, ORDRE_PROFIL.get(profil)), key="a3_profil_rep")
            note = "15 pays les plus représentés · " if profil == "Country" else ""
            base_profil = df[axe_3.recoder(df["AITrust"], "AITrust").notna() & df[profil].notna()]
            st.caption(population.decrire(base_profil, f"Répondants ({zone})", 2026, "AITrust").libelle())
            st.caption(f"{disponibles[profil]} · {note}groupes affichés : {fmt_n(affiche['n_groupe'].sum())} répondants · "
                       "groupes de 30 répondants ou plus · trait = intervalle de confiance à 95 % · "
                       "pointillés = ensemble du périmètre.")
            tri = affiche.sort_values("% confiants", ascending=False)
            if len(tri) >= 2:
                haut, bas = tri.iloc[0], tri.iloc[-1]
                etabli = axe_3.ecart_etabli(haut, bas)
                encadre(f"De {bas['% confiants']:.1f} % ({bas['groupe']}) à {haut['% confiants']:.1f} % ({haut['groupe']}). "
                        + ("Les intervalles ne se chevauchent pas : l'écart est établi."
                           if etabli else "Les intervalles se chevauchent : l'écart n'est pas établi."))
            with st.expander("Voir les données (solde et intervalle de confiance à 95 %)"):
                st.dataframe(tableau(solde_p), hide_index=True)

# ---------- Onglet 4 : France vs Monde ----------
with o4:
    st.markdown("#### La France se distingue-t-elle ?")
    france_df = population.filtrer_france(brut)
    choisis = st.multiselect("Indicateurs", list(INDICATEURS), default=list(INDICATEURS), key="a3_zones")
    comp = axe_3.comparer_zones(brut, france_df, {k: INDICATEURS[k] for k in choisis})
    if comp.empty:
        st.info("Choisis au moins un indicateur.")
    else:
        fig = go.Figure()
        for _, l in comp.iterrows():
            fig.add_shape(type="line", x0=l["pct A"], x1=l["pct B"], y0=l["indicateur"], y1=l["indicateur"],
                          line=dict(color="#C9B8F0", width=4), layer="below")
        for zone_nom, suffixe, couleur in [("Monde", "A", "#9875E5"), ("France", "B", "#F39B38")]:
            fig.add_trace(go.Scatter(
                x=comp[f"pct {suffixe}"], y=comp["indicateur"], mode="markers", name=zone_nom,
                marker=dict(size=15, color=couleur, line=dict(color="white", width=2)),
                error_x=dict(type="data", symmetric=False, array=comp[f"IC haut {suffixe}"] - comp[f"pct {suffixe}"],
                             arrayminus=comp[f"pct {suffixe}"] - comp[f"IC bas {suffixe}"], color=couleur, thickness=1.5),
                customdata=comp[f"n {suffixe}"],
                hovertemplate=zone_nom + " : %{x:.1f} %<br>%{customdata} répondants<extra></extra>"))
        fig.update_yaxes(categoryorder="array", categoryarray=list(comp["indicateur"])[::-1], title="")
        fig.update_xaxes(title="% des répondants ayant répondu", ticksuffix=" %")
        fig.update_layout(height=max(300, 70 * len(comp) + 80), legend=dict(orientation="h", y=1.08),
                          margin=dict(l=10, r=10, t=30, b=10))
        st.plotly_chart(style_figure(fig), key="a3_zones_fig")
        st.caption(f"Population : répondants Monde et France · Enquête 2026 · {MENTION}")
        st.caption("Répondants par indicateur (Monde / France) : " + " · ".join(
            f"{l['indicateur']} : {fmt_n(l['n A'])} / {fmt_n(l['n B'])}" for _, l in comp.iterrows()))
        st.caption("Trait fin = intervalle de confiance à 95 %. Cette comparaison ignore le bouton « France seulement ».")
        etablis = comp[comp["écart établi"]]
        if etablis.empty:
            encadre("Aucun écart entre la France et le monde n'est établi au seuil de 95 % : les intervalles se chevauchent "
                    "pour tous les indicateurs choisis.")
        else:
            details = " ; ".join(f"{l['indicateur']} : {l['pct B']:.1f} % en France contre {l['pct A']:.1f} % dans le monde"
                                 for _, l in etablis.iterrows())
            encadre(f"{len(etablis)} écart(s) établi(s) sur {len(comp)} : {details}.")

# ---------- Onglet 5 : explorer ----------
with o5:
    st.markdown("#### Explorer : quels profils font confiance, d'un seul coup d'œil")
    e1, e2 = st.columns(2)
    with e1:
        profil_e = st.selectbox("Profil", list(disponibles), format_func=disponibles.get, key="a3_explorer_profil")
    with e2:
        seuil = st.slider("Effectif minimal par case", 30, 300, 30, step=10, key="a3_explorer_seuil")
    colonnes = {}
    effectifs = {}
    for libelle, (colonne, modalites) in INDICATEURS.items():
        res = groupes_traduits(axe_3.part_par_groupe(df, colonne, modalites, profil_e, min_n=seuil))
        colonnes[libelle] = res.set_index("groupe")["pct"]
        effectifs[libelle] = res.set_index("groupe")["n"]
    carte = pd.DataFrame(colonnes)
    if profil_e == "Country":
        carte = carte.loc[pd.DataFrame(effectifs).max(axis=1).nlargest(15).index]
    elif profil_e in ORDRE_PROFIL:
        carte = carte.reindex([g for g in ORDRE_PROFIL[profil_e] if g in carte.index])
    if carte.dropna(how="all").empty:
        st.info("Aucun groupe n'atteint l'effectif minimal choisi.")
    else:
        fig = px.imshow(carte, text_auto=".0f", aspect="auto", zmin=0, zmax=100,
                        color_continuous_scale=[[0, "#F6F3FF"], [0.5, "#9875E5"], [1, "#2B1757"]],
                        labels=dict(x="", y="", color="%"))
        fig.update_xaxes(side="top")
        fig.update_layout(height=max(320, 46 * len(carte) + 120), margin=dict(l=10, r=10, t=40, b=10))
        st.plotly_chart(style_figure(fig), key="a3_explorer_fig")
        st.caption(f"Population : répondants ({zone}) · Enquête 2026 · {MENTION}")
        st.caption("Répondants par indicateur dans les groupes affichés : " + " · ".join(
            f"{lib} : {fmt_n(pd.Series(eff).reindex(carte.index).sum())}" for lib, eff in effectifs.items()))
        maxi = carte.stack().idxmax()
        st.caption(f"Case la plus élevée : {maxi[1]} chez « {maxi[0]} » ({carte.loc[maxi]:.0f} %). "
                   f"Cases vides : moins de {seuil} répondants.")
        with st.expander("Voir les données (avec intervalles de confiance)"):
            lignes = []
            for libelle, (colonne, modalites) in INDICATEURS.items():
                r = groupes_traduits(axe_3.part_par_groupe(df, colonne, modalites, profil_e, min_n=seuil))
                lignes.append(r.assign(indicateur=libelle))
            st.dataframe(pd.concat(lignes).round(1).rename(columns={"pct": "%", "n": "Effectif"}), hide_index=True)

# ---------- Onglet 6 : à retenir ----------
with o6:
    bloc_retenir(
        [(f"{fav:.0f} %", "ont une opinion favorable de l'IA.", "#6841B8"),
         (f"{top['pct']:.0f} %", f"répondent « {top['modalité']} », la réponse la plus citée.", "#F39B38"),
         (f"{conf:.0f} %", "seulement lui font confiance sans condition.", "#6841B8")],
        f"L'IA est largement appréciée, mais la confiance reste conditionnée : "
        f"{cond:.0f} % ne lui font confiance que si la réponse est vérifiable.")
    pa = groupes_traduits(axe_3.part_par_groupe(df, "AITrust", axe_3.CONFIANCE, "Age")) if "Age" in df.columns else pd.DataFrame()
    if len(pa) >= 2:
        h, b = pa.sort_values("pct").iloc[-1], pa.sort_values("pct").iloc[0]
        etabli = b["IC haut"] < h["IC bas"]
        encadre(f"Selon l'âge, la confiance franche va de {b['pct']:.1f} % ({b['groupe']}) à {h['pct']:.1f} % "
                f"({h['groupe']}) : " + ("écart établi au seuil de 95 %." if etabli else "écart non établi.")
                + " Association, pas cause.")

# ---------- Méthode ----------
st.write("")
with st.expander("Méthode, population et limites"):
    st.markdown(f"- **Population** : {zone}, enquête 2026, répondants volontaires. {MENTION}")
    st.markdown("- **Questions** : `AITrust` (confiance dans les réponses), `AISentiment` (opinion), "
                "`AIComplex` (IA sur les tâches complexes), croisées avec `Age`, `OrgSize`, `Education`, `Country`.")
    st.markdown("- **Font confiance** : très confiants + plutôt confiants. **Sous condition** : « Confiant si vérifiable » "
                "et « Confiance limitée ». **Méfiance** : plutôt méfiants.")
    st.markdown("- **Bases** : répondants ayant répondu à la question ; « Je ne sais pas » et « Préfère ne pas répondre » "
                "sont exclus des comparaisons entre groupes.")
    st.markdown("- **Comparaisons** : groupes d'au moins 30 répondants (ou le seuil choisi dans « Explorer »), "
                "intervalles de confiance à 95 % (approximation normale). Un écart n'est dit établi que si les intervalles "
                "ne se chevauchent pas. Associations, pas causes.")
    st.markdown("- **Comparaison avec 2025** : non disponible. La question de confiance a changé de libellés entre les deux enquêtes.")
    st.markdown("**Contrôle du recodage** (une réponse non reconnue apparaît ici, elle n'est jamais perdue en silence)")
    st.dataframe(axe_3.controle_recodage(df), hide_index=True)
    st.markdown("**Règles de recodage**")
    regles = pd.DataFrame(
        [(question, motif, libelle) for question, liste in axe_3.RECODAGE.items() for motif, libelle in liste],
        columns=["question", "motif (regex sur la réponse)", "modalité"])
    st.dataframe(regles, hide_index=True)
