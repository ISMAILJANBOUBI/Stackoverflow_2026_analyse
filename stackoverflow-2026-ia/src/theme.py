"""Habillage commun repris de l'Axe 1 et filtre de périmètre partagé entre les pages des axes 3 et 5."""
import streamlit as st

TEXTE = "#30205E"
GRILLE = "#EAE3F7"

CSS = """
<style>
.block-container {padding-top: 3.5rem !important; padding-bottom: 0.3rem !important;}
div[data-testid="stVerticalBlock"] {gap: 0.5rem !important;}
[data-testid="stMetricValue"] {font-size: 28px !important; color: #30205E;}
[data-testid="stCaptionContainer"] p {font-size: 11px !important;}
h3 {font-size: 16px !important; margin-top: 0 !important; margin-bottom: 0.3rem !important; color: #30205E;}
h4 {color: #30205E;}
.header-axe {display: flex; align-items: center; gap: 14px; flex-wrap: wrap;
             background: linear-gradient(110deg, #F1EAFF 0%, #E6DCFA 65%, #D7C6F5 100%);
             border-radius: 14px; padding: 10px 18px; margin-bottom: 10px;}
.header-badge {background: #6841B8; color: white; padding: 4px 10px; border-radius: 20px;
               font-size: 10px; font-weight: 700; letter-spacing: .3px; white-space: nowrap;}
.header-title {color: #30205E; font-size: 22px; font-weight: 800; white-space: nowrap;}
.header-subtitle {color: #665487; font-size: 12px;}
.carte-kpi {background: #fff; border: 1px solid #E6DCFA; border-left: 4px solid var(--c);
            border-radius: 12px; padding: 10px 14px; height: 100%;}
.carte-kpi .t {font-size: 12px; color: #30205E; font-weight: 600;}
.carte-kpi .v {font-size: 26px; font-weight: 800; color: var(--c); line-height: 1.2; margin: 2px 0;}
.carte-kpi .s {font-size: 11px; color: #81769B;}
.retenir-item {display: flex; gap: 10px; align-items: flex-start; font-size: 13px; color: #30205E; line-height: 1.5;}
</style>
"""


def perimetre_france():
    """Bouton « France seulement » dont l'état est gardé dans st.session_state,
    pour que le périmètre choisi reste le même d'une page d'axe à l'autre."""
    if "perimetre_france" not in st.session_state:
        st.session_state["perimetre_france"] = False
    # La clé du widget est réinitialisée par Streamlit quand on change de page :
    # on la recopie depuis la clé persistante avant d'afficher le bouton.
    st.session_state["_bouton_france"] = st.session_state["perimetre_france"]

    def _memoriser():
        st.session_state["perimetre_france"] = st.session_state["_bouton_france"]

    return st.sidebar.toggle("France seulement", key="_bouton_france", on_change=_memoriser,
                             help="Restreint toutes les figures aux répondants résidant en France.")


def appliquer_theme():
    st.markdown(CSS, unsafe_allow_html=True)


def entete(badge, titre, sous_titre):
    st.markdown(
        f'<div class="header-axe"><div class="header-badge">{badge}</div>'
        f'<div class="header-title">{titre}</div>'
        f'<div class="header-subtitle">{sous_titre}</div></div>',
        unsafe_allow_html=True)


def carte_kpi(titre, valeur, sous_titre="", couleur="#6841B8"):
    """Carte KPI blanche à bordure gauche colorée, valeur de la même couleur (style de l'Axe 1)."""
    st.markdown(
        f'<div class="carte-kpi" style="--c:{couleur}"><div class="t">{titre}</div>'
        f'<div class="v">{valeur}</div><div class="s">{sous_titre}</div></div>',
        unsafe_allow_html=True)


def style_figure(fig):
    """Fond transparent, police et grille identiques à l'Axe 1."""
    fig.update_layout(font=dict(family="Arial", color=TEXTE),
                      plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)")
    fig.update_xaxes(gridcolor=GRILLE, zeroline=False, tickfont=dict(size=10, color="#4B3A72"))
    fig.update_yaxes(gridcolor=GRILLE, zeroline=False, tickfont=dict(size=10, color="#4B3A72"))
    return fig


def bloc_retenir(chiffres, message):
    """chiffres : liste de (valeur, texte, couleur) ; message : phrase de synthèse dans la carte foncée."""
    cases = "".join(
        f'<div style="padding:5px 10px;{"" if i == 0 else "border-left:1px solid #D2C1EE;"}">'
        f'<div style="font-size:27px;font-weight:700;color:{couleur};">{valeur}</div>'
        f'<div style="font-size:13px;color:#30205E;margin-top:8px;line-height:1.5;">{texte}</div></div>'
        for i, (valeur, texte, couleur) in enumerate(chiffres))
    colonnes = " ".join(["1fr"] * len(chiffres)) + " 1.3fr"
    st.markdown(
        '<div style="background:linear-gradient(110deg,#F2ECFC,#E8DDF8);border-radius:18px;padding:25px;margin:15px 0;">'
        '<div style="font-size:20px;font-weight:700;color:#30205E;margin-bottom:20px;">À retenir</div>'
        f'<div style="display:grid;grid-template-columns:{colonnes};gap:20px;align-items:center;">{cases}'
        '<div style="background:#30205E;color:white;border-radius:14px;padding:18px;min-height:125px;'
        'display:flex;align-items:center;">'
        f'<div style="font-size:13px;font-weight:600;line-height:1.6;">{message}</div></div>'
        '</div></div>',
        unsafe_allow_html=True)


def encadre(texte):
    """Encadré d'interprétation sous un graphique (fond bleu-lavande, comme l'Axe 4)."""
    st.markdown(
        f'<div style="background:#EEF2FF;border-left:4px solid #6841B8;border-radius:10px;padding:12px 16px;'
        f'color:#30205E;font-size:13px;line-height:1.55;margin:6px 0 10px 0;">{texte}</div>',
        unsafe_allow_html=True)


def jauge(valeur, titre, couleur="#6841B8"):
    """Jauge semi-circulaire de 0 à 100 % pour un pourcentage clé."""
    import plotly.graph_objects as go
    fig = go.Figure(go.Indicator(
        mode="gauge+number", value=valeur,
        number={"suffix": " %", "valueformat": ".0f", "font": {"size": 34, "color": couleur}},
        title={"text": titre, "font": {"size": 13, "color": TEXTE}},
        gauge={"axis": {"range": [0, 100], "ticksuffix": " %", "tickfont": {"size": 9}},
               "bar": {"color": couleur, "thickness": 0.8}, "bgcolor": "#F1EAFF", "borderwidth": 0}))
    fig.update_layout(height=220, margin=dict(l=25, r=25, t=50, b=5),
                      paper_bgcolor="rgba(0,0,0,0)", font=dict(family="Arial", color=TEXTE))
    return fig
