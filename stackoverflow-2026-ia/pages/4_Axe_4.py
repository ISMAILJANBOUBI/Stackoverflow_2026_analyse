"""Axe 4 — Utilité perçue et freins : vues et filtres (Streamlit).

Toute la logique de calcul est dans src/axes/axe_4.py ; cette page ne fait qu'appeler
ces fonctions, traduire les libellés, dessiner les figures et afficher la population.
"""
import sys
from pathlib import Path

import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src import data, population  # noqa: E402
from src.axes import axe_4  # noqa: E402
from src.theme import perimetre_france, appliquer_theme, entete, carte_kpi, style_figure, bloc_retenir  # noqa: E402

VIOLET, VIOLET_FONCE, VIOLET_2, LAVANDE, ORANGE, ORANGE_FONCE, GRIS = (
    "#6841B8", "#2B1757", "#8D6DE0", "#C1AFE8", "#F3A348", "#E47B55", "#D9D5E2")
# Même code couleur que les autres axes : violets = positif, oranges = négatif, gris = neutre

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
A_ECARTER = {"Je ne sais pas", "Préfère ne pas répondre"}
ORDRE_PROFIL = {
    "Age": ["Moins de 18 ans", "18-24 ans", "25-34 ans", "35-44 ans", "45-54 ans", "55-64 ans", "65 ans et plus"],
    "OrgSize": ["Moi seul (freelance)", "Moins de 20 salariés", "20 à 99 salariés", "100 à 499 salariés",
                "500 à 999 salariés", "1 000 à 4 999 salariés", "5 000 à 9 999 salariés", "10 000 salariés ou plus"],
    "Expérience": axe_4.ORDRE_EXPERIENCE,
}
PROFILS = {"Expérience": "Expérience en programmation", "Age": "Âge", "OrgSize": "Taille de l'organisation",
           "Education": "Niveau d'études", "Industry": "Secteur", "WorkSetting": "Mode de travail",
           "Country": "Pays"}

st.set_page_config(page_title="Axe 4 · Utilité et freins", page_icon="◆", layout="wide")
appliquer_theme()


# ---------------------------------------------------------------- données (cache)
@st.cache_data(show_spinner="Chargement de l'enquête…")
def charger():
    return data.charger_reponses(2026)


try:
    brut = charger()
except (FileNotFoundError, ValueError) as erreur:
    st.error(str(erreur))
    st.stop()

# ---------------------------------------------------------------- filtres (session)
france = perimetre_france()  # partagé avec les autres pages via st.session_state["perimetre_france"]
df = population.filtrer_france(brut) if france else brut
zone = "France" if france else "Monde"
exclure_na = st.sidebar.toggle(
    "Exclure « Non applicable »", value=True, key="a4_exclure_na",
    help="Activé : l'utilité d'une tâche est calculée seulement sur ceux qui font cette tâche.")


# ---------------------------------------------------------------- aides d'affichage
def fr(v):
    return TRAD.get(str(v), str(v))


def fmt(v, suffixe=" %"):
    return "—" if v != v else f"{v:.0f}{suffixe}"  # v != v : NaN


def fmt_n(n):
    return f"{int(n):,}".replace(",", " ")


def legende(qui, n):
    """Population sous chaque figure : qui, quelle année, combien de répondants."""
    st.caption(population.Population(f"{qui} ({zone})", 2026, int(n)).libelle())


HAUTEUR = 340  # hauteur commune des figures : deux figures côte à côte tiennent sur un écran


def compacter(fig, hauteur=HAUTEUR, legende_bas=False):
    """Marges serrées et hauteur fixe pour que chaque onglet tienne sur une page."""
    fig.update_layout(height=hauteur, margin=dict(l=10, r=10, t=10, b=10))
    if legende_bas:
        fig.update_layout(legend=dict(orientation="h", y=-0.18, x=0, title="", font=dict(size=11)))
    return style_figure(fig)


