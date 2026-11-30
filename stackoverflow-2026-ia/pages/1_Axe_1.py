#Axe 1  Utilisation de l'IA : vues et filtres

import streamlit as st
import plotly.express as px
import textwrap

from interface import reponses_2026
from src.axes.axe_1 import (preparer_aiuse, preparer_aidaily,preparer_frequences_ai, preparer_sentiment_ai) 
from src.components import afficher_carte_graphique, afficher_kpi
from src.axes.axe_1 import (calculer_taux_adoption_aiuse,calculer_taux_usage_quotidien_ai,calculer_taux_sentiment_favorable_ai)

# set_page_config doit être la toute première commande Streamlit
st.set_page_config(
    page_title="Axe 1 — Utilisation de l'IA",
    layout="wide"
)

# HAUTEURS DES GRAPHES (en pixels) : à baisser si la page dépasse votre écran
HAUT_DONUT = 215
HAUT_ADOPTION = 215
HAUT_FREQ_SENTIMENT = 270



def kpi_compact(titre, valeur, sous_titre, couleur):
    """Indicateur sur trois lignes (titre, valeur, précision) : environ 75 px de haut."""
    st.markdown(
        f'<div style="background:#FFFFFF;border:1px solid #E6DDF6;border-left:5px solid {couleur};border-radius:12px;padding:8px 14px;">'
        f'<div style="font-size:12px;font-weight:600;color:#665487;">{titre}</div>'
        f'<div style="font-size:24px;font-weight:800;color:{couleur};line-height:1.15;">{valeur}</div>'
        f'<div style="font-size:11px;color:#6B5F86;line-height:1.3;">{sous_titre}</div>'
        '</div>',
        unsafe_allow_html=True
    )


def couper(texte):
    """Coupe un libellé en deux lignes pour éviter les étiquettes inclinées."""
    mots = texte.split()
    if len(mots) < 2:
        return texte
    milieu = (len(mots) + 1) // 2
    return " ".join(mots[:milieu]) + "<br>" + " ".join(mots[milieu:])


st.markdown("""
<style>


[data-testid="stMetricValue"] {
    font-size: 28px !important;
}


[data-testid="stVerticalBlockBorderWrapper"] {
    padding-top: 0px !important;
    padding-bottom: 0px !important;
}


[data-testid="stCaptionContainer"] p {
    font-size: 11px !important;
}

/* Réduction de l'espace entre les éléments */
div[data-testid="stVerticalBlock"] {
    gap: 0.5rem;
}

</style>
""", unsafe_allow_html=True)


# HEADER  AXE 1
st.markdown("""
<style>
.header-axe {
    background: linear-gradient(110deg, #F1EAFF 0%, #E6DCFA 65%, #D7C6F5 100%);
    border-radius: 20px;
    padding: 14px 22px !important;
    margin-bottom: 8px !important;
    border-radius: 16px !important;
}

.header-badge {
    display: inline-block;
    background: #6841B8;
    color: white;
    padding: 4px 10px !important;
    border-radius: 20px;
    font-size: 12px;
    font-weight: 600;
    margin-bottom: 12px;
}

.header-title {
    color: #30205E;
    font-size: 25px !important;
    font-weight: 800;
    margin: 5px 0 !important;
}

.header-subtitle {
    color: #665487;
    font-size: 12px !important;
    margin-bottom: 4px !important;
}

.header-filters {
    display: flex;
    gap: 10px;
    margin-top: 22px;
}

.header-filter {
    background: rgba(255,255,255,0.75);
    border: 1px solid #D8C8F3;
    border-radius: 12px;
    padding: 10px 15px;
    color: #30205E;
    font-size: 13px;
    font-weight: 600;
}

.header-axe {
    padding: 14px 22px !important;
    margin-bottom: 12px !important;
}

.header-badge {
    font-size: 10px !important;
    padding: 4px 9px !important;
    margin-bottom: 6px !important;
}

.header-title {
    font-size: 27px !important;
    line-height: 1.15 !important;
    margin: 4px 0 !important;
}

.header-subtitle {
    font-size: 12px !important;
    margin-top: 4px !important;
}

.header-filters {
    margin-top: 8px !important;
    gap: 6px !important;
}

.header-filter {
    padding: 4px 9px !important;
    font-size: 10px !important;
}
/* Marges générales de la page */
.block-container {
    padding-top: 0.8rem !important;
    padding-bottom: 0.3rem !important;
}

/* Espacement entre les blocs */
div[data-testid="stVerticalBlock"] {
    gap: 0.45rem !important;
}

/* Padding des cartes bordées : KPI et graphiques */
div[data-testid="stVerticalBlockBorderWrapper"] {
    padding: 0.45rem 0.65rem !important;
}

h3 {
    font-size: 16px !important;
    margin-top: 0 !important;
    margin-bottom: 0.3rem !important;
}

/* Réduire les marges des sous-titres */
[data-testid="stCaptionContainer"] {
    margin-bottom: 0 !important;
}

/* ---- Mise en page « une seule page » ---- */
div[data-testid="stToolbar"], div[data-testid="stDecoration"], footer {
    display: none !important;
}
header[data-testid="stHeader"] {
    background: transparent !important;
}
.block-container {
    padding-top: 0.5rem !important;
    padding-bottom: 0.2rem !important;
    max-width: 1500px;
}
div[data-testid="stVerticalBlock"] {
    gap: 0.3rem !important;
}

/* En-tête sur une seule ligne */
.header-axe {
    display: flex !important;
    align-items: center;
    flex-wrap: wrap;
    gap: 2px 14px;
    padding: 8px 20px !important;
    margin-bottom: 2px !important;
}
.header-axe .header-badge,
.header-axe .header-title,
.header-axe .header-subtitle {
    margin: 0 !important;
}
.header-title {
    font-size: 22px !important;
}

/* Indicateurs plus bas : valeur réduite, petite courbe décorative masquée */
[data-testid="stMetricValue"] {
    font-size: 22px !important;
}
div[data-testid="stMarkdownContainer"] svg[viewBox="0 0 320 30"] {
    display: none;
}
h4 {
    font-size: 14px !important;
    padding: 0 !important;
    margin: 0 !important;
}
</style>

<div class="header-axe">
<div class="header-badge">AXE 1 · ANALYSE 2026</div>
<div class="header-title">Axe 1 : Utilisation de l'IA</div>
<div class="header-subtitle">Comment les développeurs intègrent-ils l'IA dans leur travail ?</div>
</div>

""", unsafe_allow_html=True)

