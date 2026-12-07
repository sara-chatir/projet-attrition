import logging, time, uuid, os
from typing import Literal
import mlflow, shap, pandas as pd
from fastapi import FastAPI, Depends, HTTPException, Security
from fastapi.security import APIKeyHeader
from dotenv import load_dotenv
import secrets
from pydantic import BaseModel, ConfigDict, Field
from src.features import preparer, raisons

logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(message)s')
journal = logging.getLogger('attrition-api')

# --- 1. chargement unique au demarrage, par ALIAS ---
mlflow.set_tracking_uri(os.getenv('MLFLOW_TRACKING_URI', 'http://127.0.0.1:5000'))
MODELE_URI = 'models:/attrition@production'
modele = mlflow.sklearn.load_model(MODELE_URI)
VERSION = mlflow.MlflowClient().get_model_version_by_alias('attrition', 'production').version
COLONNES = list(modele.feature_names_in_)                # colonnes vues a l'entrainement
explainer = shap.TreeExplainer(modele)

# --- securite : cle d'API lue dans .env, jamais dans le code ---
load_dotenv()
API_KEY = os.environ['API_KEY']
def verifier_cle(cle: str = Security(APIKeyHeader(name='X-API-Key', auto_error=False))):
    if not cle or not secrets.compare_digest(cle, API_KEY):
        raise HTTPException(status_code=401, detail='cle API absente ou invalide')
app = FastAPI(title='API attrition telecom', version=f'modele v{VERSION}')

OuiNon = Literal['Yes', 'No']
Option = Literal['Yes', 'No', 'No internet service']

# --- 2. schema d'entree : un client brut, valeurs controlees ---
class Client(BaseModel):
    model_config = ConfigDict(extra='forbid')            # champ inconnu = refuse
    gender: Literal['Female', 'Male']
    SeniorCitizen: int = Field(ge=0, le=1)
    Partner: OuiNon
    Dependents: OuiNon
    tenure: int = Field(ge=0, le=120, description='anciennete en mois')
    PhoneService: OuiNon
    MultipleLines: Literal['Yes', 'No', 'No phone service']
    InternetService: Literal['DSL', 'Fiber optic', 'No']
    OnlineSecurity: Option
    OnlineBackup: Option
    DeviceProtection: Option
    TechSupport: Option
    StreamingTV: Option
    StreamingMovies: Option
    Contract: Literal['Month-to-month', 'One year', 'Two year']
    PaperlessBilling: OuiNon
    PaymentMethod: Literal['Electronic check', 'Mailed check',
                           'Bank transfer (automatic)', 'Credit card (automatic)']
    MonthlyCharges: float = Field(ge=0, le=500)
    TotalCharges: float = Field(ge=0, le=20000)

# --- 3. schema de sortie ---
class Prediction(BaseModel):
    score_risque: float
    niveau: Literal['faible', 'moyen', 'eleve']
    raisons: list[str]
    version_modele: str
    id_requete: str

# --- 4. routes ---
@app.get('/health')
def health():
    return {'statut': 'ok'}

@app.get('/v1/model-info', dependencies=[Depends(verifier_cle)])
def model_info():
    return {'nom': 'attrition', 'alias': 'production', 'version': VERSION, 'nb_variables': len(COLONNES)}

@app.post('/v1/predict', response_model=Prediction, dependencies=[Depends(verifier_cle)])
def predict(c: Client):
    debut = time.perf_counter()
    X = preparer(pd.DataFrame([c.model_dump()]), COLONNES)
    p = float(modele.predict_proba(X)[0, 1])
    niveau = 'eleve' if p >= 0.6 else 'moyen' if p >= 0.3 else 'faible'
    rid = str(uuid.uuid4())[:8]
    # --- 5. journal : resultat et duree, SANS les donnees du client ---
    journal.info('id=%s score=%.3f duree=%.1fms', rid, p, (time.perf_counter() - debut) * 1000)
    return Prediction(score_risque=round(p, 3), niveau=niveau, raisons=raisons(explainer, X)[0],
                      version_modele=VERSION, id_requete=rid)