def radar_utilite(u):
    """Radar : une branche par tâche, rayon = % utile. On voit d'un coup d'œil la « forme » de l'utilité."""
    u = u.set_index("tâche").reindex([t for t in axe_4.TACHES.values() if t in set(u["tâche"])]).reset_index()
    r, theta = list(u["% utile"]) + [u["% utile"].iloc[0]], list(u["tâche"]) + [u["tâche"].iloc[0]]
    fig = go.Figure(go.Scatterpolar(r=r, theta=theta, mode="lines+markers+text", fill="toself",
                                    text=[f"{v:.0f} %" for v in r[:-1]] + [""], textposition="top center",
                                    line=dict(color=VIOLET, width=2.5), marker=dict(size=8, color=VIOLET_FONCE),
                                    fillcolor="rgba(104,65,184,0.22)",
                                    hovertemplate="%{theta} : %{r:.1f} % utile<extra></extra>"))
    fig.update_layout(showlegend=False, polar=dict(
        bgcolor="rgba(0,0,0,0)",
        radialaxis=dict(range=[0, 100], ticksuffix=" %", tickfont=dict(size=9), gridcolor="#EAE3F7"),
        angularaxis=dict(tickfont=dict(size=11), gridcolor="#EAE3F7")))
    fig = compacter(fig)
    fig.update_layout(margin=dict(l=60, r=60, t=25, b=25))
    return fig


def carte_chaleur(detail, ordre_lignes, ordre_colonnes, echelle):
    """Carte de chaleur tâche × réponse : chaque ligne totalise 100 %."""
    pivot = detail.pivot(index="tâche", columns="modalité", values="pct")
    pivot = pivot.reindex(index=ordre_lignes, columns=[c for c in ordre_colonnes if c in pivot.columns])
    fig = px.imshow(pivot, text_auto=".0f", aspect="auto", color_continuous_scale=echelle,
                    labels=dict(x="", y="", color="%"))
    fig.update_xaxes(side="top", tickfont=dict(size=10))
    fig.update_layout(coloraxis_showscale=False)
    return compacter(fig)


def barres_divergentes(s):
    """Satisfaction : dégradée à gauche (orange), améliorée à droite (violet), losange = solde."""
    s = s.sort_values("solde")
    fig = go.Figure()
    fig.add_bar(y=s["tâche"], x=-s["% dégradée"], orientation="h", name="Dégradée", marker_color=ORANGE_FONCE,
                text=s["% dégradée"].map(lambda v: f"{v:.0f}"), textposition="inside",
                customdata=s["% dégradée"], hovertemplate="%{y} : %{customdata:.1f} % dégradée<extra></extra>")
    fig.add_bar(y=s["tâche"], x=s["% améliorée"], orientation="h", name="Améliorée", marker_color=VIOLET,
                text=s["% améliorée"].map(lambda v: f"{v:.0f}"), textposition="inside",
                hovertemplate="%{y} : %{x:.1f} % améliorée<extra></extra>")
    fig.add_scatter(x=s["solde"], y=s["tâche"], mode="markers", name="Solde",
                    marker=dict(symbol="diamond", size=11, color="#FFFFFF", line=dict(color=VIOLET_FONCE, width=2)),
                    hovertemplate="%{y} : solde %{x:+.0f} pts<extra></extra>")
    fig.update_layout(barmode="relative", bargap=0.35)
    fig.add_vline(x=0, line_color=VIOLET_FONCE, line_width=1)
    fig.update_xaxes(tickvals=[-40, -20, 0, 20, 40, 60, 80], ticktext=["40", "20", "0", "20", "40", "60", "80"],
                     title="← % dégradée · % améliorée →")
    fig.update_yaxes(title="")
    return compacter(fig, legende_bas=True)


def treemap_erreurs(e):
    """Erreurs coûteuses : surface proportionnelle au nombre de citations, couleur = part des répondants."""
    fig = px.treemap(e, path=["erreur"], values="n", color="pct", custom_data=["pct"],
                     color_continuous_scale=["#FBE3D6", ORANGE, ORANGE_FONCE])
    fig.update_traces(texttemplate="<b>%{label}</b><br>%{customdata[0]:.0f} %", textfont=dict(size=13),
                      hovertemplate="%{label}<br>%{customdata[0]:.1f} % des répondants<extra></extra>",
                      root_color="rgba(0,0,0,0)", marker=dict(line=dict(color="#FFFFFF", width=2)))
    fig.update_layout(coloraxis_showscale=False)
    fig = compacter(fig)
    fig.update_layout(margin=dict(l=0, r=0, t=0, b=0))
    return fig