# Chargement des données
df = reponses_2026()


# Calcul du KPI adoption de l'IA
taux_adoption = calculer_taux_adoption_aiuse(df)
# Calcul du KPI utilisation quotidienne de l'IA
taux_usage_quotidien = calculer_taux_usage_quotidien_ai(df)
# Calcul du KPI opinion favorable envers l'IA
taux_sentiment_favorable = calculer_taux_sentiment_favorable_ai(df)

# Affichage du KPI (3 indicateurs : 3 colonnes)
col1, col2, col3 = st.columns(3)

with col1:
    kpi_compact(
        titre="Adoption de l'IA",
        valeur=f"{taux_adoption} %",
        sous_titre="Organisations utilisant l'IA",
        couleur="#6841B8"
    )

with col2:
    kpi_compact(
        titre="Usage quotidien de l'IA",
        valeur=f"{taux_usage_quotidien} %",
        sous_titre="Utilisent l'IA au moins 1 h par jour",
        couleur="#9875E5"
    )
with col3:
    kpi_compact(
        titre="Opinion favorable envers l'IA",
        valeur=f"{taux_sentiment_favorable} %",
        sous_titre="Opinions favorables parmi les opinions exprimées",
        couleur="#F39B38"
    )




# Préparation des données du graphique
donnees = preparer_aiuse(df)


# DISPOSITION — DONUT + ADOPTION COTE A COTE


col_donut_adoption, col_graph_adoption = st.columns(
    [1, 1],
    gap="medium"
)


# COLONNE GAUCHE — DONUT + LEGENDE

