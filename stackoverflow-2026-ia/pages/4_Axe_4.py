"""Axe 4 — Utilité perçue et freins : vues et filtres (Streamlit).

Style commun de l'application (en-tête, cartes KPI et bloc « À retenir » de src/theme.py),
un onglet par thème avec deux graphiques chacun, et aucun graphique en barres. Chaque graphique
part de la question qu'il traite : comparer des catégories -> dot plot ; deux variables numériques ->
nuage de points ; parties d'un tout -> sunburst ; deux groupes -> haltères ; matrice -> carte de chaleur.
Toute la logique de calcul est dans src/axes/axe_4.py.
"""
import sys
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src import data, population  # noqa: E402
from src.axes import axe_4  # noqa: E402
from src.theme import perimetre_france, appliquer_theme, entete, carte_kpi, style_figure, bloc_retenir  # noqa: E402

VIOLET = "#6841B8"
VIOLET_2 = "#9272D2"
LAVANDE = "#C1AFE8"
ORANGE = "#F3A348"
ORANGE_FONCE = "#E47B55"
GRIS = "#D9D5E2"
TEXTE = "#30205E"

TRAD = {
    "Under 18 years old": "Moins de 18 ans", "18-24 years old": "18-24 ans",
    "25-34 years old": "25-34 ans", "35-44 years old": "35-44 ans",
    "45-54 years old": "45-54 ans", "55-64 years old": "55-64 ans",
    "65 years or older": "65 ans et plus", "Prefer not to say": "Préfère ne pas répondre",
    "Just me - I am a freelancer, sole proprietor, etc.": "Freelance",
    "Less than 20 employees": "< 20 salariés", "20 to 99 employees": "20-99",
    "100 to 499 employees": "100-499", "500 to 999 employees": "500-999",
    "1,000 to 4,999 employees": "1 000-4 999", "5,000 to 9,999 employees": "5 000-9 999",
    "10,000 or more employees": "10 000 +",
    "I don't know": "Je ne sais pas", "I don’t know": "Je ne sais pas",
    "Bachelor's degree (B.A., B.S., B.Eng., etc.)": "Licence",
    "Master's degree (M.A., M.S., M.Eng., MBA, etc.)": "Master",
    "Some college/university study without earning a degree": "Études sup. sans diplôme",
    "Secondary school (e.g. American high school, German Realschule or Gymnasium, etc.)": "Secondaire",
    "Professional degree (JD, MD, Ph.D, Ed.D, etc.)": "Doctorat / pro",
    "Associate degree (A.A., A.S., etc.)": "Bac+2",
    "Primary/elementary school": "Primaire", "Other, please specify": "Autre",
}
A_ECARTER = {"Je ne sais pas", "Préfère ne pas répondre"}
ORDRE_PROFIL = {
    "Age": ["Moins de 18 ans", "18-24 ans", "25-34 ans", "35-44 ans", "45-54 ans", "55-64 ans", "65 ans et plus"],
    "OrgSize": ["Freelance", "< 20 salariés", "20-99", "100-499", "500-999", "1 000-4 999", "5 000-9 999", "10 000 +"],
    "Expérience": axe_4.ORDRE_EXPERIENCE,
}
PROFILS = {"Expérience": "Expérience en programmation", "Age": "Âge", "OrgSize": "Taille de l'organisation",
           "Education": "Niveau d'études"}
TACHES_COURTES = {"Débogage / refactorisation": "Débogage", "Exploration d'architecture": "Architecture",
                  "Revue de code": "Revue de code"}

ERREURS_COURTES = {"Code plausible mais faux": "Code plausible mais faux", "Code généré difficile à relire": "Code difficile à relire",
                   "Contexte manquant": "Contexte manquant", "Paquet ou configuration inventés": "Paquet inventé",
                   "Connaissances internes fausses ou périmées": "Infos périmées", "API obsolètes": "API obsolètes",
                   "Mauvaise piste de débogage": "Mauvaise piste", "Problème de sécurité ou de confidentialité": "Sécurité",
                   "Doute sur la licence ou la source": "Licence"}
