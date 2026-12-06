import sys, yaml, mlflow, pandas as pd
fichier = sys.argv[1] if len(sys.argv) > 1 else 'data/clients_mois.csv'
n = yaml.safe_load(open('params.yaml'))['campagne']['nb_contacts']
df = pd.read_csv(fichier)
# --- meme nettoyage que preparer.py ---
df['TotalCharges'] = pd.to_numeric(df['TotalCharges'], errors='coerce').fillna(0)
ids = df.pop('customerID')
X = pd.get_dummies(df, drop_first=True, dtype=int)
cols = pd.read_csv('data/prepare/train.csv', nrows=0).columns.drop(['customerID', 'Churn'])
X = X.reindex(columns=cols, fill_value=0)          # memes colonnes, meme ordre qu'a l'entrainement
# --- score ---
mlflow.set_tracking_uri('http://127.0.0.1:5000')
m = mlflow.sklearn.load_model('models:/attrition@production')
cible = pd.DataFrame({'customerID': ids, 'score_risque': m.predict_proba(X)[:, 1].round(3)})
cible = cible.sort_values('score_risque', ascending=False).head(n)
cible.insert(0, 'rang', range(1, len(cible) + 1))
cible.to_csv('reports/ciblage.csv', index=False)
print(f'{len(df)} clients scores, {len(cible)} cibles -> reports/ciblage.csv')
print(cible.head(5).to_string(index=False))
