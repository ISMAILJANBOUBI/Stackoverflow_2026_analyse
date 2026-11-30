# Architecture de l'axe 4 — Utilité perçue et freins

Question de l'axe : **à quoi l'IA sert-elle vraiment aux développeurs, et qu'est-ce qui les freine ?**
Ce document complète `ARCHITECTURE.md` pour l'axe 4. Branche : `axe-4`.

## Questions de l'enquête 2026 utilisées

| Colonne(s) | Question (résumé) | Type | Rôle dans l'axe |
| --- | --- | --- | --- |
| `AIImpact_1` à `AIImpact_7` | Utilité de l'IA pour 7 tâches | matrice, 1 réponse par tâche | utilité perçue |
| `AISat_1` à `AISat_7` | Effet de l'IA sur la satisfaction pour ces 7 tâches | matrice | utilité ressentie |
| `Disruption` | Erreurs de l'IA qui ont coûté le plus de temps | choix multiples (`;`) | frein n°1 : la qualité |
| `AIAvoid` | Évitez-vous l'IA ? Pour quelle raison principale ? | choix unique | frein : le rejet |
| `JobEaseAI_k`, `JobDifficultyAI_k` | L'IA est-elle une raison de ce qui a rendu le travail plus facile / difficile ? | matrice, posée sur le facteur choisi | effet sur le travail |
| `Age`, `OrgSize`, `Education`, `YearsCode`, `Industry`, `WorkSetting`, `Country` | Profil | | croisements |

Les 7 tâches (même ordre dans `AIImpact` et `AISat`) : 1 Conception, 2 Implémentation, 3 Revue de code,
4 Débogage / refactorisation, 5 Documentation, 6 Exploration d'architecture, 7 Communication.

## Fonctionnalités et fichiers

Style commun de l'application (`entete`, `carte_kpi`, `style_figure`, `bloc_retenir` de `src/theme.py`).
Un onglet par thème, deux graphiques par onglet, et **aucun graphique en barres** (il y en a déjà beaucoup
dans les autres axes). Chaque représentation part de la question posée : comparer des catégories → dot plot ;
deux variables numériques → nuage de points ; parties d'un tout → sunburst ; deux groupes → haltères ;
matrice → carte de chaleur. Pas de distribution ni de série temporelle dans cet axe (pas de comparaison avec 2025).

| Onglet | Graphique | Logique : `src/axes/axe_4.py` | Type |
| --- | --- | --- | --- |
| (en haut) | 4 cartes KPI | `synthese_utilite`, `synthese_satisfaction`, `erreurs_couteuses`, `part_evite` | `carte_kpi` |
| Utilité | Utilité perçue selon la tâche | `synthese_utilite` | dot plot avec IC (comparer des catégories) |
| Utilité | Utile et agréable ? | `utilite_vs_satisfaction` | nuage à bulles en 4 quadrants |
| Freins | Erreurs qui coûtent le plus de temps | `erreurs_couteuses` | dot plot (comparer des catégories ; choix multiples, pas un tout) |
| Freins | Qui évite l'IA, et pourquoi ? | `evitement` | sunburst (évite / n'évite pas, puis raisons) |
| Travail & France | L'IA a-t-elle changé la difficulté du travail ? | `ia_cause_travail` | deux jauges |
| Travail & France | La France se distingue-t-elle ? | `comparer_france_monde` | haltères avec IC |
| Explorer | Utilité par tâche selon le profil | `indicateur_par_groupe`, `tranche_experience` | carte de chaleur, un seul menu « Comparer selon » |
| À retenir | 3 chiffres et message | résultats ci-dessus | `bloc_retenir` |
| (en bas) | Méthode et contrôles | `controle_recodage` | expander |

`comparer_profil` et `ecart_etabli` restent disponibles dans la logique et testés.

## Circulation des données