def sucette(t, x, y, ordre=None, couleur=VIOLET):
    """Graphique « sucette » : tige jusqu'à la valeur, point, et intervalle de confiance à 95 %."""
    if ordre:
        categories = [g for g in ordre if g in set(t[y])][::-1]
    else:
        categories = t.sort_values(x)[y].tolist()
    fig = go.Figure()
    for g, v in zip(t[y], t[x]):
        fig.add_shape(type="line", x0=0, x1=v, y0=g, y1=g, line=dict(color=LAVANDE, width=3))
    fig.add_scatter(x=t[x], y=t[y], mode="markers+text", text=t[x].map(lambda v: f"{v:.0f} %"),
                    textposition="top center", textfont=dict(size=10, color=VIOLET_FONCE),
                    marker=dict(size=15, color=couleur, line=dict(color="#FFFFFF", width=2)),
                    error_x=dict(type="data", symmetric=False, array=t["IC haut"] - t[x],
                                 arrayminus=t[x] - t["IC bas"], color=VIOLET_FONCE, thickness=1.2, width=5),
                    customdata=t["n_groupe"], showlegend=False,
                    hovertemplate="%{y} : %{x:.1f} % (%{customdata} répondants)<extra></extra>")
    fig.update_yaxes(categoryorder="array", categoryarray=categories, title="")
    fig.update_xaxes(range=[0, 100], ticksuffix=" %", title="")
    return compacter(fig, hauteur=min(420, max(260, 36 * len(t) + 70)))


def voir_donnees(t):
    with st.expander("Voir les données"):
        st.dataframe(t.round(1), hide_index=True)


# ---------------------------------------------------------------- calculs de la page
utilite = axe_4.synthese_utilite(df, exclure_na)
satisfaction = axe_4.synthese_satisfaction(df)
erreurs, n_disruption = axe_4.erreurs_couteuses(df)
pct_evite, n_avoid = axe_4.part_evite(df)
cause = axe_4.ia_cause_travail(df)
n_impact = axe_4.effectif_matrice(df, "AIImpact", axe_4.TACHES)
n_sat = axe_4.effectif_matrice(df, "AISat", axe_4.TACHES)

if utilite["n_tâche"].sum() == 0:
    st.warning("Aucune réponse sur l'utilité de l'IA dans ce périmètre.")
    st.stop()

plus_utile, moins_utile = utilite.iloc[0], utilite.iloc[-1]
frein_1 = erreurs.iloc[0] if len(erreurs) else None

# ---------------------------------------------------------------- en-tête et indicateurs
entete("AXE 4 · ANALYSE 2026", "Axe 4 : Utilité perçue et freins",
       "À quoi l'IA sert-elle vraiment aux développeurs, et qu'est-ce qui les freine ?")
st.caption(f"Zone : {zone} · Enquête 2026 · {population.MENTION_VOLONTAIRES}")

k1, k2, k3, k4 = st.columns(4)
with k1:
    carte_kpi("Tâche où l'IA sert le plus", fmt(plus_utile["% utile"]),
              f"{plus_utile['tâche']} : utile ou très utile", VIOLET)
with k2:
    carte_kpi("Tâche où elle sert le moins", fmt(moins_utile["% utile"]),
              f"{moins_utile['tâche']} : utile ou très utile", ORANGE)
with k3:
    carte_kpi("Frein n°1", fmt(frein_1["pct"]) if frein_1 is not None else "—",
              f"citent « {frein_1['erreur'].lower()} »" if frein_1 is not None else "", ORANGE_FONCE)
with k4:
    carte_kpi("Disent éviter l'IA", fmt(pct_evite), "au travail ou en formation, pour une raison au moins", "#9875E5")

st.write("")
o1, o2, o3, o4, o5, o6 = st.tabs(["Utilité par tâche", "Utilité et satisfaction", "Freins",
                                  "Selon le profil", "France vs reste du monde", "À retenir"])

# ================================================================ 1. utilité
with o1:
    st.markdown("#### Pour quelles tâches l'IA est-elle jugée utile ?")
    ordre = utilite["tâche"].tolist()
    c1, c2 = st.columns([1, 1.15])
    with c1:
        with st.container(border=True):
            st.markdown("**% qui jugent l'IA utile ou très utile**")
            st.plotly_chart(radar_utilite(utilite), key="a4_radar")
            legende("Répondants ayant évalué au moins une tâche", n_impact)
    with c2:
        with st.container(border=True):
            st.markdown("**Détail des réponses** (chaque ligne totalise 100 %)")
            detail = axe_4.utilite_par_tache(df, exclure_na)
            st.plotly_chart(carte_chaleur(detail, ordre, axe_4.ORDRE_UTILITE, ["#F6F3FF", VIOLET_2, VIOLET_FONCE]),
                            key="a4_chaleur")
            legende("Répondants ayant évalué au moins une tâche", n_impact)
    st.markdown(f"**Lecture** : l'IA est jugée utile surtout pour {plus_utile['tâche'].lower()} "
                f"({plus_utile['% utile']:.0f} %), beaucoup moins pour {moins_utile['tâche'].lower()} "
                f"({moins_utile['% utile']:.0f} %). "
                + ("Base de chaque tâche : ceux qui la pratiquent (« Non applicable » exclu)."
                   if exclure_na else "Base : tous les répondants, « Non applicable » compris."))
    voir_donnees(utilite)

