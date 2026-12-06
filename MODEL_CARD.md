# Fiche modèle — `attrition` (version 6, alias @production)

## Usage prévu
Classer chaque mois les clients d'un opérateur télécom selon leur risque de résiliation,
pour aider une équipe humaine à choisir qui contacter dans une campagne de rétention à budget limité.

## Usages exclus
- Aucune décision automatique envers un client (le conseiller valide chaque contact).
- Ne pas utiliser pour refuser un service, fixer un prix ou évaluer une personne.

## Données
- « Telco Customer Churn » (Kaggle, IBM) : 7 043 clients, 20 variables, cible `Churn` (26,5 % de départs).
- Découpage fixe : 75 % entraînement / 25 % test (graine 42, stratifié). Données versionnées avec DVC.
- Aucune donnée directement identifiante dans le dépôt Git.

## Modèle
- LightGBM, configuration trouvée par FLAML (60 essais, graine 42), entraîné par `pipeline.py`.
- Comparé à : régression logistique (référence), Random Forest, H2O AutoML (StackedEnsemble).

## Performances (jeu de test, 1 761 clients)
| Métrique | Valeur |
|---|---|
| PR-AUC | 0,654 |
| Rappel dans le top 20 % | 0,50 |
| F1 (seuil 0,5) | 0,58 |
| Latence (1 761 clients) | 7 ms |
| Taille | 0,12 Mo |

Gain net estimé (hypothèses de `params.yaml`) : +2 451 $ pour 200 contacts, maximum +3 127 $ vers 270 contacts.
Un ciblage au hasard perd de l'argent quel que soit le budget.

## Explicabilité
- SHAP : variables principales = ancienneté (`tenure`), type de contrat, fibre optique.
- Chaque client ciblé reçoit une raison principale en langage courant.

## Équité (Fairlearn, top 20 %)
- Genre : écarts < 0,015 (aucun écart notable).
- Seniors : ciblés 2,3 fois plus et 3 fois plus de fausses alertes (21 % contre 7 %).
  L'écart reflète un taux de départ réellement plus élevé, mais les seniors sont plus souvent sollicités à tort.
  Mesure : validation humaine avant contact, suivi mensuel de l'écart.

## Limites
- Le modèle prédit un **risque**, pas l'**effet** de l'offre : certains clients ciblés partiront quoi qu'on fasse.
  Un groupe témoin (10 % des cibles) est prévu pour mesurer l'effet réel.
- Plafond de performance ≈ 0,65 de PR-AUC : la limite vient des données disponibles.
- Hypothèses économiques (marge, acceptation, coût de l'offre) à confirmer par le métier.
- Données d'un seul opérateur américain : à revalider sur des données locales.

## Revue
Dernière mise à jour : décembre 2026. Prochaine revue : à chaque réentraînement ou en cas de dérive détectée.
