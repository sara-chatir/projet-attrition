from fastapi.testclient import TestClient
import pandas as pd
from api.main import app, API_KEY, COLONNES
from src.features import preparer

client = TestClient(app)
CLE = {'X-API-Key': API_KEY}
CLIENT = {'gender': 'Female', 'SeniorCitizen': 0, 'Partner': 'No', 'Dependents': 'No',
          'tenure': 2, 'PhoneService': 'Yes', 'MultipleLines': 'No',
          'InternetService': 'Fiber optic', 'OnlineSecurity': 'No', 'OnlineBackup': 'No',
          'DeviceProtection': 'No', 'TechSupport': 'No', 'StreamingTV': 'Yes',
          'StreamingMovies': 'Yes', 'Contract': 'Month-to-month', 'PaperlessBilling': 'Yes',
          'PaymentMethod': 'Electronic check', 'MonthlyCharges': 95.5, 'TotalCharges': 190}

# --- API ---
def test_health_sans_cle():
    assert client.get('/health').status_code == 200

def test_predict_sans_cle_refuse():
    assert client.post('/v1/predict', json=CLIENT).status_code == 401

def test_predict_mauvaise_cle_refuse():
    assert client.post('/v1/predict', json=CLIENT, headers={'X-API-Key': 'faux'}).status_code == 401

def test_predict_ok():
    r = client.post('/v1/predict', json=CLIENT, headers=CLE)
    assert r.status_code == 200
    d = r.json()
    assert 0 <= d['score_risque'] <= 1
    assert d['niveau'] in ('faible', 'moyen', 'eleve')
    assert 1 <= len(d['raisons']) <= 3 and len(set(d['raisons'])) == len(d['raisons'])   # sans doublons

def test_valeur_invalide_422():
    assert client.post('/v1/predict', json={**CLIENT, 'Contract': '3 ans'}, headers=CLE).status_code == 422

def test_champ_manquant_422():
    incomplet = {k: v for k, v in CLIENT.items() if k != 'tenure'}
    assert client.post('/v1/predict', json=incomplet, headers=CLE).status_code == 422

def test_champ_inconnu_422():
    assert client.post('/v1/predict', json={**CLIENT, 'salaire': 9000}, headers=CLE).status_code == 422

def test_contrat_long_moins_risque():                     # coherence metier
    court = client.post('/v1/predict', json=CLIENT, headers=CLE).json()['score_risque']
    long_ = client.post('/v1/predict', json={**CLIENT, 'Contract': 'Two year'}, headers=CLE).json()['score_risque']
    assert long_ < court

# --- nettoyage des donnees ---
def test_preparer_un_seul_client():
    X = preparer(pd.DataFrame([{**CLIENT, 'Contract': 'Two year'}]), COLONNES)
    assert list(X.columns) == COLONNES                    # memes colonnes qu'a l'entrainement
    assert X['Contract_Two_year'].iloc[0] == 1            # l'encodage ne perd pas la categorie

def test_preparer_totalcharges_vide():
    X = preparer(pd.DataFrame([{**CLIENT, 'TotalCharges': ' '}]), COLONNES)
    assert X['TotalCharges'].iloc[0] == 0                 # vide -> 0, comme a l'entrainement