```
data/survey_results_public_2026.csv        (téléchargé par scripts/download_data.py, jamais versionné)
  -> src/data.py : load_survey_data()      (vérifie la présence des fichiers ; @st.cache_data : lu une seule fois)
  -> pages/4_Axe_4.py : charger()          (garde les réponses, compatible avec l'ancien charger_reponses)
  -> src/theme.py : perimetre_france()     (France ou Monde, gardé dans st.session_state)
  -> src/population.py : filtrer_france()
  -> src/axes/axe_4.py                     (recodage, parts, IC 95 % : DataFrames pandas)
  -> pages/4_Axe_4.py                      (traduction, figures Plotly, population sous chaque figure)
```

## Mise en page

**Un onglet par thème, deux graphiques côte à côte par onglet** (Utilité · Freins · Travail & France · Explorer · À retenir). Toutes les figures passent par `compact()` (hauteur commune `H = 360` px, marges serrées) puis `style_figure()` du thème commun, pour que chaque onglet tienne sur un écran.

## Cache et session

- **Cache** (`@st.cache_data`) : le chargement du CSV, dans `src/data.py` (`load_survey_data`). Les calculs de l'axe prennent quelques
  dizaines de millisecondes, ils ne sont pas mis en cache.
- **Session** (`st.session_state`) :
  - `perimetre_france` : périmètre partagé avec les autres axes (fonction commune de `src/theme.py`).
  - `a4_exclure_na` : exclure ou non « Non applicable » du calcul d'utilité.
  - `a4_profil` : profil choisi dans « Comparer selon » (expérience, âge, taille, études) ; seuil fixe de 30 répondants par case.
  - `a4_comparaison` : indicateurs comparés entre la France et le reste du monde.

## Choix de méthode

- **Recodage** par règles (motif → modalité française), dans l'ordre : la première règle qui correspond l'emporte.
  Deux pièges : « More impractical than useful, not useful » contient « useful » (d'où l'ancre `^`) ;
  « contributed, but were not the main reason » contient « main reason » (d'où « contributed » testé en premier).
  Un `.` remplace l'apostrophe, droite ou typographique.
- **Rien n'est perdu en silence** : `controle_recodage` compte les réponses non reconnues ; le tableau est affiché
  dans la page (section « Méthode »).
- **Utile** = « Useful » + « Very useful ». Par défaut, la base exclut « Not applicable » (ceux qui ne font pas
  la tâche) ; un interrupteur permet de les réintégrer.
- **Solde de satisfaction** = % améliorée − % dégradée, en points.
- **Choix multiples** (`Disruption`) : découpés sur `;`, chaque personne compte une fois par erreur, part calculée
  sur les répondants à la question. Le total dépasse 100 %.
- **JobEaseAI / JobDifficultyAI** : la question n'est posée que sur le facteur choisi par le répondant ;
  les effectifs varient donc d'un facteur à l'autre, et les facteurs de moins de 30 répondants sont masqués.
- **Comparaisons** : groupes d'au moins 30 répondants (seuil réglable par le lecteur), IC à 95 % par la méthode de
  Wilson (fiable pour les petits effectifs de la France). Un écart n'est « établi » que si les IC ne se chevauchent
  pas. Ce sont des associations, pas des causes.
- **Population** : chaque figure affiche qui, l'année (2026) et l'effectif réel de la question ; mention systématique
  du caractère volontaire de l'enquête.
- **Pas de comparaison avec 2025** : ces questions n'existent pas sous cette forme en 2025 ; aucune harmonisation
  n'est écrite, donc aucune comparaison n'est faite.

## Tests

`tests/test_axe_4.py` (23 tests, données fictives avec les libellés réels de 2026) : recodages et leurs pièges,
réponse inconnue signalée, base avec ou sans « Non applicable », sommes à 100 %, solde, choix multiples,
évitement, rôle de l'IA, seuil de 30, indicateur par répondant, France / reste du monde, IC de Wilson,
tranches d'expérience, contrôle du recodage, comparaison d'un profil aux autres.

## Exploration

`notebooks/exploration_axe_4.ipynb` : libellés réels, contrôle du recodage, effectifs en France, premiers chiffres
à comparer avec la restitution officielle (survey.stackoverflow.co/2026).
