import os
import requests
from django.shortcuts import render
from .forms import ClientForm
from .models import Verification

API_URL = os.getenv('API_URL', 'http://127.0.0.1:8000')

GROUPES = [
    ('Profil', ['gender', 'SeniorCitizen', 'Partner', 'Dependents', 'tenure']),
    ('Services', ['PhoneService', 'MultipleLines', 'InternetService', 'OnlineSecurity', 'OnlineBackup',
                  'DeviceProtection', 'TechSupport', 'StreamingTV', 'StreamingMovies']),
    ('Contrat et facturation', ['Contract', 'PaperlessBilling', 'PaymentMethod', 'MonthlyCharges', 'TotalCharges']),
]

def entetes():
    return {'X-API-Key': os.environ.get('API_KEY', '')}   # la cle reste sur le serveur Django

def version_modele():
    try:
        return requests.get(f'{API_URL}/v1/model-info', headers=entetes(), timeout=2).json()['version']
    except Exception:
        return 'indisponible'

def client(request):
    form = ClientForm(request.POST or None)
    resultat, erreur = None, None
    if request.method == 'POST' and form.is_valid():          # 1) validation par Django
        try:
            r = requests.post(f'{API_URL}/v1/predict', json=form.cleaned_data,
                              headers=entetes(), timeout=5)    # 2) appel de l'API
            if r.status_code == 401:
                erreur = "Configuration : cle d'API refusee. Contactez l'equipe data."
            else:
                r.raise_for_status()
                resultat = r.json()
                d = form.cleaned_data
                Verification.objects.create(                   # 3) historique
                    contrat=d['Contract'], anciennete=d['tenure'], internet=d['InternetService'],
                    score=resultat['score_risque'], niveau=resultat['niveau'],
                    raisons=' ; '.join(resultat['raisons']),
                    version_modele=resultat['version_modele'], id_requete=resultat['id_requete'])
        except requests.RequestException:
            erreur = 'Service de prediction indisponible, reessayez plus tard.'
    return render(request, 'clients/client.html', {
        'form': form, 'groupes': [(t, [form[n] for n in noms]) for t, noms in GROUPES], 'resultat': resultat, 'erreur': erreur,
        'version': version_modele(), 'historique': Verification.objects.all()[:10]})

