import sys, json, yaml, numpy as np, pandas as pd
fichier = sys.argv[1] if len(sys.argv) > 1 else 'data/clients_mois.csv'
seuil = yaml.safe_load(open('params.yaml'))['derive']['seuil_psi']

ref = pd.read_csv('data/telco.csv').drop(columns=['customerID', 'Churn'])   # donnees d'entrainement
mois = pd.read_csv(fichier).drop(columns=['customerID'], errors='ignore')    # clients du mois
for d in (ref, mois):
    d['TotalCharges'] = pd.to_numeric(d['TotalCharges'], errors='coerce').fillna(0)

def psi(a, b):
    a, b = np.clip(a, 1e-4, None), np.clip(b, 1e-4, None)                    # evite log(0)
    return float(np.sum((b - a) * np.log(b / a)))

resultats = {}
for col in ref.columns:
    if not pd.api.types.is_numeric_dtype(ref[col]):                          # variable categorielle
        cats = ref[col].unique()
        a = ref[col].value_counts(normalize=True).reindex(cats, fill_value=0).values
        b = mois[col].value_counts(normalize=True).reindex(cats, fill_value=0).values
    else:                                                                    # variable numerique : 10 tranches
        bords = np.unique(np.quantile(ref[col], np.linspace(0, 1, 11)))
        a = np.histogram(ref[col], bords)[0] / len(ref)
        b = np.histogram(mois[col].clip(bords[0], bords[-1]), bords)[0] / len(mois)
    resultats[col] = round(psi(a, b), 4)

alertes = {c: v for c, v in resultats.items() if v > seuil}
json.dump({'fichier': fichier, 'seuil': seuil, 'psi': resultats, 'alertes': alertes},
          open('reports/derive.json', 'w'), indent=2)
for c, v in sorted(resultats.items(), key=lambda x: -x[1])[:6]:
    etat = 'FORTE' if v > seuil else 'moderee' if v > 0.10 else 'stable'
    print(f'{c:18s} PSI = {v:.3f}  {etat}')
if alertes:
    print(f'ALERTE DERIVE : {list(alertes)} -> reentrainement conseille'); sys.exit(1)
print('pas de derive forte')
