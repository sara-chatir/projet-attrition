import yaml, os, pandas as pd, joblib
from lightgbm import LGBMClassifier
p = yaml.safe_load(open('params.yaml'))['entrainement']
tr = pd.read_csv('data/prepare/train.csv')
X, y = tr.drop(columns=['customerID', 'Churn']), tr['Churn']
m = LGBMClassifier(**p, random_state=42, verbose=-1).fit(X, y)   # ** : tous les reglages du yaml
os.makedirs('models', exist_ok=True)
joblib.dump(m, 'models/model.pkl')
print('entrainement : LightGBM ecrit dans models/model.pkl')
