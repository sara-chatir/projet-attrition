# Prévision de l'attrition chez un opérateur télécom

Projet MLOps n°18 — Module *Déploiement d'applications intelligentes* — EMSI Rabat
Auteure : **Mariyam Mghari** (4e année, IA & Science des Données)

---

## 1. Contexte et objectif

Chaque mois, l'opérateur veut **identifier les clients susceptibles de résilier** pour cibler une **campagne de rétention au budget limité**.

Ce que le projet livre :
- un **traitement par lots mensuel** qui produit un **fichier de ciblage** (`reports/ciblage.csv`) ;
- une **estimation du gain net** de la campagne (marge et coût de l'offre compris) ;
- une **discussion risque vs effet de l'action** (le piège du sujet) ;
- une **API** de prédiction, une **application web** (conseiller) et une **application mobile** ;
- toute la chaîne MLOps : suivi des expériences, versionnement, tests, conteneur, orchestration, surveillance.

Données : **Telco Customer Churn** (Kaggle) — 7043 clients, 26,5 % de départs.

---

## 2. Architecture

```
                 data/telco.csv  (versionné par DVC)
                        │
        ┌───────────────▼────────────────┐
        │  Pipeline (DVC + MLflow)       │  preparer → entrainer → evaluer
        │  params.yaml + garde-fou PR-AUC│  → registre MLflow « attrition »
        └───────────────┬────────────────┘
                        │ alias @production
        ┌───────────────▼────────────────┐
        │  API FastAPI (Docker)          │  /health  /v1/model-info  /v1/predict
        │  clé API + CORS + SHAP         │
        └──────┬─────────────────┬───────┘
               │                 │
     ┌─────────▼──────┐   ┌──────▼──────────┐
     │ Web : Django   │   │ Mobile : React  │
     │ (port 8002)    │   │ Native / Expo   │
     └────────────────┘   └─────────────────┘

  Prefect : réentraînement mensuel (dérive PSI → dvc repro → garde-fou → registre)
  Node-RED : bouton « réentraîner » + surveillance de l'API (alertes.log)
  Lot mensuel : src/cibler.py → reports/ciblage.csv  ;  src/gain.py → gain net
```

---

## 3. Choix des technologies (et pourquoi)

| Besoin | Options étudiées (TP) | Choix | Justification |
|---|---|---|---|
| AutoML | H2O, FLAML | **FLAML (LightGBM)** | PR-AUC équivalente à H2O (0,654 vs 0,652) mais modèle de **0,12 Mo**, prédiction en **7 ms** contre 531 ms pour H2O, et **pas de serveur Java** à déployer |
| Low-code | Orange, KNIME | **Orange** | Comparaison et explicabilité **sans code** pour valider les résultats Python ; reste hors production (difficile à automatiser) |
| Suivi | MLflow | **MLflow** | Expériences, registre, alias `@production` |
| Versionnement données | DVC | **DVC** | Pipeline reproductible (`dvc repro`), retour arrière possible |
| API | FastAPI | **FastAPI** | Validation Pydantic, documentation automatique, rapide |
| Web | Flask, Django | **Django** | Formulaire, base de données (historique), interface admin incluses |
| Mobile | Flutter, React Native | **React Native (Expo)** | JavaScript, test immédiat dans le navigateur et sur téléphone (Expo Go) |
| Orchestration | Prefect, Node-RED | **Prefect + Node-RED** | Prefect pour le flux planifié ; Node-RED pour le déclenchement manuel et la surveillance |

---

## 4. Structure du dépôt

```
data/            telco.csv (DVC), prepare/ (train/test)
src/             preparer, entrainer, evaluer, features, cibler, gain,
                 expliquer, equite, derive, h2o_automl, flaml_automl, ...
api/             main.py (FastAPI)
tests/           test_api.py (10 tests), latence.py, verifier_cors.py
web_django/      application web (conseiller)
app_mobile/      application mobile (Expo)
nodered/         flows.json
orange/          comparaison_modeles.ows
pipeline.py      pipeline MLflow (runs parent/enfants + garde-fou)
flow_mlops.py    flux Prefect de réentraînement
dvc.yaml         étapes DVC        params.yaml   paramètres
Dockerfile       image de l'API    MODEL_CARD.md fiche modèle
```

---

## 5. Lancement

Dans chaque terminal :
```powershell
cd C:\projets\projet-attrition
.venv\Scripts\Activate.ps1
```

| Service | Commande | Adresse |
|---|---|---|
| MLflow | `mlflow server --host 127.0.0.1 --port 5000 --backend-store-uri sqlite:///mlflow.db --default-artifact-root ./mlartifacts` | http://127.0.0.1:5000 |
| API | `$env:OPENBLAS_NUM_THREADS="1"; $env:MODELE_DIR="model_export"; uvicorn api.main:app --port 8000` | http://127.0.0.1:8000/docs |
| API (Docker) | `docker run -d --name attrition-api -p 8000:8000 --env-file .env attrition-api:v6` | idem |
| Web | `cd web_django; python manage.py runserver 8002` | http://127.0.0.1:8002 |
| Mobile | `cd app_mobile; npm run web` | http://localhost:8081 |
| Prefect | `prefect server start` puis `prefect worker start --pool pool-attrition` | http://127.0.0.1:4200 |
| Node-RED | `npx node-red` | http://127.0.0.1:1880 |

Fichiers de configuration à créer à partir des exemples : `.env` (depuis `.env.example`) et `app_mobile/src/config.js` (depuis `config.example.js`).

---

## 6. Pipeline et reproductibilité

- `dvc repro` enchaîne **preparer → entrainer → evaluer** ; seules les étapes modifiées sont relancées.
- Tous les réglages sont dans **`params.yaml`** (split, hyperparamètres, seuils, paramètres de campagne).
- **Garde-fou** : un modèle n'est enregistré que si **PR-AUC ≥ 0,64**. Le seuil initial de 0,60 laissait passer un modèle dégradé (profondeur 1) ; il a été relevé.
- Chaque run est suivi dans MLflow ; le modèle servi est `models:/attrition@production` (version 6).

---

## 7. Comparaison des modèles (jeu de test : 1761 clients)

| Modèle | PR-AUC | Remarque |
|---|---|---|
| Régression logistique (référence) | 0,636 | simple, déjà solide |
| Random Forest (200 arbres, profondeur 8) | 0,655 | |
| H2O AutoML (Stacked Ensemble) | 0,652 | 531 ms / prédiction, serveur Java |
| **FLAML (LightGBM)** — retenu | **0,654** | 0,12 Mo, 7 ms |

Modèle en production : F1 = 0,58 ; **rappel sur le top 20 % = 0,50** (la moitié des départs se trouvent dans les 20 % de clients les plus à risque).

**Validation sans code avec Orange** (mêmes fichiers train/test) : régression logistique AUC 0,847, Random Forest 0,833, Gradient Boosting 0,845. Même conclusion : les modèles sont proches, la limite vient des données et non de l'outil.

---

## 8. Ciblage mensuel et gain net

`src/cibler.py` lit les clients du mois (`data/clients_mois.csv`), calcule le score, la **raison principale** (SHAP) et produit **`reports/ciblage.csv`** : les **200 clients** à contacter, dont **10 % mis de côté en groupe témoin**.

Hypothèses (`params.yaml`) : marge 30 % de la facture, rétention sur 12 mois, 30 % d'acceptation de l'offre, offre à 50 $.

| Scénario | Gain net estimé |
|---|---|
| 200 clients ciblés par le modèle | **+2 451 $** |
| Nombre optimal (≈ 270 clients) | **+3 127 $** |
| 200 clients tirés au hasard | **−5 569 $** |

Le modèle transforme une campagne perdante en campagne rentable. Au-delà de ~270 contacts, le coût des offres dépasse la marge récupérée.

---

## 9. Risque vs effet de l'action (le piège du sujet)

Le modèle prédit un **risque** de départ, pas l'**effet** de l'offre. Parmi les clients les plus à risque :
- certains **partiront quoi qu'on fasse** (déménagement, offre concurrente bien moins chère) → l'offre est perdue ;
- certains **seraient restés de toute façon** → l'offre est un cadeau inutile ;
- seuls les clients **« persuadables »** rapportent vraiment.

Notre réponse :
1. **Groupe témoin** : 10 % des clients ciblés ne reçoivent pas l'offre. En comparant les départs témoin vs contactés, on mesure l'**effet réel** de la campagne.
2. Après quelques mois, ces données permettent un **modèle d'uplift** (cibler l'effet et non le risque).
3. Les **raisons SHAP** aident le conseiller à adapter l'offre (ex. contrat mensuel → proposer un engagement 1 an).

