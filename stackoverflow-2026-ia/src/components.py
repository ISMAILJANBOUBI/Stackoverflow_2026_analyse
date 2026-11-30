
# Composants visuels réutilisables du dashboard

import streamlit as st


def afficher_carte_graphique(titre, graphique, hauteur=400):
    # Affiche un graphique dans une carte avec un titre

    with st.container(border=True):
        st.subheader(titre)
        st.plotly_chart(
            graphique,
            use_container_width=True,
            height=hauteur
        )


def afficher_kpi(titre, valeur, sous_titre=None, couleur="#6841B8"):
    # Affiche un indicateur clé dans une carte avec une sparkline décorative

    with st.container(border=True):
        st.caption(titre)

        st.metric(
            label="",
            value=valeur,
            help=sous_titre
        )

        if sous_titre:
            st.caption(sous_titre)

            st.markdown(
            f"""
            <svg viewBox="0 0 320 30" width="100%"
                 xmlns="http://www.w3.org/2000/svg">
                <path d="M0 26 L25 23 L45 27 L67 18 L91 22
                         L115 14 L138 20 L162 10 L187 17
                         L210 7 L230 14 L254 5 L277 10
                         L300 2 L320 6 L320 30 L0 30 Z"
                      fill="{couleur}" opacity="0.10"/>
                <path d="M0 26 L25 23 L45 27 L67 18 L91 22
                         L115 14 L138 20 L162 10 L187 17
                         L210 7 L230 14 L254 5 L277 10
                         L300 2 L320 6"
                      fill="none"
                      stroke="{couleur}"
                      stroke-width="2"
                      stroke-linecap="round"
                      stroke-linejoin="round"/>
            </svg>
            """,
            unsafe_allow_html=True
        )
