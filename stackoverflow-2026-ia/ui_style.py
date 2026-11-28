"""Habillage visuel commun aux pages (CSS et en-tête, aucun calcul)."""
import streamlit as st

VIOLET_PROFOND = "#2B1757"
VIOLET = "#6841B8"
VIOLET_2 = "#8D6DE0"
LAVANDE = "#D9C8FF"
FOND = "#F6F3FF"

CSS = f"""
<style>
.stApp {{
    background: radial-gradient(1100px 480px at 0% -10%, {LAVANDE}55 0%, {FOND} 45%, #ffffff 100%) fixed;
}}
h2, h3 {{ color: {VIOLET_PROFOND} !important; font-weight: 700 !important; }}
section[data-testid="stSidebar"] {{
    background: linear-gradient(180deg, {VIOLET_PROFOND} 0%, {VIOLET} 100%);
}}
section[data-testid="stSidebar"] * {{ color: {FOND} !important; }}
div[data-testid="stVerticalBlockBorderWrapper"] {{
    background: #FFFFFF;
    border-radius: 20px !important;
    box-shadow: 0 6px 24px rgba(43, 23, 87, 0.08);
    border: 1px solid {LAVANDE}88 !important;
}}
div[data-testid="stMetric"] {{
    background: #FFFFFF;
    border-radius: 16px;
    padding: 14px 18px;
    box-shadow: 0 4px 18px rgba(43, 23, 87, 0.08);
    border-left: 5px solid {VIOLET};
}}
div[data-testid="stMetricValue"] {{ color: {VIOLET_PROFOND}; font-weight: 800; }}
div[data-testid="stExpander"] {{
    border-radius: 14px !important;
    border: 1px solid {LAVANDE}88 !important;
    background: {FOND};
}}
div[data-baseweb="select"] > div {{ border-radius: 12px !important; }}
.hero {{
    background: linear-gradient(120deg, {VIOLET_PROFOND} 0%, {VIOLET} 60%, {VIOLET_2} 100%);
    color: #FFFFFF;
    border-radius: 24px;
    padding: 30px 34px;
    margin-bottom: 20px;
    box-shadow: 0 14px 40px rgba(43, 23, 87, 0.25);
}}
.hero .kicker {{
    display: inline-block;
    background: rgba(255, 255, 255, 0.16);
    border-radius: 999px;
    padding: 4px 14px;
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 0.6px;
    text-transform: uppercase;
}}
.hero .titre {{ font-size: 42px; font-weight: 800; margin: 10px 0 6px; letter-spacing: -0.6px; }}
.hero .sous {{ color: {LAVANDE}; font-size: 16px; line-height: 1.5; max-width: 820px; }}
</style>
"""


def appliquer() -> None:
    """À appeler une fois, juste après st.set_page_config."""
    st.markdown(CSS, unsafe_allow_html=True)


def hero(badge: str, titre: str, sous_titre: str) -> None:
    """En-tête éditorial : badge, titre et phrase d'introduction."""
    st.markdown(
        f'<div class="hero"><span class="kicker">{badge}</span>'
        f'<div class="titre">{titre}</div><div class="sous">{sous_titre}</div></div>',
        unsafe_allow_html=True)