---

## 10. Explicabilité et équité

- **SHAP** (global et par client) : ancienneté faible, contrat mensuel, fibre optique et paiement par chèque électronique augmentent le risque. Orange (*Explain Model*) donne les mêmes variables principales.
- **Fairlearn** : pas d'écart notable selon le genre (< 0,015). Les **seniors** sont ciblés 2,3 fois plus et subissent plus de fausses alertes (21 % contre 7 %) → point d'attention documenté dans `MODEL_CARD.md`.

---

## 11. API, tests et conteneur

- Routes : `GET /health`, `GET /v1/model-info`, `POST /v1/predict` → score, niveau (faible / moyen / élevé), 3 raisons, version du modèle, identifiant de requête.
- Sécurité : clé `X-API-Key` (401 sinon), CORS limité aux origines autorisées, validation stricte des entrées (422), journal sans données client.
- **10 tests pytest** passent. Ils ont détecté un vrai bug : LightGBM remplace les espaces des noms de colonnes par `_`, les colonnes ne correspondaient plus ; corrigé dans `src/features.py`.
- Latence : p50 = 33 ms, **p95 = 36 ms**.
- **Docker** : image `python:3.11-slim`, utilisateur non-root, modèle exporté dans l'image (265 Mo compressée).

---

## 12. Applications web et mobile