# ================================================================ 2. satisfaction
with o2:
    st.markdown("#### Utile, est-ce aussi plus agréable ?")
    c1, c2 = st.columns([1.15, 1])
    with c1:
        with st.container(border=True):
            st.markdown("**Effet de l'IA sur la satisfaction, par tâche**")
            st.plotly_chart(barres_divergentes(satisfaction), key="a4_sat")
            legende("Répondants ayant évalué au moins une tâche", n_sat)
    with c2:
        with st.container(border=True):
            st.markdown("**Utilité perçue et solde de satisfaction**")
            nuage = axe_4.utilite_vs_satisfaction(df, exclure_na)
            fig = px.scatter(nuage, x="% utile", y="solde", text="tâche", size="n_tâche utilité", size_max=26,
                             hover_data={"n_tâche utilité": True, "n_tâche satisfaction": True})
            fig.update_traces(marker=dict(color=VIOLET, opacity=0.8, line=dict(color="#FFFFFF", width=1)),
                              textposition="top center", textfont=dict(size=10))
            fig.add_hline(y=0, line_dash="dot", line_color=GRIS)
            fig.update_xaxes(title="% utile ou très utile", ticksuffix=" %")
            fig.update_yaxes(title="Solde de satisfaction (pts)")
            st.plotly_chart(compacter(fig), key="a4_nuage")
            legende("Répondants ayant évalué au moins une tâche", min(n_impact, n_sat))
    top_sat = satisfaction.iloc[0]
    impl = satisfaction.set_index("tâche")["% dégradée"].get("Implémentation", float("nan"))
    st.markdown(f"**Lecture** : meilleur solde pour {top_sat['tâche'].lower()} ({top_sat['solde']:+.0f} pts). "
                f"En implémentation, {impl:.0f} % voient pourtant leur satisfaction dégradée : utile ne veut pas "
                "forcément dire plus agréable. Losange = solde ; taille des bulles = nombre de répondants. "
                "Ce sont des associations, pas des causes.")
    voir_donnees(satisfaction)

