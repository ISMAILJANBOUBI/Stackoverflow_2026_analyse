#Axe 1 — Utilisation de l'IA 

import pandas as pd

from src.harmonisation import preparer_donnees_categorielle
TRADUCTIONS_AIUSE = {
    "AI use is mostly optional and left up to individuals":
        "L'utilisation de l'IA est facultative et laissée au choix des individus",

    "My organization provides approved AI tools and guidance for how to use them":
        "Mon organisation fournit des outils IA approuvés et des recommandations",

    "Some teams actively encourage AI use, but practices vary across the organization":
        "Certaines équipes encouragent l'IA, mais les pratiques varient",

    "My organization expects some employees to use AI tools for certain types of work":
        "L'utilisation de l'IA est attendue pour certains travaux",

    "My organization measures or evaluates AI use as part of employee or team performance":
        "L'utilisation de l'IA est mesurée dans la performance des équipes",

    "My organization does not currently use AI tools or agents for work":
        "Mon organisation n'utilise actuellement pas l'IA",

    "Not sure":
        "Ne sait pas"
}
TRADUCTIONS_AIDAILY = {
    "4+ hours/day": "4 heures ou plus par jour",
    "2-4 hours/day": "2 à 4 heures par jour",
    "1-2 hours/day": "1 à 2 heures par jour",
    "<1 hour every day": "Moins d'1 heure chaque jour",
    "<1 hour and not every day": "Moins d'1 heure, pas tous les jours"
}
TRADUCTIONS_AIFREQ = {
    "Daily": "Quotidien",
    "Weekly": "Hebdomadaire",
    "Monthly or Infrequent": "Mensuel ou occasionnel"
}

TRADUCTIONS_SENTIMENT = {
    "Very favorable": "Très favorable",
    "Somewhat favorable": "Plutôt favorable",
    "Neutral": "Neutre",
    "Somewhat unfavorable": "Plutôt défavorable",
    "Very unfavorable": "Très défavorable",
    "Not sure": "Ne sait pas"
}

def preparer_aiuse(df: pd.DataFrame) -> pd.DataFrame:
#Prépare les données du graphique sur le niveau d'adoptionde l'IA dans les organisations.
#Entrée : DataFrame du sondage 2026
#Sortie : tableau avec les catégories effectifs et pourcentages


    donnees = preparer_donnees_categorielle(df, "AIUse")

    donnees["Categorie"] = donnees["Categorie"].replace(
        TRADUCTIONS_AIUSE
    )

    return donnees
def preparer_aidaily(df: pd.DataFrame) -> pd.DataFrame:
    # Prépare les données du graphique sur le temps d'utilisation quotidienne de l'IA.
    # Entrée : DataFrame du sondage 2026
    # Sortie : tableau avec catégories, effectifs et pourcentages

    donnees = preparer_donnees_categorielle(df, "AIDaily")

    donnees["Categorie"] = donnees["Categorie"].replace(
        TRADUCTIONS_AIDAILY
    )

    return donnees
def preparer_frequences_ai(df: pd.DataFrame) -> pd.DataFrame:
    # Prépare les fréquences d'utilisation des différents outils d'IA.
    # Entrée : DataFrame du sondage 2026
    # Sortie : tableau regroupant les outils et leurs fréquences.

    outils = {
        "AIFreq_1": "Assistants de codage IA",
        "AIFreq_2": "Chats IA généralistes",
        "AIFreq_3": "Agents IA / workflows",
        "AIFreq_4": "Outils IA internes"
    }

    resultats = []

    for colonne, nom_outil in outils.items():

        donnees = preparer_donnees_categorielle(df, colonne)

        donnees["Categorie"] = donnees["Categorie"].replace(
            TRADUCTIONS_AIFREQ
        )

        donnees["Outil"] = nom_outil

        resultats.append(donnees)

    tableau_final = pd.concat(resultats, ignore_index=True)

    return tableau_final

def calculer_taux_adoption_aiuse(df: pd.DataFrame) -> float:
#Calcule le pourcentage de répondants dont l'organisation utilise l'IA Exclut les réponses Organisation n'utilisant pas l'IA et Ne sait pas

    reponses = df["AIUse"].dropna().astype(str).str.strip()

    exclusions = [
        "My organization does not currently use AI tools or agents for work",
        "Not sure"
    ]

    total_valides = len(reponses)

    reponses_utilisation = reponses[~reponses.isin(exclusions)]

    total_utilisation = len(reponses_utilisation)

    taux = (total_utilisation / total_valides) * 100

    return round(taux, 2)

def calculer_taux_usage_quotidien_ai(df: pd.DataFrame) -> float:
#Calcule la part des répondants utilisant l'IA au moins une heure par jour.
#Entrée : DataFrame du sondage 2026
#Sortie : pourcentage d'utilisation quotidienne d'au moins 1 heure

    reponses = df["AIDaily"].dropna().astype(str).str.strip()

    categories_au_moins_1h = [
        "1-2 hours/day",
        "2-4 hours/day",
        "4+ hours/day"
    ]

    total_valides = len(reponses)

    utilisateurs_au_moins_1h = reponses[
        reponses.isin(categories_au_moins_1h)
    ]

    total_utilisateurs = len(utilisateurs_au_moins_1h)

    taux = (total_utilisateurs / total_valides) * 100

    return round(taux, 2)

def calculer_taux_sentiment_favorable_ai(df: pd.DataFrame) -> float:
    # Calcule la part des répondants ayant une opinion favorable de l'IA.
    # Exclut les réponses "Not sure" et les valeurs manquantes.

    reponses = df["AISentiment"].dropna().astype(str).str.strip()

    categories_favorables = [
        "Very favorable",
        "Somewhat favorable"
    ]

    categories_exclues = [
        "Not sure"
    ]

    reponses_exprimees = reponses[
        ~reponses.isin(categories_exclues)
    ]

    total_valides = len(reponses_exprimees)

    reponses_favorables = reponses_exprimees[
        reponses_exprimees.isin(categories_favorables)
    ]

    total_favorable = len(reponses_favorables)

    taux = (total_favorable / total_valides) * 100

    return round(taux, 2)
def preparer_sentiment_ai(df: pd.DataFrame) -> pd.DataFrame:
    # Prépare les données sur l'attitude des développeurs envers l'IA.
    # Entrée : DataFrame du sondage 2026
    # Sortie : tableau avec catégories, effectifs et pourcentages.

    donnees = preparer_donnees_categorielle(df, "AISentiment")

    donnees["Categorie"] = donnees["Categorie"].replace(
        TRADUCTIONS_SENTIMENT
    )

    return donnees