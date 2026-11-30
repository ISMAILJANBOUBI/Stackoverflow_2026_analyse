# DASHBOARD PRINCIPAL — STACK OVERFLOW 2026
import plotly.express as px
import streamlit as st
from interface import reponses_2026
from src.population import filtrer_france


# Série historique harmonisée (src/harmonisation.py) : tant que la fonction n'existe pas,
# le graphique en aire reste en attente et n'affiche aucune valeur.
try:
    from src.harmonisation import serie_engagement
except ImportError:
    serie_engagement = None

# set_page_config doit rester la toute première commande Streamlit
st.set_page_config(
    page_title="Stack Overflow 2026 | Dashboard",
    layout="wide"
)

# HAUTEURS DES GRAPHES (en pixels) : à baisser si la page dépasse votre écran
HAUT_LIGNE_1 = 230
HAUT_LIGNE_2 = 250
HAUT_LIGNE_3 = 190

# STYLE GLOBAL

st.markdown("""
<style>

/* Page compacte : aucune barre Streamlit superflue, marges réduites */
div[data-testid="stToolbar"], div[data-testid="stDecoration"], footer {
    display: none !important;
}
header[data-testid="stHeader"] {
    background: transparent !important;
}
.block-container {
    padding-top: 0.6rem !important;
    padding-bottom: 0.2rem !important;
    max-width: 1500px;
}
div[data-testid="stVerticalBlock"] {
    gap: 0.35rem;
}

/* Bandeau principal */
.dashboard-header {
    background: linear-gradient(120deg, #30205E, #6841B8, #9071D4);
    padding: 12px 22px;
    border-radius: 16px;
    margin-bottom: 4px;
    color: white;
    box-shadow: 0 8px 24px rgba(48, 32, 94, 0.22);
}

/* Petit badge */
.dashboard-badge {
    display: inline-block;
    padding: 3px 10px;
    font-size: 10px;
    letter-spacing: 0.04em;
    border-radius: 20px;
    margin-bottom: 4px;
    background: rgba(255, 255, 255, 0.16);
}

/* Titre */
.dashboard-title {
    font-size: 24px;
    font-weight: 700;
    line-height: 1.2;
    margin: 0;
    color: white;
}

/* Sous-titre */
.dashboard-subtitle {
    font-size: 12px;
    line-height: 1.35;
    color: #E8DFFF;
    margin-top: 3px;
}

/* Titres de graphiques */
h3 {
    font-size: 1.02rem !important;
    font-weight: 700 !important;
    color: #30205E !important;
    padding: 0.1rem 0 0.15rem !important;
    margin: 0 !important;
}

/* Indicateurs */
div[data-testid="stMetric"] {
    background: #F6F2FD;
    border: 1px solid #E6DDF6;
    border-radius: 12px;
    padding: 6px 12px;
}
div[data-testid="stMetricLabel"] p {
    font-size: 0.75rem;
    color: #4A3F66;
}
div[data-testid="stMetricValue"] {
    font-size: 1.35rem;
    color: #30205E;
}

/* Sélecteur de zone */
div[data-testid="stSelectbox"] label p {
    font-size: 0.78rem;
    font-weight: 600;
    color: #4A3F66;
}

/* Légendes */
div[data-testid="stCaptionContainer"] p {
    font-size: 0.72rem;
    line-height: 1.3;
}

</style>
""", unsafe_allow_html=True)


# OUTILS D'AFFICHAGE

def afficher(fig, cle):
    """Affiche un graphique sur toute la largeur, quelle que soit la version de Streamlit."""
    try:
        st.plotly_chart(fig, width="stretch", key=cle)
    except TypeError:
        st.plotly_chart(fig, use_container_width=True, key=cle)


# TRADUCTIONS

traduction_education = {
    "Bachelor's degree (B.A., B.S., B.Eng., etc.)": "Bachelor",
    "Master's degree (M.A., M.S., M.Eng., MBA, etc.)": "Master",
    "Some college/university study without earning a degree": "Études supérieures sans diplôme",
    "Secondary school (e.g. American high school, German Realschule or Gymnasium, etc.)": "Études secondaires",
    "Professional degree (JD, MD, Ph.D, Ed.D, etc.)": "Diplôme professionnel / Doctorat",
    "Associate degree (A.A., A.S., etc.)": "Associate degree",
    "Primary/elementary school": "École primaire",
    "Other, please specify": "Autre"
}

