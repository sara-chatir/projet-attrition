import sys, yaml, mlflow, shap, numpy as np, pandas as pd
fichier = sys.argv[1] if len(sys.argv) > 1 else 'data/clients_mois.csv'
c = yaml.safe_load(open('params.yaml'))['campagne']
df = pd.read_csv(fichier)
# --- meme nettoyage que preparer.py ---
df['TotalCharges'] = pd.to_numeric(df['TotalCharges'], errors='coerce').fillna(0)
ids = df.pop('customerID')
X = pd.get_dummies(df, drop_first=True, dtype=int)
cols = pd.read_csv('data/prepare/train.csv', nrows=0).columns.drop(['customerID', 'Churn'])
X = X.reindex(columns=cols, fill_value=0)
# --- score ---
mlflow.set_tracking_uri('http://127.0.0.1:5000')
m = mlflow.sklearn.load_model('models:/attrition@production')
cible = pd.DataFrame({'customerID': ids, 'score_risque': m.predict_proba(X)[:, 1].round(3)})
cible = cible.sort_values('score_risque', ascending=False).head(c['nb_contacts'])
cible.insert(0, 'rang', range(1, len(cible) + 1))
# --- raison principale : variable qui augmente le plus le risque (SHAP local) ---
def phrase(col, v):
    if col == 'tenure': return f'client recent ({v} mois)'
    if col.startswith('Contract_') and v == 0: return 'contrat mensuel sans engagement'
    if col == 'InternetService_Fiber optic' and v == 1: return 'abonne a la fibre (offre chere)'
    if col == 'PaymentMethod_Electronic check' and v == 1: return 'paiement par cheque electronique'
    if col == 'PaperlessBilling_Yes' and v == 1: return 'facture electronique'
    if col == 'MonthlyCharges': return f'facture mensuelle elevee ({v:.0f} $)'
    if col == 'TotalCharges': return f'faible montant total paye ({v:.0f} $)'
    if col.endswith('_Yes') and v == 0: return 'sans option ' + col[:-4]
    return f'{col} = {v}'
Xc = X.loc[cible.index]
sv = shap.TreeExplainer(m)(Xc)
vals = sv.values[:, :, 1] if sv.values.ndim == 3 else sv.values
top = vals.argmax(axis=1)                                   # colonne la plus "poussante"
cible['raison_principale'] = [phrase(Xc.columns[j], Xc.iloc[i, j]) for i, j in enumerate(top)]
# --- groupe temoin : tirage au hasard parmi les cibles ---
temoin = np.random.default_rng().random(len(cible)) < c['part_temoin']
cible['groupe'] = np.where(temoin, 'temoin', 'contact')
cible.to_csv('reports/ciblage.csv', index=False)
print(f"{len(df)} clients scores, {len(cible)} cibles : {(~temoin).sum()} a contacter, {temoin.sum()} en temoin")
print(cible.head(8).to_string(index=False))
print(); print('Raisons les plus frequentes :'); print(cible['raison_principale'].value_counts().head(5).to_string())
