import sys, yaml, mlflow, numpy as np, pandas as pd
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
# --- groupe temoin : tirage au hasard parmi les cibles ---
rng = np.random.default_rng()
temoin = rng.random(len(cible)) < c['part_temoin']
cible['groupe'] = np.where(temoin, 'temoin', 'contact')
cible.to_csv('reports/ciblage.csv', index=False)
print(f"{len(df)} clients scores, {len(cible)} cibles : "
      f"{(~temoin).sum()} a contacter, {temoin.sum()} en groupe temoin")
print(cible.head(8).to_string(index=False))