RAISONS_COURTES = {"Peur de perdre ses compétences ou d'être remplacé": "Perte de compétences",
                   "Raisons morales ou éthiques": "Éthique", "Confidentialité ou sécurité": "Confidentialité",
                   "Raisons environnementales": "Environnement", "Difficulté ou manque de formation": "Formation",
                   "Autre raison": "Autre"}
DEFAUT_FRANCE = ["utile_2", "utile_4", "utile_7", "evite", "err_Code plausible mais faux"]
INDICATEURS_COURTS = {"utile_1": "Utile : conception", "utile_2": "Utile : coder", "utile_3": "Utile : revue",
                      "utile_4": "Utile : débogage", "utile_5": "Utile : documentation", "utile_6": "Utile : architecture",
                      "utile_7": "Utile : communication", "evite": "Évitent l'IA",
                      "err_Code plausible mais faux": "Code faux", "err_Problème de sécurité ou de confidentialité": "Sécurité"}
COLONNES_CARTE = {f"sat_{k}": f"Plus agréable : {t.split(' /')[0].lower()}" for k, t in axe_4.TACHES.items()}
COLONNES_CARTE.update({"err_Code généré difficile à relire": "Code difficile à relire",
                       "err_Contexte manquant": "Contexte manquant", "err_Paquet ou configuration inventés": "Paquet inventé"})
H = 360  # hauteur commune : les 2 graphiques d'un onglet tiennent sur un écran
SANS_BARRE = {"displayModeBar": False}

st.set_page_config(page_title="Axe 4 · Utilité et freins", page_icon="◆", layout="wide")
appliquer_theme()
st.markdown(f"""
<style>
.titre-bloc {{font-size: 15px; font-weight: 700; color: {TEXTE}; margin: 4px 0 0;}}
.block-container {{padding-top: 2.6rem !important;}}
.titre-bloc {{font-size: 14px !important;}}
</style>
""", unsafe_allow_html=True)


# ---------------------------------------------------------------- données (cache) et filtres (session)
@st.cache_data(show_spinner="Chargement de l'enquête…")
def charger():
    return data.charger_reponses(2026)


try:
    brut = charger()
except (FileNotFoundError, ValueError) as erreur:
    st.error(str(erreur))
    st.stop()

france = perimetre_france()  # st.session_state["perimetre_france"], partagé avec les autres axes
df = population.filtrer_france(brut) if france else brut
zone = "France" if france else "Monde"
exclure_na = st.sidebar.toggle(
    "Exclure « Non applicable »", value=True, key="a4_exclure_na",
    help="Activé : l'utilité d'une tâche est calculée seulement sur ceux qui font cette tâche.")


def fmt(v, dec=0):
    return "—" if v != v else f"{v:.{dec}f}".replace(".", ",")


def fmt_n(n):
    return f"{int(n):,}".replace(",", " ")


def titre(texte):
    st.markdown(f'<div class="titre-bloc">{texte}</div>', unsafe_allow_html=True)


def base(texte_qui, n):
    """Population en une ligne courte sous chaque graphique : qui, zone, année, combien.
    La mention « répondants volontaires » est affichée une fois sous les cartes."""
    st.caption(f"Répondants qui {texte_qui} · {zone} · 2026 · n = {fmt_n(n)}")


def compact(fig, hauteur=H, legende=False):
    fig.update_layout(height=hauteur, margin=dict(l=5, r=10, t=5, b=5), showlegend=legende,
                      legend=dict(orientation="h", y=1.14, x=0, title="", font=dict(size=10)))
    return style_figure(fig)