traduction_secteurs = {
    "Software development": "Développement logiciel",
    "IT services, consulting, systems integration, or managed services": "Services IT / Conseil",
    "Banking/financial services": "Banque / Finance",
    "Healthcare": "Santé",
    "Retail, e-commerce, or consumer services": "Commerce / E-commerce",
    "Fintech": "Fintech",
    "Education": "Éducation",
    "Engineering services or applied R&D": "Ingénierie / R&D",
    "Manufacturing": "Industrie manufacturière",
    "Government": "Administration publique",
    "Scientific research": "Recherche scientifique",
    "Utilities, internet, or telecommunications": "Télécoms / Internet",
    "Media or advertising services": "Médias / Publicité",
    "Transportation or supply chain": "Transport / Logistique",
    "Energy": "Énergie",
    "Insurance": "Assurance",
    "Hospitality or travel": "Tourisme / Hôtellerie",
    "Non-profit or social services": "Associatif / Social",
    "Agriculture, forestry, fishing, and hunting": "Agriculture",
    "Life sciences or biotechnology": "Biotechnologies",
    "Mining or construction": "Construction / Mines",
    "Broadcasting or publishing": "Édition / Médias",
    "Autres secteurs": "Autres secteurs"
}


# CHARGEMENT DES DONNEES

try:
    df = reponses_2026()
except (FileNotFoundError, ValueError) as e:
    st.error(str(e))
    st.stop()

# BANDEAU TITRE

st.markdown("""
<div class="dashboard-header">
<div class="dashboard-badge">STACK OVERFLOW · DEVELOPER SURVEY 2026</div>
<div class="dashboard-title">L'IA est-elle devenue indispensable aux développeurs ?</div>
<div class="dashboard-subtitle">
    Une enquête sur les pratiques, les compétences et l'évolution de la communauté des développeurs.
    À travers les données de l'enquête Stack Overflow 2026, ce tableau de bord explore la place de l'intelligence artificielle dans le quotidien des développeurs : son adoption, ses usages, leur perception et son impact sur leurs pratiques professionnelles.
</div>
</div>
""", unsafe_allow_html=True)


# FILTRE DU PERIMETRE + INDICATEURS CLES (sur une seule ligne)

pays_disponibles = sorted(
    df["Country"].dropna().unique().tolist()
)

options_pays = ["Tous pays"] + pays_disponibles

col_filtre, col_k1, col_k2, col_k3 = st.columns(
    [1.4, 1, 1, 1],
    gap="small"
)

with col_filtre:
    perimetre = st.selectbox(
        "Zone étudiée",
        options_pays,
        key="perimetre"
    )

if perimetre == "Tous pays":
    base = df
else:
    base = df[df["Country"] == perimetre]

# Langages déclarés (calculés une seule fois, réutilisés par le graphique)
langages = (
    base["LanguagesHaveWorkedWith"]
    .dropna()
    .str.split(";")
    .explode()
    .str.strip()
)
langages = langages[langages != ""]

langage_n1 = langages.value_counts().index[0] if len(langages) else "—"

col_k1.metric("Répondants", f"{len(base):,}".replace(",", " "))
col_k2.metric("Pays représentés", f"{base['Country'].nunique()}")
col_k3.metric("Langage n°1", langage_n1)

st.caption(
    f"Population : {perimetre} · Enquête 2026 · {len(base):,} répondants. "
    "Volontaires à une enquête en ligne : résultats non représentatifs de l'ensemble des développeurs."
    .replace(",", " ")
)

# PREMIERE LIGNE — LANGAGES + CARTE

col_langages, col_carte = st.columns(
    [1, 1],
    gap="medium"
)

# GRAPHIQUE — LANGAGES LES PLUS UTILISES

