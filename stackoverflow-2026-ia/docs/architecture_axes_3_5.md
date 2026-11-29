# Architecture des axes 3 et 5

Responsable : Ayoub CHABBA. Ce document complète l'architecture générale du projet pour l'axe 3 (confiance dans l'IA) et l'axe 5 (profil des développeurs).

## Fonctionnalités et fichiers

| Fonctionnalité | Page (affichage) | Logique (sans Streamlit) | Fonctions principales |
| --- | --- | --- | --- |
| Indicateurs clés de confiance | `pages/3_Axe_3.py` | `src/axes/axe_3.py` | `part_modalites`, `part_confiance` |
| Répartition des réponses (confiance, opinion, tâches complexes) | `pages/3_Axe_3.py` | `src/axes/axe_3.py` | `recoder`, `distribution` |
| Croisement opinion × confiance | `pages/3_Axe_3.py` | `src/axes/axe_3.py` | `croisement` |
| Confiance selon le profil (âge, taille, études, pays) | `pages/3_Axe_3.py` | `src/axes/axe_3.py` | `solde_par_groupe`, `ajouter_ic`, `intervalle`, `ecart_etabli` |
| Profil des répondants (âge, statut, études, rôle, taille) | `pages/5_Axe_5.py` | `src/axes/axe_5.py` | `distribution`, `part_jeunes`, `part_salaries` |
| Expérience en programmation | `pages/5_Axe_5.py` | `src/axes/axe_5.py` | `tranche_experience`, `repartition_experience`, `annees_pratique_mediane` |
| Usage de l'IA selon le profil (filtre au choix) | `pages/5_Axe_5.py` | `src/axes/axe_5.py` | `utilise_ia`, `part_utilisateurs_ia`, `croisement_ia`, `ajouter_ic`, `CROISEMENTS_IA` |
| Matrice rôle × expérience | `pages/5_Axe_5.py` | `src/axes/axe_5.py` | `matrice_ia` |
| Jauges, sunburst de la confiance, bulles opinion × confiance par profil | `pages/3_Axe_3.py` | `src/axes/axe_3.py` | `part_modalites`, `part_par_groupe` |
| Répartition complète par groupe (barres empilées à 100 %) | les deux pages | `src/axes/axe_3.py`, `src/axes/axe_5.py` | `repartition_par_groupe`, `repartition_croisee` |
| France vs Monde (graphique en haltères avec IC) | les deux pages | `src/axes/axe_3.py`, `src/axes/axe_5.py` | `comparer_zones` |
| Explorer : carte de chaleur profil × indicateurs, seuil réglable | les deux pages | `src/axes/axe_3.py`, `src/axes/axe_5.py` | `part_par_groupe`, `outils_par_groupe` |
| Radar des outils d'IA selon l'expérience | `pages/5_Axe_5.py` | `src/axes/axe_5.py` | `indicateurs_outils`, `outils_par_groupe`, `OUTILS_IA` |
| Contrôle du recodage | `pages/3_Axe_3.py` | `src/axes/axe_3.py` | `controle_recodage` |
| Habillage, cartes KPI, jauges, encadrés, bloc « À retenir », filtre de périmètre | les deux pages | `src/theme.py` | `appliquer_theme`, `entete`, `carte_kpi`, `jauge`, `encadre`, `style_figure`, `bloc_retenir`, `perimetre_france` |
| Population sous chaque figure | les deux pages | `src/population.py` (socle commun) | `decrire(...).libelle()` |

## Circulation des données

1. `data/survey_results_public_2026.csv` est téléchargé par le projet (jamais versionné).
2. `src/data.py` : `charger_reponses(2026)` lit le fichier et vérifie sa présence.
3. La page appelle ce chargement dans une fonction `charger()` décorée par `@st.cache_data`.
4. Le filtre de périmètre (`perimetre_france`) applique `population.filtrer_france` si « France seulement » est actif.
5. Les fonctions de `src/axes/axe_3.py` ou `src/axes/axe_5.py` reçoivent ce DataFrame et renvoient des tableaux pandas (parts, effectifs, intervalles de confiance). Elles n'importent pas Streamlit et sont testées.
6. La page traduit les libellés, construit les figures Plotly, les met en forme avec `style_figure` et affiche sous chacune la population avec `population.decrire`.

## Cache et session

- **Cache** : `charger()` est mis en cache avec `@st.cache_data`. Le fichier de 120 Mo n'est lu qu'une fois par session serveur. Les calculs de l'axe sont rapides et ne sont pas mis en cache.
- **Session** (`st.session_state`) :
  - `perimetre_france` : périmètre choisi (Monde ou France), partagé entre les pages des axes 3 et 5. La clé du bouton (`_bouton_france`) est recopiée depuis cette valeur à chaque affichage, parce que Streamlit efface l'état d'un widget quand on change de page.
  - `a3_profil` : profil choisi dans l'axe 3.
  - `a5_croisement` : variable croisée avec l'usage de l'IA dans l'axe 5.
  - `a3_vue_profil`, `a3_quadrant`, `a3_zones`, `a3_explorer_profil`, `a3_explorer_seuil` : choix d'affichage de l'axe 3.
  - `a5_zones`, `a5_explorer_profil`, `a5_explorer_seuil` : choix d'affichage de l'axe 5.

## Choix de méthode

- **Population** : chaque figure indique qui (répondants, zone), l'année (2026) et le nombre de répondants ayant répondu à la question. Les répondants sont des volontaires : aucune part n'est présentée comme celle de tous les développeurs.
- **Recodage (axe 3)** : règles par motif dans `RECODAGE`, affichées dans la section « Méthode » de la page. « Font confiance » = très confiants + plutôt confiants ; « Confiant si vérifiable » est une confiance conditionnelle, comptée à part.
- **Utilisateur d'IA (axe 5)** : toute réponse à `AISelect` autre que « I don’t use AI tools ». L'apostrophe du CSV est typographique (’), d'où le motif `don.t`.
- **Réponses multiples** : `Employment` est découpé sur « ; » avant de compter ; une personne peut apparaître dans plusieurs catégories.
- **Tranches d'expérience** : 0-4, 5-9, 10-19 et 20 ans et plus. Choix de regroupement, pas un seuil officiel.
- **Comparaisons entre groupes** : seuls les groupes d'au moins 30 répondants sont affichés. Intervalle de confiance à 95 % par approximation normale ; un écart n'est dit établi que si les intervalles ne se chevauchent pas. Les croisements décrivent des associations, pas des causes.
- **Comparaison avec 2025** : non faite. Les libellés des questions de confiance ont changé entre les deux enquêtes, et aucune harmonisation n'a été écrite pour ces questions.

## Tests

- `tests/test_axe_3.py` : recodage, distributions, part de confiance, solde par groupe.
- `tests/test_axe_5.py` : parts d'âge et de salariés, médiane, réponses multiples.
- `tests/test_axes_3_5_complements.py` : intervalles de confiance, apostrophe typographique, seuil de 30 répondants, tranches d'expérience, répartitions croisées, comparaison France / Monde, outils d'IA, contrôle du recodage.

## Exploration

`notebooks/exploration_axes_3_5.ipynb` : colonnes disponibles, libellés réels, contrôle du recodage, apostrophe typographique, réponses multiples, arrondis des années de pratique, effectifs par groupe en France.