def dot_plot(t, x, y, couleur, etiquettes=None, ic=True, survol_n=None, x_titre="% des répondants"):
    """Dot plot (graphique à points) : comparer des quantités entre catégories.
    Un point par catégorie, triées de la plus haute à la plus basse, une ligne-guide fine depuis 0,
    et en option l'intervalle de confiance à 95 % en trait. La valeur est écrite à droite du point."""
    t = t.sort_values(x).reset_index(drop=True)
    noms = [etiquettes(v) for v in t[y]] if etiquettes else t[y].tolist()
    fig = go.Figure()
    for nom, v in zip(noms, t[x]):  # lignes-guides : relient l'axe au point, sans être des barres
        fig.add_shape(type="line", x0=0, x1=v, y0=nom, y1=nom, line=dict(color="#EEE9F8", width=2), layer="below")
    trace = go.Scatter(x=t[x], y=noms, mode="markers+text", text=t[x].map(lambda v: f"{v:.0f}%"),
                       textposition="middle right", textfont=dict(size=11, color=TEXTE),
                       marker=dict(size=13, color=couleur, line=dict(color="white", width=2)),
                       customdata=t[survol_n] if survol_n else None,
                       hovertemplate="%{y} : %{x:.1f} %" + (" (%{customdata} répondants)" if survol_n else "")
                                     + "<extra></extra>")
    if ic and "IC bas" in t:
        trace.error_x = dict(type="data", symmetric=False, array=t["IC haut"] - t[x], arrayminus=t[x] - t["IC bas"],
                             color=couleur, thickness=1.5, width=0)
    fig.add_trace(trace)
    fig.update_xaxes(title=x_titre, ticksuffix="%", range=[0, min(100, float(t[x].max()) + 15)],
                     tickfont=dict(size=10), showgrid=True, gridcolor="#F1EEF8")
    fig.update_yaxes(tickfont=dict(size=11, color=TEXTE), categoryorder="array", categoryarray=noms)
    return compact(fig)
def court(tache):
    return TACHES_COURTES.get(tache, tache)


# ---------------------------------------------------------------- calculs
utilite = axe_4.synthese_utilite(df, exclure_na)
detail = axe_4.utilite_par_tache(df, exclure_na)
satisfaction = axe_4.synthese_satisfaction(df)
erreurs, n_disruption = axe_4.erreurs_couteuses(df)
pct_evite, n_avoid = axe_4.part_evite(df)
raisons, n_evitent = axe_4.raisons_evitement(df)
cause = axe_4.ia_cause_travail(df)
n_impact = axe_4.effectif_matrice(df, "AIImpact", axe_4.TACHES)
n_sat = axe_4.effectif_matrice(df, "AISat", axe_4.TACHES)

if utilite["n_tâche"].sum() == 0:
    st.warning("Aucune réponse sur l'utilité de l'IA dans ce périmètre.")
    st.stop()

plus_utile, moins_utile = utilite.iloc[0], utilite.iloc[-1]
frein_1 = erreurs.iloc[0] if len(erreurs) else None
impl = utilite.set_index("tâche")["% utile"].get("Implémentation", float("nan"))
sat_tri = satisfaction.sort_values("solde", ascending=False)

# ---------------------------------------------------------------- en-tête et indicateurs
entete("AXE 4 · ANALYSE 2026", "Axe 4 : Utilité perçue et freins",
       "À quoi l'IA sert-elle vraiment aux développeurs, et qu'est-ce qui les freine ?")
k1, k2, k3, k4 = st.columns(4)
with k1:
    carte_kpi("Utilité pour coder", f"{fmt(impl, 1)} %", "Jugent l'IA utile en implémentation", VIOLET)
with k2:
    carte_kpi("Satisfaction", f"{sat_tri.iloc[0]['solde']:+.0f} pts",
              f"Meilleur solde : {sat_tri.iloc[0]['tâche'].lower()}", VIOLET_2)
with k3:
    carte_kpi("Frein n°1", f"{fmt(frein_1['pct'], 1)} %" if frein_1 is not None else "—",
              frein_1["erreur"] if frein_1 is not None else "", ORANGE_FONCE)
with k4:
    carte_kpi("Réticence", f"{fmt(pct_evite, 1)} %", "Disent éviter l'IA dans certains cas", ORANGE)
st.caption(f"Zone : {zone} · Enquête 2026 · {population.MENTION_VOLONTAIRES} Sous chaque graphique : qui, année, "
           "nombre de répondants (n).")

# ================================================================ un onglet par thème, 2 graphiques par onglet
o1, o2, o3, o4, o5 = st.tabs(["Utilité", "Freins", "Travail & France", "Explorer", "À retenir"])