with col_langages:

    st.subheader("Langages les plus utilisés")

    # Calcul des occurrences
    top_langages = (
        langages.value_counts()
        .head(5)
        .reset_index()
    )

    top_langages.columns = [
        "Langage",
        "Effectif"
    ]

    # Graphique
    fig_langages = px.bar(
        top_langages,
        x="Langage",
        y="Effectif",
        text="Effectif",
        color_discrete_sequence=["#6841B8"]
    )

    fig_langages.update_traces(
        textposition="outside",
        marker_color="#6841B8",
        cliponaxis=False
    )

    fig_langages.update_layout(
        height=HAUT_LIGNE_1,
        margin=dict(l=10, r=10, t=18, b=10),
        xaxis_title="",
        yaxis_title="Répondants",
        showlegend=False,
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(
            family="Arial",
            color="#30205E"
        ),
        xaxis=dict(
            tickfont=dict(size=11),
            showgrid=False
        ),
        yaxis=dict(
            tickfont=dict(size=10),
            gridcolor="#EAE3F7",
            zeroline=False
        )
    )

    afficher(fig_langages, "dash_langages")

# FUTURE CARTE DU MONDE — COLONNE DROITE

with col_carte:

    st.subheader("Répartition des répondants dans le monde")

    # Nombre de répondants par pays
    repartition_pays = (
        base["Country"]
        .dropna()
        .value_counts()
        .reset_index()
    )

    repartition_pays.columns = [
        "Country",
        "Effectif"
    ]

    # Création de la carte mondiale
    fig_carte = px.choropleth(
        repartition_pays,
        locations="Country",
        locationmode="country names",
        color="Effectif",
        hover_name="Country",
        color_continuous_scale=[
            "#E9DDFB",
            "#C2A5ED",
            "#9870D8",
            "#6841B8",
            "#452483"
        ],
        projection="natural earth"
    )

    # Personnalisation de la carte
    fig_carte.update_layout(
        height=HAUT_LIGNE_1,
        margin=dict(l=0, r=0, t=0, b=0),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(
            family="Arial",
            color="#35205E"
        ),
        coloraxis_colorbar=dict(
            title="Répondants",
            thickness=10,
            len=0.7
        )
    )

    fig_carte.update_geos(
        showframe=False,
        lataxis_range=[-58, 84],  # masque l'Antarctique pour gagner de la place
        showcoastlines=True,
        coastlinecolor="#FFFFFF",
        showland=True,
        landcolor="#F1ECF8",
        showcountries=True,
        countrycolor="#FFFFFF",
        showocean=True,
        oceancolor="#FFFFFF",
        bgcolor="rgba(0,0,0,0)"
    )

    afficher(fig_carte, "dash_carte")

# DEUXIEME LIGNE — NIVEAU D'ETUDES + SECTEURS

col_education, col_secteur = st.columns(
    [1, 1],
    gap="medium"
)

with col_education:

    st.subheader("Niveau d'études des répondants")

    # Calcul des effectifs
    education = (
        base["Education"]
        .dropna()
        .value_counts()
        .sort_values(ascending=True)
        .reset_index()
    )

    education.columns = [
        "Diplome",
        "Effectif"
    ]

    # Traduction des catégories
    education["Diplome"] = education["Diplome"].replace(
        traduction_education
    )

    # Création du diagramme circulaire (anneau)
    fig_education = px.pie(
        education,
        names="Diplome",
        values="Effectif",
        hole=0.4,
        color_discrete_sequence=[
            "#368FAD",
            "#45B8A5",
            "#6841B8",
            "#91A4BD",
            "#E7A54B",
            "#E47C72",
            "#75A9D1",
            "#C1B3D9"
        ]
    )

    # Affichage des pourcentages
    fig_education.update_traces(
        textinfo="percent",
        textposition="inside",
        hovertemplate=(
            "<b>%{label}</b><br>"
            "Effectif : %{value}<br>"
            "Part : %{percent}"
            "<extra></extra>"
        ),
        marker=dict(
            line=dict(
                color="white",
                width=2
            )
        )
    )

    # Personnalisation
    fig_education.update_layout(
        height=HAUT_LIGNE_2,
        margin=dict(l=10, r=10, t=6, b=6),
        showlegend=True,
        legend=dict(
            orientation="v",
            x=1,
            y=0.5,
            font=dict(size=10)
        ),
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(
            family="Arial",
            color="#30205E"
        )
    )

    afficher(fig_education, "dash_education")

