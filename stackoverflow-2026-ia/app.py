
# DASHBOARD PRINCIPAL — STACK OVERFLOW 2026
import plotly.graph_objects as go
import pandas as pd
import plotly.express as px
import streamlit as st
from interface import reponses_2026
from src.population import filtrer_france

st.set_page_config(
    page_title="Stack Overflow 2026 | Dashboard",
    layout="wide"
)

# STYLE GLOBAL


st.markdown("""
<style>

.block-container {
    padding-top: 1rem !important;
    padding-bottom: 0.5rem !important;
}

/* Bandeau principal */
/* Bandeau principal */
.dashboard-header {
    background: linear-gradient(120deg, #30205E, #6841B8, #9071D4);
    padding: 28px 28px;
    border-radius: 18px;
    margin-bottom: 12px;
    color: white;
    overflow: visible;
    min-height: fit-content;
}

/* Petit badge */
/* Petit badge */
.dashboard-badge {
    display: inline-flex;
    align-items: center;
    padding: 7px 12px;
    font-size: 11px;
    line-height: 1.6;
    height: auto;
    overflow: visible;
    white-space: normal;
    border-radius: 20px;
    margin-bottom: 12px;
}

/* Titre */
.dashboard-title {
    font-size: 30px;
    font-weight: 700;
    margin: 0;
    color: white;
}

/* Sous-titre */
.dashboard-subtitle {
    font-size: 13px;
    color: #E8DFFF;
    margin-top: 6px;
}

/* Espacement global */
div[data-testid="stVerticalBlock"] {
    gap: 0.6rem;
}

</style>
""", unsafe_allow_html=True)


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
<div class="dashboard-subtitle">Une enquête sur les pratiques, les compétences et l'évolution de la communauté des développeurs <div class="dashboard-subtitle">
    À travers les données de l'enquête Stack Overflow 2026, ce tableau de bord explore la place de l'intelligence artificielle dans le quotidien des développeurs : son adoption, ses usages, leur perception et son impact sur leurs pratiques professionnelles.
</div></div>
</div>
""", unsafe_allow_html=True)


# FILTRE DU PERIMETRE

pays_disponibles = sorted(
    df["Country"].dropna().unique().tolist()
)

options_pays = ["Tous pays"] + pays_disponibles

perimetre = st.selectbox(
    "Zone étudiée",
    options_pays,
    key="perimetre"
)

if perimetre == "Tous pays":
    base = df
else:
    base = df[df["Country"] == perimetre]

#base = filtrer_france(df) if perimetre == "France" else df

# PREMIERE LIGNE — LANGAGES + CARTE


col_langages, col_carte = st.columns(
    [1, 1],
    gap="medium"
)

# GRAPHIQUE — LANGAGES LES PLUS UTILISES

with col_langages:

    st.subheader("Langages les plus utilisés")

    # Récupération des langages déclarés
    langages = (
        base["LanguagesHaveWorkedWith"]
        .dropna()
        .str.split(";")
        .explode()
    )

    # Nettoyage des valeurs
    langages = langages.str.strip()
    langages = langages[langages != ""]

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
        marker_color="#6841B8"
    )

    fig_langages.update_layout(
        height=330,
        margin=dict(
            l=10,
            r=10,
            t=25,
            b=25
        ),
        xaxis_title="",
        yaxis_title="Nombre de répondants",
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

    st.plotly_chart(
        fig_langages,
        use_container_width=True
    )

# DEUXIEME LIGNE — NIVEAU D'ETUDES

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

    education["Diplome"] = education["Diplome"].replace(
        traduction_education
    )

    # Création du graphique
   
    # Création du diagramme circulaire
    fig_education = px.pie(
        education,
        names="Diplome",
        values="Effectif",
        hole=0,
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
        height=380,
        margin=dict(
            l=10,
            r=10,
            t=25,
            b=10
        ),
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

    st.plotly_chart(
        fig_education,
        use_container_width=True
    )


    fig_education.update_layout(
        height=380,
        margin=dict(
            l=10,
            r=45,
            t=25,
            b=25
        ),
        xaxis_title="Nombre de répondants",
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

    # Top 10 des secteurs
    top_10 = secteurs_principaux.head(10)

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
        marker_color="#E7A54B"
    )

    # Mise en forme
    fig_secteurs.update_layout(
        height=380,
        margin=dict(
            l=10,
            r=45,
            t=25,
            b=25
        ),
        xaxis_title="Nombre de répondants",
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

    st.plotly_chart(
        fig_secteurs,
        use_container_width=True
    )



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
        height=330,
        margin=dict(l=0, r=0, t=10, b=0),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(
            family="Arial",
            color="#35205E"
        ),
        coloraxis_colorbar=dict(
            title="Répondants",
            thickness=12,
            len=0.65
        )
    )

    fig_carte.update_geos(
        showframe=False,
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

    st.plotly_chart(
        fig_carte,
        use_container_width=True
    )


base = filtrer_france(df) if perimetre == "France" else df