with o1:
    st.markdown("#### Pour quelles tâches l'IA est-elle utile, et rend-elle le travail plus agréable ?")
    g, d = st.columns(2, gap="large")
    with g:
        titre("Utilité perçue selon la tâche")
        st.plotly_chart(dot_plot(utilite, "% utile", "tâche", VIOLET, etiquettes=court, survol_n="n_tâche",
                                 x_titre="% qui jugent l'IA utile ou très utile"),
                        key="a4_utile", config=SANS_BARRE)
        base("ont évalué une tâche · trait = intervalle de confiance à 95 %", n_impact)
    with d:
        titre("Utile et agréable ? Les tâches en quatre quadrants")
        nuage = axe_4.utilite_vs_satisfaction(df, exclure_na)
        x_med = float(nuage["% utile"].median())
        fig = go.Figure(go.Scatter(
            x=nuage["% utile"], y=nuage["solde"], mode="markers+text", text=[court(t) for t in nuage["tâche"]],
            textposition="top center", textfont=dict(size=11, color=TEXTE),
            marker=dict(size=nuage["n_tâche utilité"], sizemode="area",
                        sizeref=2.0 * float(nuage["n_tâche utilité"].max()) / (42 ** 2), sizemin=6,
                        color=[VIOLET if (x >= x_med and y >= 0) else (ORANGE if y < 0 else VIOLET_2)
                               for x, y in zip(nuage["% utile"], nuage["solde"])],
                        opacity=0.8, line=dict(color="white", width=2)),
            customdata=nuage["n_tâche utilité"],
            hovertemplate="%{text}<br>Utile : %{x:.0f} %<br>Solde de satisfaction : %{y:+.0f} pts"
                          "<br>%{customdata} répondants<extra></extra>"))
        fig.add_vline(x=x_med, line_dash="dot", line_color="#B5ABCB")
        fig.add_hline(y=0, line_dash="dot", line_color="#B5ABCB")
        xmin, xmax = float(nuage["% utile"].min()) - 8, float(nuage["% utile"].max()) + 8
        ymin, ymax = min(-10.0, float(nuage["solde"].min()) - 8), float(nuage["solde"].max()) + 12
        for x, y, texte, ancre in ((xmax, ymax, "Utile et agréable", "right"), (xmin, ymax, "Peu utile mais agréable", "left"),
                                   (xmax, ymin, "Utile mais pénible", "right"), (xmin, ymin, "Peu utile et pénible", "left")):
            fig.add_annotation(x=x, y=y, text=texte, showarrow=False, xanchor=ancre,
                               yanchor="top" if y == ymax else "bottom", font=dict(size=10, color="#81769B"))
        fig.update_xaxes(title="% qui jugent l'IA utile", ticksuffix="%", range=[xmin, xmax], tickfont=dict(size=9))
        fig.update_yaxes(title="Solde de satisfaction (pts)", range=[ymin, ymax], tickfont=dict(size=9))
        st.plotly_chart(compact(fig), key="a4_sat", config=SANS_BARRE)
        base("ont évalué une tâche (taille des bulles = répondants)", n_sat)
    st.info(f"L'IA est jugée utile surtout pour {plus_utile['tâche'].lower()} ({fmt(plus_utile['% utile'])} %), "
            f"beaucoup moins pour {moins_utile['tâche'].lower()} ({fmt(moins_utile['% utile'])} %). Utile ne veut pas "
            "toujours dire plus agréable : solde de satisfaction = % améliorée − % dégradée.")
    with st.expander("Voir les données"):
        st.dataframe(utilite.round(1), hide_index=True)
        st.dataframe(satisfaction.round(1), hide_index=True)

