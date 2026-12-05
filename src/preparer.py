import yaml, os, pandas as pd
from sklearn.model_selection import train_test_split
p = yaml.safe_load(open('params.yaml'))['preparation']     # lit les reglages
df = pd.read_csv('data/telco.csv')
# --- nettoyage ---
df['TotalCharges'] = pd.to_numeric(df['TotalCharges'], errors='coerce').fillna(0)
df['Churn'] = (df['Churn'] == 'Yes').astype(int)          # Yes/No -> 1/0
ids = df.pop('customerID')                                 # on met l'identifiant de cote
df = pd.get_dummies(df, drop_first=True, dtype=int)        # texte -> 0/1
df.insert(0, 'customerID', ids)                            # on le remet en 1ere colonne
# --- decoupage ---
tr, te = train_test_split(df, test_size=p['test_size'],
                          random_state=p['random_state'], stratify=df['Churn'])
os.makedirs('data/prepare', exist_ok=True)
tr.to_csv('data/prepare/train.csv', index=False)
te.to_csv('data/prepare/test.csv', index=False)
print('preparation :', len(tr), 'clients train /', len(te), 'clients test')