with col_donut_adoption:

    st.subheader("Temps d'utilisation quotidienne de l'IA")

    donnees_daily = preparer_aidaily(df)

    couleurs_daily = [
        "#6841B8",
        "#9071D4",
        "#B8A0E8",
        "#F39B38",
        "#F6C77E"
    ]

    fig_daily = px.pie(
        donnees_daily,
        values="Effectif",
        names="Categorie",
        hole=0.72,
        color_discrete_sequence=couleurs_daily
    )

    fig_daily.add_annotation(
        text=(
            f"<b>{taux_usage_quotidien}%</b>"
            "<br><span style='font-size:10px'>"
            "Utilisent l'IA<br>au moins 1 h par jour"
            "</span>"
        ),
        x=0.5,
        y=0.5,
        showarrow=False,
        font=dict(
            size=18,
            color="#30205E",
            family="Arial"
        )
    )

    fig_daily.update_traces(
        textposition="inside",
        texttemplate="%{percent:.1%}",
        textfont=dict(
            size=10,
            color="white"
        ),
        hole=0.72,
        marker=dict(
            line=dict(
                color="white",
                width=2
            )
        )
    )

    fig_daily.update_layout(
        showlegend=False,
        height=HAUT_DONUT,
        margin=dict(
            l=0,
            r=0,
            t=4,
            b=4
        ),
        paper_bgcolor="rgba(0,0,0,0)"
    )

    # Donut et légende côte à côte
    col_donut, col_legende = st.columns([1.35, 1])

    with col_donut:

        st.plotly_chart(
            fig_daily,
            use_container_width=True
        )

    with col_legende:

        st.markdown("#### Répartition")

        for i, ligne in donnees_daily.iterrows():

            couleur = couleurs_daily[i]

            st.markdown(
                f"""
                <div style="display:flex; align-items:center; gap:8px;
                            margin:4px 0;">
                    <div style="width:10px; height:10px; border-radius:3px;
                                background-color:{couleur}; flex-shrink:0;"></div>
                    <div style="flex:1; font-size:12px;">
                        {ligne['Categorie']}
                    </div>
                    <div style="font-weight:600; color:{couleur}; font-size:12px;">
                        {ligne['Pourcentage']:.1f}%
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

# COLONNE DROITE — ADOPTION DE L'IA

with col_graph_adoption:

    fig = px.bar(
        donnees,
        x="Pourcentage",
        y="Categorie",
        orientation="h",
        text="Pourcentage",
        hover_data={
            "Effectif": True,
            "Pourcentage": ":.2f"
        },
        color_discrete_sequence=["#6841B8"],
    )

    fig.update_traces(
        texttemplate="%{x:.1f}%",
        textposition="outside",
        marker_color="#6841B8",
        textfont=dict(
            color="#30205E",
            size=11
        ),
    )

    fig.update_layout(
        title="Adoption de l'IA dans les organisations",
        xaxis_title="",
        yaxis_title="",
        xaxis_range=[0, 35],

        yaxis=dict(
            categoryorder="total ascending",
            tickfont=dict(
                size=10,
                color="#4B3A72"
            ),
        ),

        xaxis=dict(
            ticksuffix="%",
            dtick=5,
            tickfont=dict(
                size=10,
                color="#81769B"
            ),
            showgrid=True,
            gridcolor="#EAE3F7",
            zeroline=False,
        ),

        showlegend=False,
        height=HAUT_ADOPTION,

        font=dict(
            family="Arial",
            color="#30205E"
        ),

        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",

        margin=dict(
            l=10,
            r=30,
            t=30,
            b=20
        ),
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    st.caption(
        f"Base : {donnees['Effectif'].sum():,} répondants "
        "ayant renseigné cette question."
    )

# SECTION  FREQUENCE D'UTILISATION ET SENTIMENT IA

st.subheader("Fréquence d'utilisation et perception de l'IA")

col_freq, col_sentiment = st.columns(2)

# GRAPHIQUE 1  FREQUENCE D'UTILISATION DES OUTILS IA

with col_freq:

    donnees_freq = preparer_frequences_ai(df)

    fig_freq = px.bar(
        donnees_freq,
        x="Outil",
        y="Pourcentage",
        color="Categorie",
        barmode="group",
        text="Pourcentage",
        hover_data={
            "Effectif": True,
            "Pourcentage": ":.2f",
            "Categorie": True
        },
        color_discrete_map={
            "Quotidien": "#6841B8",
            "Hebdomadaire": "#A58AE0",
            "Mensuel ou occasionnel": "#E5D9F5"
        }
    )

    fig_freq.update_layout(
    title="Fréquence d'utilisation selon les outils",
    xaxis_title="",
    yaxis_title="Pourcentage",
    xaxis=dict(
        categoryorder="array",
        categoryarray=[
            "Outils IA internes",
            "Agents IA / workflows",
            "Chats IA généralistes",
            "Assistants de codage IA"
        ]
    ),
    yaxis=dict(
        ticksuffix="%",
        dtick=20,
        range=[0, 100],
        showgrid=True,
        gridcolor="#EAE3F7",
        zeroline=False
    ),
    legend=dict(orientation="h", yanchor="bottom", y=1.0, xanchor="right", x=1,
                font=dict(size=10), title_text=""),
    height=HAUT_FREQ_SENTIMENT,
    margin=dict(l=10, r=10, t=44, b=25),
    font=dict(family="Arial", color="#30205E"),
    plot_bgcolor="rgba(0,0,0,0)",
    paper_bgcolor="rgba(0,0,0,0)"
)

    ordre_outils = [
        "Outils IA internes",
        "Agents IA / workflows",
        "Chats IA généralistes",
        "Assistants de codage IA"
    ]
    fig_freq.update_traces(
        texttemplate="%{y:.0f}%",
        textposition="outside",
        textangle=0,
        textfont=dict(size=10),
        cliponaxis=False
    )
    fig_freq.update_xaxes(
        tickmode="array",
        tickvals=ordre_outils,
        ticktext=[couper(o) for o in ordre_outils],
        tickangle=0,
        tickfont=dict(size=10)
    )

    st.plotly_chart(
        fig_freq,
        use_container_width=True
    )

    st.caption(
        "Base variable selon l'outil : répondants ayant renseigné la fréquence."
    )

# GRAPHIQUE 2  SENTIMENT ENVERS L'IA

with col_sentiment:

    donnees_sentiment = preparer_sentiment_ai(df)

    couleurs_sentiment = {
        "Très favorable": "#6841B8",
        "Plutôt favorable": "#9272D2",
        "Neutre": "#C1AFE8",
        "Plutôt défavorable": "#F3A348",
        "Très défavorable": "#E47B55",
        "Ne sait pas": "#D9D5E2"
    }

    fig_sentiment = px.bar(
        donnees_sentiment,
        x="Categorie",
        y="Pourcentage",
        text="Pourcentage",
        color="Categorie",
        color_discrete_map=couleurs_sentiment,
        hover_data={
            "Effectif": True,
            "Pourcentage": ":.2f",
            "Categorie": True
        }
    )

    fig_sentiment.update_traces(
        texttemplate="%{y:.1f}%",
        textposition="outside",
        textfont=dict(size=11)
    )

    fig_sentiment.update_layout(
    title="Attitude des développeurs face à l'IA",
    xaxis_title="",
    yaxis_title="Pourcentage",

    xaxis=dict(
        categoryorder="array",
        categoryarray=[
            "Ne sait pas",
            "Très défavorable",
            "Plutôt défavorable",
            "Neutre",
            "Plutôt favorable",
            "Très favorable"
        ],
        showgrid=True,
        gridcolor="#EAE3F7",
        zeroline=False
    ),

    yaxis=dict(
        ticksuffix="%",
        dtick=10,
        range=[0, 40],
        showgrid=True,
        gridcolor="#EAE3F7",
        zeroline=False
    ),

    showlegend=False,
    height=HAUT_FREQ_SENTIMENT,
    margin=dict(l=10, r=20, t=30, b=25),
    font=dict(family="Arial", color="#30205E"),
    plot_bgcolor="rgba(0,0,0,0)",
    paper_bgcolor="rgba(0,0,0,0)"
)

    ordre_sentiment = [
        "Ne sait pas",
        "Très défavorable",
        "Plutôt défavorable",
        "Neutre",
        "Plutôt favorable",
        "Très favorable"
    ]
    fig_sentiment.update_xaxes(
        tickmode="array",
        tickvals=ordre_sentiment,
        ticktext=[couper(o) for o in ordre_sentiment],
        tickangle=0,
        tickfont=dict(size=10)
    )

    st.plotly_chart(
        fig_sentiment,
        use_container_width=True
    )

    st.caption(
        f"Base : {donnees_sentiment['Effectif'].sum():,} répondants."
    )


donnees_4h = donnees_daily[
    donnees_daily["Categorie"].str.contains("4 heures", case=False, na=False)
]

taux_4h = donnees_4h["Pourcentage"].sum()

html_retenir = f"""
<div style="background:linear-gradient(110deg,#F2ECFC,#E8DDF8);border-radius:14px;padding:10px 18px;margin:4px 0 0;">

<div style="font-size:15px;font-weight:700;color:#30205E;margin-bottom:4px;">
 À retenir
</div>

<div style="display:grid;grid-template-columns:1fr 1fr 1fr 1.3fr;gap:12px;align-items:center;">

<div style="padding:2px 10px;">
<div style="font-size:21px;font-weight:700;color:#6841B8;">
{taux_adoption} %
</div>
<div style="font-size:12px;color:#30205E;margin-top:2px;line-height:1.35;">
des développeurs utilisent l'IA dans leur environnement professionnel.
</div>
</div>

<div style="padding:2px 10px;border-left:1px solid #D2C1EE;">
<div style="font-size:21px;font-weight:700;color:#6841B8;">
{taux_4h:.1f} %
</div>
<div style="font-size:12px;color:#30205E;margin-top:2px;line-height:1.35;">
consacrent 4 heures ou plus par jour aux outils IA.
</div>
</div>

<div style="padding:2px 10px;border-left:1px solid #D2C1EE;">
<div style="font-size:21px;font-weight:700;color:#F39B38;">
{taux_sentiment_favorable} %
</div>
<div style="font-size:12px;color:#30205E;margin-top:2px;line-height:1.35;">
expriment une opinion favorable envers l'IA.
</div>
</div>

<div style="background:#30205E;color:white;border-radius:12px;padding:8px 14px;min-height:0;display:flex;align-items:center;">
<div>
<div style="font-size:12px;font-weight:600;line-height:1.4;">
L'IA s'est largement installée dans le quotidien des développeurs,
mais son usage intensif et l'adhésion à son égard restent des réalités différentes.
</div>
</div>

</div>
</div>
"""

st.markdown(
    textwrap.dedent(html_retenir),
    unsafe_allow_html=True
)