with o2:
    st.markdown("#### Qu'est-ce qui freine les développeurs ?")
    g, d = st.columns([1.15, 1], gap="large")
    with g:
        titre("Erreurs de l'IA qui coûtent le plus de temps")
        if erreurs.empty:
            st.info("Pas de réponse dans ce périmètre.")
        else:
            st.plotly_chart(dot_plot(erreurs.head(8), "pct", "erreur", ORANGE_FONCE,
                                     etiquettes=lambda e: ERREURS_COURTES.get(e, e), survol_n="n",
                                     x_titre="% des répondants citant l'erreur"),
                            key="a4_erreurs", config=SANS_BARRE)
            base("ont répondu ; plusieurs réponses possibles, le total dépasse 100 %", n_disruption)
    with d:
        titre("Qui évite l'IA, et pourquoi ?")
        tout, n_av = axe_4.evitement(df)
        if n_av == 0:
            st.info("Pas de réponse dans ce périmètre.")
        else:
            n_pas = int(tout.loc[tout["réponse"] == axe_4.N_EVITE_PAS, "n"].sum())
            rais = tout[(tout["réponse"] != axe_4.N_EVITE_PAS) & (tout["n"] > 0)]
            n_ev = int(rais["n"].sum())
            ids = ["evite", "pas"] + [f"r{i}" for i in range(len(rais))]
            labels = ["Évitent l'IA", "N'évitent pas"] + [RAISONS_COURTES.get(r, r) for r in rais["réponse"]]
            parents = ["", ""] + ["evite"] * len(rais)
            valeurs = [n_ev, n_pas] + rais["n"].tolist()
            couleurs = [ORANGE_FONCE, "#CFC8E3"] + [c for c, _ in zip([ORANGE, "#F6B48F", VIOLET, VIOLET_2, LAVANDE, GRIS],
                                                                      range(len(rais)))]
            fig = go.Figure(go.Sunburst(
                ids=ids, labels=labels, parents=parents, values=valeurs, branchvalues="total",
                marker=dict(colors=couleurs, line=dict(color="white", width=2)),
                texttemplate="%{label}<br>%{percentRoot:.0%}", insidetextorientation="horizontal",
                textfont=dict(size=11), hovertemplate="%{label} : %{value} répondants (%{percentRoot:.1%})<extra></extra>"))
            fig = compact(fig)
            fig.update_layout(margin=dict(l=0, r=0, t=0, b=0))
            st.plotly_chart(fig, key="a4_evite", config=SANS_BARRE)
            base("ont répondu ; centre : évite ou non, extérieur : raison principale", n_av)
    st.info("Deux freins coexistent : la qualité de ce que l'IA produit (du code qui a l'air juste et ne l'est pas) "
            "et la réticence d'une partie des développeurs (compétences, éthique, confidentialité).")
    with st.expander("Voir les données"):
        st.dataframe(erreurs.round(1), hide_index=True)
        st.dataframe(raisons.round(1), hide_index=True)

with o3:
    st.markdown("#### L'IA change-t-elle le travail, et la France se distingue-t-elle ?")
    g, d = st.columns([1, 1.2], gap="large")
    with g:
        titre("L'IA a-t-elle changé la difficulté du travail ?")
        fig = go.Figure()
        for i, (cle, libelle, couleur) in enumerate((("facile", "Plus facile", VIOLET),
                                                     ("difficile", "Plus difficile", ORANGE_FONCE))):
            pct, n = cause[cle]
            fig.add_trace(go.Indicator(
                mode="gauge+number", value=0 if pct != pct else pct,
                number=dict(suffix="%", font=dict(size=22, color=TEXTE)),
                title=dict(text=f"{libelle}<br><span style='font-size:9px;color:#81769B'>n = {fmt_n(n)}</span>",
                           font=dict(size=12, color=TEXTE)),
                gauge=dict(axis=dict(range=[0, 100], tickfont=dict(size=8), nticks=3), bar=dict(color=couleur, thickness=0.8),
                           bgcolor="#F3EEFB", borderwidth=0),
                domain=dict(x=[0.0 + 0.53 * i, 0.47 + 0.53 * i], y=[0.0, 0.78])))
        st.plotly_chart(compact(fig, H), key="a4_jauges", config=SANS_BARRE)
        st.caption(f"Part pour qui l'IA a contribué au changement · {zone} · 2026")

    with d:
        titre("La France se distingue-t-elle ?")
        tous = axe_4.indicateurs_disponibles(brut)
        choix = st.multiselect("Indicateurs comparés", list(tous), default=[k for k in DEFAUT_FRANCE if k in tous],
                               format_func=tous.get, key="a4_comparaison", label_visibility="collapsed")
        if choix:
            comp = axe_4.comparer_france_monde(brut, choix).sort_values("% France")
            noms = [INDICATEURS_COURTS.get(k, axe_4.INDICATEURS[k][0][:26]) for k in choix]
            comp["court"] = comp["indicateur"].map(dict(zip([axe_4.INDICATEURS[k][0] for k in choix], noms)))
            fig = go.Figure()
            for _, l in comp.iterrows():
                fig.add_shape(type="line", x0=l["% reste du monde"], x1=l["% France"], y0=l["court"], y1=l["court"],
                              line=dict(color=LAVANDE, width=4))
            for nom, col, bas_, haut_, coul in (("Monde", "% reste du monde", "IC monde bas", "IC monde haut", "#A79FBF"),
                                                ("France", "% France", "IC France bas", "IC France haut", ORANGE_FONCE)):
                fig.add_scatter(x=comp[col], y=comp["court"], mode="markers", name=nom,
                                marker=dict(size=10, color=coul, line=dict(color="white", width=1.5)),
                                error_x=dict(type="data", symmetric=False, array=comp[haut_] - comp[col],
                                             arrayminus=comp[col] - comp[bas_], color=coul, thickness=1, width=0),
                                hovertemplate="%{y} · " + nom + " : %{x:.1f} %<extra></extra>")
            fig.update_xaxes(ticksuffix="%", tickfont=dict(size=9))
            fig.update_yaxes(tickfont=dict(size=10))
            st.plotly_chart(compact(fig, H, legende=True), key="a4_france", config=SANS_BARRE)
            n_etablis = int(comp["écart établi"].sum())
            st.caption(f"France n ≤ {fmt_n(comp['n France'].max())} · 2026 · {n_etablis} écart(s) établi(s) sur {len(comp)}")