# ================================================================ 3. freins
with o3:
    st.markdown("#### Qu'est-ce qui freine les développeurs ?")
    c1, c2 = st.columns([1.35, 1])
    with c1:
        with st.container(border=True):
            st.markdown("**Erreurs de l'IA qui ont coûté le plus de temps**")
            if erreurs.empty:
                st.info("Pas de réponse dans ce périmètre.")
            else:
                st.plotly_chart(treemap_erreurs(erreurs), key="a4_erreurs")
                legende("Répondants à la question sur les erreurs de l'IA", n_disruption)
                st.caption("Choix multiples : le total dépasse 100 %. Surface = nombre de citations.")
    with c2:
        with st.container(border=True):
            st.markdown("**Pourquoi certains évitent l'IA**")
            raisons, n_evitent = axe_4.raisons_evitement(df)
            if n_evitent == 0:
                st.info("Pas de réponse dans ce périmètre.")
            else:
                fig = px.pie(raisons, names="réponse", values="n", hole=0.62,
                             color_discrete_sequence=[ORANGE_FONCE, ORANGE, VIOLET, "#9272D2", LAVANDE, GRIS])
                fig.update_traces(textinfo="percent", textposition="inside", sort=False)
                fig.add_annotation(text=f"<b>{fmt(pct_evite)}</b><br>disent<br>l'éviter", x=0.5, y=0.5,
                                   xref="paper", yref="paper", showarrow=False, font=dict(size=14, color=VIOLET_FONCE))
                st.plotly_chart(compacter(fig, legende_bas=True), key="a4_evite")
                legende("Répondants qui évitent l'IA", n_evitent)
    with st.container(border=True):
        g, d = st.columns([1, 3])
        with g:
            st.markdown("**L'IA rend-elle le travail plus facile ou plus difficile ?**")
            sens = st.radio("Facteurs", ["plus facile", "plus difficile"], key="a4_sens",
                            help="Le répondant choisit le facteur qui a le plus changé son travail, "
                                 "puis dit si l'IA y est pour quelque chose.")
            pct_c, n_c = cause["facile" if sens == "plus facile" else "difficile"]
            st.metric(f"IA impliquée (travail {sens})", fmt(pct_c))
        with d:
            role = axe_4.role_ia(df, "facile" if sens == "plus facile" else "difficile")
            role = role[role["n_facteur"] >= axe_4.SEUIL_MIN]
            if role.empty:
                st.info("Aucun facteur n'atteint 30 répondants dans ce périmètre.")
            else:
                fig = go.Figure()
                fig.add_bar(y=role["facteur"], x=role["% raison principale"], orientation="h",
                            name="L'IA est la raison principale", marker_color=VIOLET_FONCE)
                fig.add_bar(y=role["facteur"], x=role["% a contribué"], orientation="h",
                            name="L'IA a contribué", marker_color=LAVANDE)
                fig.update_layout(barmode="stack", bargap=0.3)
                fig.update_yaxes(categoryorder="array", categoryarray=role["facteur"][::-1].tolist(), title="")
                fig.update_xaxes(ticksuffix=" %", range=[0, 100], title="")
                st.plotly_chart(compacter(fig, hauteur=280, legende_bas=True), key="a4_role")
                legende(f"Répondants ayant indiqué ce qui a rendu leur travail {sens}", n_c)
    with st.expander("Voir les données des freins"):
        st.dataframe(erreurs.round(1), hide_index=True)
        if n_evitent:
            st.dataframe(raisons.round(1), hide_index=True)
        if not role.empty:
            st.dataframe(role.round(1), hide_index=True)

# ================================================================ 4. profils
with o4:
    st.markdown("#### L'utilité perçue et les freins varient-ils selon le profil ?")
    with st.container(border=True):
        indicateurs = axe_4.indicateurs_disponibles(df)
        c1, c2, c3 = st.columns([2, 1.3, 1])
        cle = c1.selectbox("Indicateur", list(indicateurs), format_func=indicateurs.get, key="a4_indicateur")
        disponibles = {k: v for k, v in PROFILS.items()
                       if (k == "Expérience" and "YearsCode" in df.columns) or k in df.columns}
        profil = c2.selectbox("Profil", list(disponibles), format_func=disponibles.get, key="a4_profil")
        min_n = c3.slider("Effectif minimal par groupe", 30, 300, 30, 10, key="a4_min_n")

        groupe = axe_4.tranche_experience(df) if profil == "Expérience" else df[profil].map(fr).where(df[profil].notna())
        t = axe_4.indicateur_par_groupe(df, cle, groupe, min_n)
        t = t[~t["groupe"].isin(A_ECARTER)]
        if profil in ("Country", "Industry"):
            t = t.nlargest(12, "n_groupe")
        if len(t) == 0:
            st.info(f"Aucun groupe n'atteint {min_n} répondants. Baissez l'effectif minimal ou passez au périmètre Monde.")
        else:
            st.plotly_chart(sucette(t, "pct", "groupe", ORDRE_PROFIL.get(profil)), key="a4_profil_fig")
            legende(f"Répondants concernés, groupes d'au moins {min_n}", t["n_groupe"].sum())
            haut, bas = t.iloc[0], t.iloc[-1]
            if len(t) >= 2:
                verdict = ("Les intervalles de confiance ne se chevauchent pas : l'écart est établi."
                           if axe_4.ecart_etabli(haut, bas) else
                           "Les intervalles se chevauchent : on ne peut pas conclure à un écart.")
                st.markdown(f"**Lecture** : de {bas['pct']:.0f} % ({bas['groupe']}) à {haut['pct']:.0f} % "
                            f"({haut['groupe']}). {verdict}"
                            + (" 12 groupes les plus représentés." if profil in ("Country", "Industry") else ""))
            voir_donnees(t)