with col_secteur:

    st.subheader("Secteurs d'activité des répondants")

    # Récupération des secteurs renseignés
    secteurs = (
        base["Industry"]
        .dropna()
        .value_counts()
    )

    # Exclusion de la catégorie "Other, please specify"
    secteurs_principaux = secteurs.drop(
        "Other, please specify",
        errors="ignore"
    )

    # Top 10 des secteurs (copie pour pouvoir ajouter une ligne sans avertissement)
    top_10 = secteurs_principaux.head(10).copy()

    # Regroupement des autres secteurs
    autres = secteurs_principaux.iloc[10:].sum()

    if autres > 0:
        top_10.loc["Autres secteurs"] = autres

    # Préparation du DataFrame
    df_secteurs = (
        top_10
        .sort_values(ascending=True)
        .reset_index()
    )

    df_secteurs.columns = [
        "Secteur",
        "Effectif"
    ]

    # Traduction des libellés
    df_secteurs["Secteur"] = df_secteurs["Secteur"].replace(
        traduction_secteurs
    )

    # Création du graphique
    fig_secteurs = px.bar(
        df_secteurs,
        x="Effectif",
        y="Secteur",
        orientation="h",
        text="Effectif",
        color_discrete_sequence=["#E7A54B"]
    )

    # Personnalisation des barres
    fig_secteurs.update_traces(
        textposition="outside",
        marker_color="#E7A54B",
        cliponaxis=False
    )

    # Mise en forme
    fig_secteurs.update_layout(
        height=HAUT_LIGNE_2,
        margin=dict(l=10, r=45, t=6, b=6),
        xaxis_title="Répondants",
        yaxis_title="",
        showlegend=False,
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(
            family="Arial",
            color="#30205E"
        ),
        xaxis=dict(
            tickfont=dict(size=10),
            gridcolor="#EAE3F7",
            zeroline=False
        ),
        yaxis=dict(
            tickfont=dict(size=10),
            showgrid=False
        )
    )

    afficher(fig_secteurs, "dash_secteurs")

# TROISIEME LIGNE — RECAPITULATIF DU PROJET
axes_projet = [
    ("1", "Utilisation de l'IA", "Combien de répondants utilisent l'IA, et à quelle fréquence ?"),
    ("2", "Outils d'IA", "Quels outils et quels fournisseurs sont les plus cités ?"),
    ("3", "Confiance", "Les réponses de l'IA inspirent-elles confiance aux développeurs ?"),
    ("4", "Productivité et perception", "L'IA facilite-t-elle leur travail ? Ce sont des perceptions déclarées."),
    ("5", "Profil des utilisateurs", "Étudiants, professionnels, expérience : qui utilise l'IA ?"),
]

cartes_html = "".join(
    '<div style="background:#F6F2FD;border:1px solid #D9CCF2;border-radius:12px;padding:12px 14px;">'
    '<div style="display:flex;align-items:center;gap:9px;margin-bottom:7px;">'
    f'<span style="width:26px;height:26px;border-radius:8px;background:#6841B8;color:#FFFFFF;font-weight:700;font-size:13px;display:flex;align-items:center;justify-content:center;flex:none;">{numero}</span>'
    f'<span style="font-size:14px;font-weight:700;color:#30205E;line-height:1.25;">{titre}</span>'
    '</div>'
    f'<div style="font-size:12.5px;line-height:1.45;color:#3A2F5B;">{question}</div>'
    '</div>'
    for numero, titre, question in axes_projet
)

st.markdown(
    '<div style="margin-top:18px;">'
    '<div style="font-size:17px;font-weight:700;color:#30205E;margin-bottom:8px;">Ce que nous explorons dans ce projet</div>'
    '<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:10px;align-items:stretch;">'
    + cartes_html +
    '</div>'
    '<div style="font-size:12px;line-height:1.4;color:#5E5478;margin-top:8px;">'
    'Chaque axe a ses propres filtres et indique la population concernée : qui, quelle année, combien de répondants. '
    'Données : enquête Stack Overflow 2026, répondants volontaires.'
    '</div>'
    '</div>',
    unsafe_allow_html=True
)