with o4:
    st.markdown("#### Explorer : les profils face à l'IA, d'un seul coup d'œil")
    familles = {
        "Utilité par tâche": [f"utile_{k}" for k in axe_4.TACHES],
        "Satisfaction améliorée par tâche": [f"sat_{k}" for k in axe_4.TACHES],
        "Erreurs coûteuses et évitement": ["err_Code plausible mais faux", "err_Code généré difficile à relire",
                                          "err_Contexte manquant", "err_Paquet ou configuration inventés",
                                          "err_Problème de sécurité ou de confidentialité", "evite"],
    }
    f1, f2, f3 = st.columns([1.6, 1.3, 1])
    famille = f1.selectbox("Thème", list(familles), key="a4_famille")
    disponibles = {k: v for k, v in PROFILS.items()
                   if (k == "Expérience" and "YearsCode" in df.columns) or k in df.columns}
    profil = f2.selectbox("Profil", list(disponibles), format_func=disponibles.get, key="a4_profil")
    min_n = f3.slider("Effectif minimal par case", 30, 300, 30, 10, key="a4_min_n")
    groupe = (axe_4.tranche_experience(df) if profil == "Expérience"
              else df[profil].map(lambda v: TRAD.get(str(v), str(v))).where(df[profil].notna()))
    cles = [c for c in familles[famille] if c in axe_4.INDICATEURS and axe_4.INDICATEURS[c][2] in df.columns]
    tables = []
    for c in cles:
        t = axe_4.indicateur_par_groupe(df, c, groupe, min_n)
        t["indicateur"] = INDICATEURS_COURTS.get(c, COLONNES_CARTE.get(c, axe_4.INDICATEURS[c][0]))
        tables.append(t)
    tout = pd.concat(tables, ignore_index=True) if tables else pd.DataFrame()
    tout = tout[~tout["groupe"].isin(A_ECARTER)] if len(tout) else tout
    if tout.empty:
        st.info(f"Aucun groupe n'atteint {min_n} répondants. Baissez l'effectif minimal ou passez au périmètre Monde.")
    else:
        lignes = [g for g in ORDRE_PROFIL.get(profil, sorted(tout["groupe"].unique())) if g in set(tout["groupe"])]
        if profil == "Education":
            lignes = tout.groupby("groupe")["n_groupe"].max().sort_values(ascending=False).index.tolist()
        colonnes = list(dict.fromkeys(tout["indicateur"]))
        pivot = tout.pivot_table(index="groupe", columns="indicateur", values="pct").reindex(index=lignes, columns=colonnes)
        effectifs = tout.pivot_table(index="groupe", columns="indicateur", values="n_groupe").reindex(index=lignes,
                                                                                                       columns=colonnes)
        fig = go.Figure(go.Heatmap(
            z=pivot.values, x=colonnes, y=lignes, customdata=effectifs.values,
            colorscale=[[0, "#F6F2FD"], [0.5, VIOLET_2], [1, "#2D1B59"]], zmin=0, zmax=100, xgap=3, ygap=3,
            text=[[("" if v != v else f"{v:.0f}%") for v in ligne] for ligne in pivot.values], texttemplate="%{text}",
            textfont=dict(size=11), colorbar=dict(ticksuffix="%", thickness=10, len=0.8),
            hovertemplate="%{y} · %{x} : %{z:.1f} % (%{customdata:.0f} répondants)<extra></extra>"))
        fig.update_yaxes(autorange="reversed", tickfont=dict(size=11))
        fig.update_xaxes(side="top", tickfont=dict(size=10))
        st.plotly_chart(compact(fig, max(260, 40 * len(lignes) + 90)), key="a4_profil_fig", config=SANS_BARRE)
        haut = tout.loc[tout["pct"].idxmax()]
        st.caption(f"Case la plus élevée : {haut['indicateur']} chez « {haut['groupe']} » ({haut['pct']:.0f} %). "
                   f"Cases vides : moins de {min_n} répondants. Les écarts et leurs intervalles de confiance à 95 % "
                   f"sont dans le tableau ci-dessous. · {zone} · 2026 · n = {fmt_n(tout.groupby('groupe')['n_groupe'].max().sum())}")
        with st.expander("Voir les données (avec intervalles de confiance)"):
            st.dataframe(tout[["groupe", "indicateur", "n_groupe", "pct", "IC bas", "IC haut"]].round(1), hide_index=True)