# ================================================================ 5. France vs monde
with o5:
    st.markdown("#### Les répondants en France se distinguent-ils ?")
    st.caption("Cet onglet compare toujours la France au reste du monde, quel que soit le filtre de périmètre.")
    with st.container(border=True):
        tous = axe_4.indicateurs_disponibles(brut)
        defaut = [k for k in ["utile_2", "utile_4", "utile_7", "evite", "err_Code plausible mais faux"] if k in tous]
        choix = st.multiselect("Indicateurs à comparer", list(tous), default=defaut,
                               format_func=tous.get, key="a4_comparaison")
        if choix:
            comp = axe_4.comparer_france_monde(brut, choix)
            fig = go.Figure()
            for nom, col, bas, haut, couleur in (
                    ("France", "% France", "IC France bas", "IC France haut", ORANGE_FONCE),
                    ("Reste du monde", "% reste du monde", "IC monde bas", "IC monde haut", VIOLET)):
                fig.add_scatter(x=comp[col], y=comp["indicateur"], mode="markers", name=nom,
                                marker=dict(size=13, color=couleur),
                                error_x=dict(type="data", symmetric=False, array=comp[haut] - comp[col],
                                             arrayminus=comp[col] - comp[bas], color=couleur))
            fig.update_xaxes(title="% des répondants", ticksuffix=" %")
            st.plotly_chart(compacter(fig, hauteur=min(420, 55 * len(comp) + 110), legende_bas=True), key="a4_france")
            n_fr = int(comp["n France"].max())
            st.caption(population.Population("Répondants en France", 2026, n_fr).libelle()
                       + f" Comparés à {fmt_n(comp['n reste du monde'].max())} répondants du reste du monde. "
                         "Effectif maximal sur les indicateurs choisis ; le détail est dans le tableau.")
            etablis = comp[comp["écart établi"]]
            st.markdown("**Lecture** : " + (
                "écart établi pour " + ", ".join(f"« {i} » ({e:+.0f} pts)" for i, e in
                                                 zip(etablis["indicateur"], etablis["écart (pts)"])) + "."
                if len(etablis) else
                "aucun écart n'est établi : les intervalles de confiance se chevauchent pour tous les indicateurs."))
            voir_donnees(comp)

# ================================================================ 6. à retenir
with o6:
    impl_u = utilite.set_index("tâche")["% utile"].get("Implémentation", float("nan"))
    raisons_tout, _ = axe_4.raisons_evitement(df)
    raison_1 = raisons_tout.iloc[0]["réponse"].lower() if len(raisons_tout) else "—"
    frein_txt = f"« {frein_1['erreur'].lower()} »" if frein_1 is not None else "les erreurs de l'IA"
    bloc_retenir(
        [(fmt(impl_u), "jugent l'IA utile pour l'implémentation.", VIOLET),
         (fmt(moins_utile["% utile"]), f"seulement pour {moins_utile['tâche'].lower()}.", ORANGE),
         (fmt(frein_1["pct"]) if frein_1 is not None else "—",
          f"ont perdu du temps à cause de {frein_txt}.", ORANGE_FONCE)],
        f"L'IA est jugée utile surtout pour {plus_utile['tâche'].lower()}, beaucoup moins pour "
        f"{moins_utile['tâche'].lower()}. Deux freins coexistent : la qualité ({frein_txt} est l'erreur la plus "
        f"coûteuse) et la réticence ({fmt(pct_evite)} disent éviter l'IA, d'abord par {raison_1}).")

# ---------------------------------------------------------------- méthode
with st.expander("Méthode, recodage et contrôles"):
    st.markdown(
        "- **Questions** : `AIImpact_1..7` (utilité par tâche), `AISat_1..7` (satisfaction), `Disruption` "
        "(erreurs coûteuses, choix multiples), `AIAvoid` (évitement), `JobEaseAI` / `JobDifficultyAI` (rôle de l'IA).\n"
        "- **Utile** = « Useful » + « Very useful ». **Solde de satisfaction** = % améliorée − % dégradée.\n"
        "- **Base** : répondants ayant répondu à la question ; « Non applicable » exclu si le filtre est activé.\n"
        "- **Comparaisons** : groupes d'au moins 30 répondants, intervalle de confiance à 95 % (Wilson). "
        "Un écart est dit établi si les intervalles ne se chevauchent pas.\n"
        "- **Pas de comparaison avec 2025** : ces questions n'existaient pas sous cette forme, aucune harmonisation n'est écrite.\n"
        f"- {population.MENTION_VOLONTAIRES}")
    st.markdown("**Contrôle du recodage** : une réponse non reconnue est listée ici, jamais perdue en silence.")
    st.dataframe(axe_4.controle_recodage(df), hide_index=True)