Les deux applications appellent **la même API**. Un même client donne le même score (69 %) sur le web et le mobile ; chaque appel est traçable par son identifiant de requête.
- **Web (Django)** : formulaire complet, jauge de risque, raisons, historique des vérifications (base SQLite, admin).
- **Mobile (React Native)** : version légère pour le conseiller sur le terrain.
- Si l'API est arrêtée, les applications affichent « Service de prédiction indisponible ».

---

## 13. Orchestration et surveillance

- **Dérive** (`src/derive.py`) : indice PSI par variable par rapport aux données d'entraînement ; alerte si PSI > 0,25. Données normales : PSI < 0,01 ; dérive simulée : MonthlyCharges 1,62 → alerte.
- **Prefect** (`flow_mlops.py`) : surveiller la dérive → `dvc repro` → contrôler la PR-AUC → enregistrer dans MLflow. Planifié **le 1er de chaque mois à 6 h**. Un modèle dégradé (PR-AUC 0,38) est bloqué par le garde-fou.
- **Node-RED** : un bouton déclenche le réentraînement Prefect ; un flux vérifie `/health` toutes les 30 s et écrit les pannes dans `reports/alertes.log`.

---

## 14. Limites et pistes

- Hypothèses de campagne (acceptation 30 %, offre 50 $) à valider sur le terrain.
- Le modèle mesure le risque, pas l'effet : un modèle d'uplift nécessite les résultats du groupe témoin.
- Données Kaggle statiques : la dérive est simulée.
- Déploiement local ; l'image Docker est prête pour un hébergement en ligne.
- Pistes : pages « ciblage mensuel » et « gain net » dans l'application web, calibrage des probabilités.
