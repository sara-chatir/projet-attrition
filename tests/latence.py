import os, time, statistics, requests
from dotenv import load_dotenv
load_dotenv()
CLIENT = {'gender': 'Female', 'SeniorCitizen': 0, 'Partner': 'No', 'Dependents': 'No',
          'tenure': 2, 'PhoneService': 'Yes', 'MultipleLines': 'No',
          'InternetService': 'Fiber optic', 'OnlineSecurity': 'No', 'OnlineBackup': 'No',
          'DeviceProtection': 'No', 'TechSupport': 'No', 'StreamingTV': 'Yes',
          'StreamingMovies': 'Yes', 'Contract': 'Month-to-month', 'PaperlessBilling': 'Yes',
          'PaymentMethod': 'Electronic check', 'MonthlyCharges': 95.5, 'TotalCharges': 190}
s = requests.Session()
cle = {'X-API-Key': os.environ['API_KEY']}
s.post('http://127.0.0.1:8000/v1/predict', json=CLIENT, headers=cle)        # chauffe
t = []
for _ in range(200):
    d = time.perf_counter()
    r = s.post('http://127.0.0.1:8000/v1/predict', json=CLIENT, headers=cle)
    t.append((time.perf_counter() - d) * 1000)
    assert r.status_code == 200
t.sort()
p50, p95 = statistics.median(t), t[int(0.95 * len(t)) - 1]
print(f'200 requetes | p50 = {p50:.1f} ms | p95 = {p95:.1f} ms | objectif p95 < 200 ms : {"OK" if p95 < 200 else "NON"}')
print('exemple de reponse :', r.json())