with o5:
    bloc_retenir(
        [(f"{fmt(impl, 1)} %", "jugent l'IA utile pour écrire du code.", VIOLET),
         (f"{fmt(moins_utile['% utile'], 1)} %", f"seulement pour {moins_utile['tâche'].lower()}.", ORANGE),
         (f"{fmt(frein_1['pct'], 1)} %" if frein_1 is not None else "—",
          f"ont perdu du temps à cause de « {frein_1['erreur'].lower()} »." if frein_1 is not None else "", ORANGE_FONCE)],
        "L'IA est une aide réelle pour le cœur technique du métier, beaucoup moins pour les tâches humaines. "
        "Deux freins coexistent : la qualité de ce qu'elle produit, qu'il faut vérifier, et la réticence "
        f"({fmt(pct_evite)} % disent l'éviter dans certains cas).")


with st.expander("Méthode, population et limites"):
    st.markdown(
        f"- **Population** : {zone}, enquête Stack Overflow 2026. {population.MENTION_VOLONTAIRES}\n"
        "- **Questions** : `AIImpact_1..7` (utilité par tâche), `AISat_1..7` (satisfaction), `Disruption` (erreurs "
        "coûteuses, choix multiples), `AIAvoid` (évitement), `JobEaseAI` / `JobDifficultyAI` (rôle de l'IA).\n"
        "- **Bases** : répondants ayant répondu à la question ; « Non applicable » exclu de l'utilité si le filtre est actif.\n"
        "- **Définitions** : utile = « Useful » + « Very useful » ; solde de satisfaction = % améliorée − % dégradée.\n"
        "- **Comparaisons** : groupes d'au moins 30 répondants, intervalles de confiance à 95 % (Wilson) ; un écart "
        "n'est dit établi que si les intervalles ne se chevauchent pas. Associations, pas causes.\n"
        "- **Pas de comparaison avec 2025** : ces questions n'existent pas sous cette forme en 2025.")
    st.markdown("**Contrôle du recodage** (une réponse non reconnue apparaît ici, elle n'est jamais perdue en silence)")
    st.dataframe(axe_4.controle_recodage(df), hide_index=True)
