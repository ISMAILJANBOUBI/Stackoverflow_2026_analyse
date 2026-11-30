"""Axe 2 — Outils d'IA. Responsable : Badr BOUKH."""
import sys
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src import data, population  # noqa: E402
from src.axes import axe_2  # noqa: E402
from ui_style import appliquer, hero  # noqa: E402

VIOLET_PROFOND = "#2B1757"
VIOLET = "#6841B8"
VIOLET_2 = "#8D6DE0"
LAVANDE = "#B9A3EE"
ORANGE = "#E8925A"   # accent : France / Mistral
GRIS = "#9A93AD"
FREQ_COULEURS = {"Tous les jours": VIOLET_PROFOND, "Chaque semaine": VIOLET_2, "Mensuel ou rarement": "#D9C8FF"}
TOP = 10

st.set_page_config(page_title="Axe 2 · Outils d'IA", layout="wide")
appliquer()

st.markdown("""
<style>
.kpi {background:#fff;border-radius:18px;border-left:6px solid;padding:16px 18px;box-shadow:0 4px 18px rgba(75,31,143,.10);min-height:96px;}
.kpi-val {font-size:28px;font-weight:800;color:#2B1757;line-height:1.1;}
.kpi-lab {font-size:13px;color:#5b5470;}
.retenir-item {border-left:3px solid #8D6DE0;padding-left:12px;font-size:14px;color:#2B1757;line-height:1.5;margin-bottom:8px;}
.callout {background:#2B1757;color:#fff;border-radius:16px;padding:18px 20px;font-size:15px;line-height:1.6;}
.focus {background:#FFF4EC;border-left:5px solid #E8925A;border-radius:12px;padding:14px 18px;color:#2B1757;font-size:14px;line-height:1.5;}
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

france = st.sidebar.toggle("France seulement", key="a2_france")
df = population.filtrer_france(brut) if france else brut
zone = "France" if france else "Monde"
MENTION = population.MENTION_VOLONTAIRES
df_fr = population.filtrer_france(brut)
df_rdm = brut[brut[population.COLONNE_PAYS] != population.VALEUR_FRANCE]


# ---------------------------------------------------------------- aides d'affichage
def legende(colonne, n=None):
    n = int(df[colonne].notna().sum()) if n is None else n
    return population.Population(f"Répondants ({zone}) ayant répondu à la question", 2026, n).libelle()


def kpi(couleur, valeur, libelle):
    st.markdown(
        f'<div class="kpi" style="border-left-color:{couleur}">'
        f'<div class="kpi-val">{valeur}</div><div class="kpi-lab">{libelle}</div></div>',
        unsafe_allow_html=True)


def mise_en_page(fig, hauteur):
    fig.update_layout(margin=dict(l=10, r=40, t=10, b=10), height=hauteur,
                      plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                      font=dict(color=VIOLET_PROFOND), hoverlabel=dict(bgcolor="white"))
    fig.update_xaxes(gridcolor="#EEE9F8", zeroline=False)
    fig.update_yaxes(gridcolor="#EEE9F8", zeroline=False)
    return fig


def barres_h(table, x, y, couleurs=None, titre_x="% des répondants", hover=None):
    fig = px.bar(table, x=x, y=y, orientation="h", text=table[x].map(lambda v: f"{v:.0f} %"),
                 hover_data=hover)
    fig.update_traces(marker_color=couleurs or VIOLET, textposition="outside", cliponaxis=False,
                      marker_line_width=0)
    fig.update_yaxes(categoryorder="array", categoryarray=table[y][::-1].tolist(), title="")
    fig.update_xaxes(title=titre_x, ticksuffix=" %")
    return mise_en_page(fig, max(300, 38 * len(table) + 80))


def fig_role(carte, tailles, hauteur):
    """Matrice famille de rôles × outil -> heatmap (une cellule = % de la famille citant l'outil)."""
    lignes = [f"{f} <span style='color:{GRIS}'>· n = " + f"{tailles[f]:,}".replace(",", " ") + "</span>"
              for f in carte.index]
    fig = go.Figure(go.Heatmap(
        z=carte.values, x=[c.replace(" ", "<br>", 1) for c in carte.columns], y=lignes, zmin=0, zmax=100,
        colorscale=[[0, "#F4EFFF"], [0.5, VIOLET_2], [1, VIOLET_PROFOND]], showscale=False,
        text=[[f"{v:.0f}" for v in ligne] for ligne in carte.values], texttemplate="%{text} %",
        textfont=dict(size=12), xgap=2, ygap=2,
        hovertemplate="%{y}<br>%{x} : %{z:.1f} %<extra></extra>"))
    fig.update_yaxes(autorange="reversed", title="", gridcolor="rgba(0,0,0,0)")
    fig.update_xaxes(side="top", title="", tickangle=0, tickfont=dict(size=11), gridcolor="rgba(0,0,0,0)")
    return mise_en_page(fig, hauteur)


def fig_experience(exp, hauteur):
    """Séquence ordonnée de tranches d'expérience -> courbe avec IC 95 % (pas de taille de bulle)."""
    ticks = [t.split("(")[1].rstrip(")").replace(" et +", "+") + f"<br><span style='color:{GRIS}'>n = "
             + f"{n:,}".replace(",", " ") + "</span>" for t, n in zip(exp["tranche"], exp["n"])]
    bas = max(0, exp["IC bas"].min() - 8)
    haut = min(100, exp["IC haut"].max() + 8)
    fig = go.Figure(go.Scatter(
        x=ticks, y=exp["pct"], mode="lines+markers+text",
        line=dict(color=VIOLET, width=2.5), marker=dict(size=9, color=VIOLET, line=dict(color="white", width=1.5)),
        error_y=dict(type="data", symmetric=False, array=exp["IC haut"] - exp["pct"],
                     arrayminus=exp["pct"] - exp["IC bas"], color=LAVANDE, thickness=1.5, width=5),
        text=exp["pct"].map(lambda v: f"<b>{fmt(v)} %</b>"), textposition="top right", cliponaxis=False,
        customdata=exp[["n", "IC bas", "IC haut"]],
        hovertemplate="%{y:.1f} % (IC 95 % : %{customdata[1]:.1f}–%{customdata[2]:.1f})"
                      "<br>n = %{customdata[0]}<extra></extra>"))
    fig.update_yaxes(title="% quotidien", ticksuffix=" %", range=[bas, haut], nticks=5)
    fig.update_xaxes(title="", type="category", tickangle=0, tickfont=dict(size=11))
    return mise_en_page(fig, hauteur)


def fmt(v, dec=0):
    return f"{v:.{dec}f}".replace(".", ",")


def tableau(t):
    return t.round(1)


# ---------------------------------------------------------------- en-tête
hero("Axe 2", "Outils d'IA",
     "Quels outils d'IA les développeurs utilisent-ils vraiment, à quelle fréquence, lesquels "
     "les fidélisent — et en quoi la France se distingue-t-elle du reste du monde ?")
st.caption(f"Zone : {zone} · Enquête 2026 · {MENTION}")

# ---------------------------------------------------------------- indicateurs clés
quotidien, n_quot = axe_2.part_quotidienne(df, "AIFreq_1")
outils_code, n_code = axe_2.parts_multichoix(df, "AICodeAgentHaveWorkedWith", TOP)
nb_table, n_nb, mediane = axe_2.distribution_nb_outils(df)
pct_change, n_change, raisons = axe_2.changement_outil(df)
numero1 = outils_code.iloc[0] if len(outils_code) else None

k1, k2, k3, k4 = st.columns(4)
with k1:
    kpi(VIOLET, f"{fmt(quotidien)} %", "des utilisateurs d'assistants de code s'en servent chaque jour")
with k2:
    kpi(ORANGE, f'<span style="font-size:22px">{numero1["outil"]}</span>' if numero1 is not None else "—",
        f"assistant de code n°1 ({fmt(numero1['pct'])} % des répondants)" if numero1 is not None else "")
with k3:
    kpi("#3FAF7F", fmt(mediane), "outils d'IA utilisés par semaine (médiane)")
with k4:
    kpi(VIOLET_2, f"{fmt(pct_change)} %", "ont changé d'outil d'IA dans l'année")

st.write("")
r1, r2, r3 = st.columns(3)
r1.metric("Répondants dans le périmètre", f"{len(df):,}".replace(",", " "))
r2.metric("Ont répondu sur les assistants de code", f"{n_code:,}".replace(",", " "),
          f"{100 * n_code / max(len(df), 1):.0f} % du périmètre")
r3.metric("Répondants en France", f"{len(df_fr):,}".replace(",", " "))

st.write("")
o1, o2, o3, o4, o5 = st.tabs(["Usages", "Assistants de code", "Modèles & France", "Équipement & changements", "À retenir"])

# ---------------------------------------------------------------- onglet 1 : usages
with o1:
    st.markdown("#### À quelle fréquence les développeurs utilisent-ils chaque type d'outil ?")
    with st.container(border=True):
        freq = axe_2.frequence_par_type(df)
        freq["étiquette"] = freq["type"] + "  (n = " + freq["n_type"].map(lambda v: f"{v:,}".replace(",", " ")) + ")"
        fig = px.bar(freq, x="pct", y="étiquette", color="fréquence", orientation="h",
                     color_discrete_map=FREQ_COULEURS, category_orders={"fréquence": axe_2.ORDRE_FREQ},
                     text=freq["pct"].map(lambda v: f"{v:.0f} %" if v >= 6 else ""),
                     hover_data={"n": True, "n_type": True, "étiquette": False, "pct": ":.1f"})
        fig.update_traces(marker_line_color="white", marker_line_width=2, textfont_color="white")
        ordre = freq.drop_duplicates("type")["étiquette"].tolist()
        fig.update_yaxes(categoryorder="array", categoryarray=ordre[::-1], title="")
        fig.update_xaxes(title="% des utilisateurs de ce type d'outil", ticksuffix=" %", range=[0, 100])
        fig.update_layout(legend=dict(orientation="h", y=1.12, x=0, title=""))
        st.plotly_chart(mise_en_page(fig, 320), key="a2_freq")
        st.caption("Lecture : parmi les répondants qui utilisent un type d'outil, part qui l'utilise chaque jour, "
                   "chaque semaine ou plus rarement. Chaque barre a sa propre base (n). " + MENTION)
        with st.expander("Voir les données"):
            st.dataframe(tableau(freq.drop(columns="étiquette")), hide_index=True)
    st.info("Les assistants de code sont l'outil le plus ancré dans le quotidien : pour la plupart de leurs "
            "utilisateurs, ils font partie de la journée de travail, devant les chatbots généralistes.")

# ---------------------------------------------------------------- onglet 2 : assistants de code
with o2:
    c1, c2 = st.columns(2)
    with c1:
        with st.container(border=True):
            st.markdown(f"**Assistants de code les plus utilisés (top {TOP})**")
            st.plotly_chart(barres_h(outils_code, "pct", "outil", hover={"n": True}), key="a2_code")
            st.caption(legende("AICodeAgentHaveWorkedWith", n_code) + " Plusieurs réponses possibles.")
            with st.expander("Voir les données"):
                st.dataframe(tableau(outils_code), hide_index=True)
    with c2:
        with st.container(border=True):
            st.markdown("**Taux de fidélité : utilisateurs qui veulent continuer**")
            fid = axe_2.fidelite(df, "AICodeAgentHaveWorkedWith", "AICodeAgentAdmired", min_n=30)
            fid = fid[fid["outil"].isin(outils_code["outil"])].sort_values("% fidélité", ascending=False)
            fid["err_haut"] = fid["IC haut"] - fid["% fidélité"]
            fid["err_bas"] = fid["% fidélité"] - fid["IC bas"]
            fig = px.bar(fid, x="% fidélité", y="outil", orientation="h",
                         error_x="err_haut", error_x_minus="err_bas",
                         text=fid["% fidélité"].map(lambda v: f"{v:.0f} %"),
                         hover_data={"utilisateurs": True, "fidèles": True, "IC bas": ":.1f", "IC haut": ":.1f",
                                     "err_haut": False, "err_bas": False})
            fig.update_traces(marker_color=VIOLET_2, textposition="inside", insidetextanchor="start",
                              textfont_color="white", error_x_color=VIOLET_PROFOND)
            fig.update_yaxes(categoryorder="array", categoryarray=fid["outil"][::-1].tolist(), title="")
            fig.update_xaxes(title="% des utilisateurs qui veulent continuer (6 prochains mois)", ticksuffix=" %")
            st.plotly_chart(mise_en_page(fig, max(300, 38 * len(fid) + 80)), key="a2_fid")
            st.caption("Fidélité = « utilisé l'an passé ET veut l'utiliser » ÷ « utilisé l'an passé ». "
                       "Trait noir : intervalle de confiance à 95 %. Outils du top 10 ayant au moins 30 utilisateurs.")
            with st.expander("Voir les données"):
                st.dataframe(tableau(fid.drop(columns=["err_haut", "err_bas"])), hide_index=True)

    with st.container(border=True):
        st.markdown("**Usage et fidélité : quels outils sont à la fois répandus et appréciés ?**")
        nuage = fid.sort_values("% usage")
        fig = px.scatter(nuage, x="% usage", y="% fidélité", size="utilisateurs", text="outil",
                         size_max=48, hover_data={"utilisateurs": True, "outil": False})
        fig.update_traces(marker=dict(color=VIOLET, opacity=0.75, line=dict(color="white", width=2)),
                          textposition=[("top center", "bottom center", "middle right")[i % 3] for i in range(len(nuage))])
        fig.add_hline(y=fid["% fidélité"].median(), line_dash="dot", line_color=GRIS,
                      annotation_text="fidélité médiane", annotation_position="bottom right")
        fig.update_xaxes(title="% des répondants qui l'utilisent", ticksuffix=" %")
        fig.update_yaxes(title="% de fidélité", ticksuffix=" %")
        st.plotly_chart(mise_en_page(fig, 420), key="a2_scatter")
        st.caption("Taille des bulles : nombre d'utilisateurs. En haut à droite : outils à la fois très répandus "
                   "et qui retiennent leurs utilisateurs. " + MENTION)

    # ------------------------------------------------ rôle (matrice -> heatmap) et expérience (séquence -> courbe)
    st.markdown("#### Selon le rôle et l'expérience")
    carte, tailles = axe_2.outils_par_role(df, top=6, min_n=30)
    exp = axe_2.quotidien_par_experience(df)
    hauteur = 34 * max(len(carte), 4) + 90          # même hauteur pour les deux graphiques côte à côte
    c1, c2 = st.columns([1.5, 1])
    with c1:
        with st.container(border=True):
            st.markdown("**Assistants de code cités, par famille de rôles**")
            if carte.empty:
                st.info("Effectifs trop faibles pour comparer les rôles sur ce périmètre.")
            else:
                st.plotly_chart(fig_role(carte, tailles, hauteur), key="a2_role")
                st.caption("Lecture : % de la famille (ligne) qui cite l'outil (colonne) ; plusieurs réponses "
                           "possibles. Familles regroupées par nos soins (colonne Role), < 30 répondants écartées.")
    with c2:
        with st.container(border=True):
            st.markdown("**Usage quotidien selon l'expérience**")
            if exp.empty:
                st.info("Effectifs trop faibles sur ce périmètre.")
            else:
                st.plotly_chart(fig_experience(exp, hauteur), key="a2_exp")
                st.caption("Base : utilisateurs d'assistants de code (AIFreq_1). Barres : IC 95 %. "
                           "Axe vertical resserré sur les valeurs. Tranches YearsCode de l'axe 5.")
    st.caption(MENTION)
    with st.expander("Voir les données (rôle et expérience)"):
        d1, d2 = st.columns([1.5, 1])
        if not carte.empty:
            d1.dataframe(carte.round(1).assign(**{"Répondants": tailles}))
        if not exp.empty:
            d2.dataframe(exp.round(1), hide_index=True)

# ---------------------------------------------------------------- onglet 3 : modèles & France
with o3:
    c1, c2 = st.columns(2)
    llm, n_llm = axe_2.parts_multichoix(df, "LLMHaveWorkedWith", TOP)
    with c1:
        with st.container(border=True):
            st.markdown("**Fournisseurs de modèles (LLM) utilisés au travail**")
            couleurs = [ORANGE if o == "Mistral AI" else VIOLET for o in llm["outil"]]
            st.plotly_chart(barres_h(llm, "pct", "outil", couleurs=couleurs, hover={"n": True}), key="a2_llm")
            st.caption(legende("LLMHaveWorkedWith", n_llm) + " Plusieurs réponses possibles. "
                       "En orange : Mistral AI, seul fournisseur français.")
            with st.expander("Voir les données"):
                st.dataframe(tableau(llm), hide_index=True)
    with c2:
        with st.container(border=True):
            st.markdown("**France vs reste du monde : fournisseurs de modèles**")
            top_llm = axe_2.parts_multichoix(brut, "LLMHaveWorkedWith", 8)[0]["outil"].tolist()
            if "Mistral AI" not in top_llm:
                top_llm.append("Mistral AI")
            comp = axe_2.comparer_zones(df_fr, df_rdm, "LLMHaveWorkedWith", top_llm)
            ecarts = axe_2.ecarts_etablis(comp).sort_values("% France")
            fig = go.Figure()
            for _, l in ecarts.iterrows():
                fig.add_shape(type="line", x0=l["% Reste du monde"], x1=l["% France"], y0=l["outil"], y1=l["outil"],
                              line=dict(color="#D9C8FF", width=4))
            for z, coul in (("Reste du monde", GRIS), ("France", ORANGE)):
                sous = comp[comp["zone"] == z].set_index("outil").loc[ecarts["outil"]]
                fig.add_trace(go.Scatter(
                    x=sous["pct"], y=sous.index, mode="markers", name=f"{z} (n = {int(sous['n_zone'].iloc[0]):,})".replace(",", " "),
                    marker=dict(size=13, color=coul, line=dict(color="white", width=2)),
                    error_x=dict(type="data", symmetric=False, array=sous["IC haut"] - sous["pct"],
                                 arrayminus=sous["pct"] - sous["IC bas"], color=coul, thickness=1.5, width=0),
                    hovertemplate="%{y} · " + z + " : %{x:.1f} %<extra></extra>"))
            fig.update_xaxes(title="% des répondants (France / reste du monde)", ticksuffix=" %")
            fig.update_yaxes(title="")
            fig.update_layout(legend=dict(orientation="h", y=1.1, x=0))
            st.plotly_chart(mise_en_page(fig, 420), key="a2_llm_fr")
            st.caption("Points : part des répondants ; traits fins : intervalle de confiance à 95 %. "
                       "Les deux zones sont indépendantes (la France est exclue du « reste du monde »).")
            with st.expander("Voir les écarts"):
                st.dataframe(tableau(ecarts.sort_values("écart (pts)", ascending=False)), hide_index=True)

    mistral = ecarts.set_index("outil").loc["Mistral AI"]
    google = ecarts.set_index("outil").loc["Google AI"] if "Google AI" in ecarts["outil"].values else None
    texte = (f"<b>Le cas Mistral AI.</b> En France, {fmt(mistral['% France'])} % des répondants utilisent des modèles "
             f"Mistral AI, contre {fmt(mistral['% Reste du monde'])} % dans le reste du monde "
             f"(écart de {fmt(mistral['écart (pts)'])} points, "
             f"{'statistiquement établi' if mistral['écart établi'] else 'non établi'} au seuil de 95 %).")
    if google is not None and google["écart établi"]:
        texte += (f" À l'inverse, Google AI y est moins présent ({fmt(google['% France'])} % contre "
                  f"{fmt(google['% Reste du monde'])} %).")
    st.markdown(f'<div class="focus">{texte} Il s\'agit d\'une association observée chez des répondants '
                f'volontaires, pas d\'une mesure du marché.</div>', unsafe_allow_html=True)

    st.write("")
    with st.container(border=True):
        st.markdown("**France vs reste du monde : assistants de code**")
        top_code = axe_2.parts_multichoix(brut, "AICodeAgentHaveWorkedWith", 8)[0]["outil"].tolist()
        if "Mistral Vibe" not in top_code:
            top_code.append("Mistral Vibe")
        comp_c = axe_2.comparer_zones(df_fr, df_rdm, "AICodeAgentHaveWorkedWith", top_code)
        fig = px.bar(comp_c, x="pct", y="outil", color="zone", barmode="group", orientation="h",
                     color_discrete_map={"France": ORANGE, "Reste du monde": GRIS},
                     text=comp_c["pct"].map(lambda v: f"{v:.0f} %"),
                     hover_data={"IC bas": ":.1f", "IC haut": ":.1f", "n_zone": True})
        fig.update_traces(textposition="outside", cliponaxis=False, marker_line_color="white", marker_line_width=2)
        fig.update_yaxes(categoryorder="array", categoryarray=top_code[::-1], title="")
        fig.update_xaxes(title="% des répondants", ticksuffix=" %")
        fig.update_layout(legend=dict(orientation="h", y=1.08, x=0, title=""))
        st.plotly_chart(mise_en_page(fig, 480), key="a2_code_fr")
        ec = axe_2.ecarts_etablis(comp_c)
        etablis = ec[ec["écart établi"]]
        st.caption("Écarts établis au seuil de 95 % : " + (", ".join(
            f"{o} ({'+' if e > 0 else ''}{fmt(e)} pts)" for o, e in zip(etablis["outil"], etablis["écart (pts)"]))
            if len(etablis) else "aucun") + ".")

# ---------------------------------------------------------------- onglet 4 : équipement & changements
with o4:
    c1, c2 = st.columns(2)
    with c1:
        with st.container(border=True):
            st.markdown("**Combien d'outils d'IA par semaine ?**")
            fig = px.bar(nb_table, x="classe", y="pct", text=nb_table["pct"].map(lambda v: f"{v:.0f} %"),
                         hover_data={"n": True})
            fig.update_traces(marker_color=VIOLET, textposition="outside", cliponaxis=False)
            fig.update_xaxes(title="Nombre d'outils distincts utilisés dans une semaine type", type="category")
            fig.update_yaxes(title="% des répondants", ticksuffix=" %")
            st.plotly_chart(mise_en_page(fig, 360), key="a2_nb")
            st.caption(legende("AIToolCount", n_nb) + f" Médiane : {fmt(mediane)} outils. "
                       f"Réponses non entières ou supérieures à {axe_2.MAX_OUTILS} écartées.")
    with c2:
        with st.container(border=True):
            st.markdown("**Pourquoi change-t-on d'outil ?**")
            st.plotly_chart(barres_h(raisons, "pct", "raison", titre_x="% de ceux qui ont changé d'outil",
                                     hover={"n": True}), key="a2_switch")
            st.caption(f"{fmt(pct_change)} % des {n_change:,} répondants ont changé d'outil dans l'année. ".replace(",", " ")
                       + "Base du graphique : ceux qui ont changé. " + MENTION)

# ---------------------------------------------------------------- onglet 5 : à retenir
with o5:
    st.markdown("#### À retenir")
    fid_tri = fid.sort_values("% fidélité", ascending=False)
    fid_top = fid_tri.iloc[0] if len(fid_tri) else None
    fid_bas = fid_tri.iloc[-1] if len(fid_tri) else None
    raison1 = raisons.iloc[0] if len(raisons) else None
    points = [
        f"{fmt(quotidien)} % des utilisateurs d'assistants de code s'en servent tous les jours : l'outil est "
        f"intégré au quotidien, pas seulement testé.",
        f"Le marché est concentré : {outils_code.iloc[0]['outil']} ({fmt(outils_code.iloc[0]['pct'])} %) et "
        f"{outils_code.iloc[1]['outil']} ({fmt(outils_code.iloc[1]['pct'])} %) dominent les assistants de code.",
    ]
    if fid_top is not None:
        points.append(f"Être utilisé ne veut pas dire être apprécié : {fid_top['outil']} retient "
                      f"{fmt(fid_top['% fidélité'])} % de ses utilisateurs, {fid_bas['outil']} seulement "
                      f"{fmt(fid_bas['% fidélité'])} %.")
    points.append(f"Les développeurs combinent les outils (médiane : {fmt(mediane)} par semaine) et en changent : "
                  f"{fmt(pct_change)} % l'ont fait dans l'année"
                  + (f", d'abord pour « {raison1['raison'].lower()} » ({fmt(raison1['pct'])} %)." if raison1 is not None else "."))
    points.append(f"Spécificité française : Mistral AI est cité par {fmt(mistral['% France'])} % des répondants "
                  f"en France contre {fmt(mistral['% Reste du monde'])} % ailleurs.")
    for p in points:
        st.markdown(f'<div class="retenir-item">{p}</div>', unsafe_allow_html=True)
    st.write("")
    st.markdown(
        '<div class="callout">Pour le commanditaire : l\'outil d\'IA est devenu un équipement standard du développeur, '
        'mais le choix reste mouvant — les utilisateurs comparent, combinent et changent d\'outil d\'abord pour la '
        'qualité des réponses. En France, un acteur national (Mistral AI) occupe une place nettement plus forte '
        'qu\'ailleurs, ce qui peut compter dans un choix d\'outillage (souveraineté, conformité).</div>',
        unsafe_allow_html=True)

# ---------------------------------------------------------------- méthode
st.write("")
with st.expander("Méthode, population et limites"):
    st.markdown(f"- **Population** : {zone}, enquête Stack Overflow 2026, répondants volontaires. {MENTION}")
    st.markdown("- **Colonnes** : `AIFreq_1` à `AIFreq_4` (fréquence par type d'outil), "
                "`AICodeAgentHaveWorkedWith` / `AICodeAgentAdmired` (assistants de code), `LLMHaveWorkedWith` "
                "(fournisseurs de modèles), `AIToolCount` (nombre d'outils), `AIToolSwitch` (changement d'outil).")
    st.markdown("- **Bases** : chaque pourcentage est calculé sur les répondants ayant répondu à la question "
                "concernée (n indiqué sous chaque graphique). Questions à choix multiples : les totaux dépassent 100 %.")
    st.markdown("- **Fidélité** : la colonne « Admired » de l'enquête correspond à « utilisé l'an passé ET veut "
                "l'utiliser dans les 6 prochains mois » ; on la rapporte au nombre d'utilisateurs de l'outil.")
    st.markdown("- **Intervalles de confiance** : à 95 %, méthode de Wilson. Un écart n'est dit « établi » que si "
                "les intervalles des deux groupes ne se chevauchent pas (critère prudent).")
    st.markdown("- **France vs reste du monde** : deux populations disjointes. Les « Other » (réponses libres) sont exclus.")
    st.markdown(f"- **Nombre d'outils** : saisie libre ; on ne garde que les entiers de 0 à {axe_2.MAX_OUTILS}.")
    st.markdown("- **Limite** : l'intention « veut utiliser » n'a pas été posée au même nombre de personnes que "
                "l'usage ; on ne compare donc pas directement les deux parts.")
