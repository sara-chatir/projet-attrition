import yaml, os, pandas as pd, joblib
from sklearn.ensemble import RandomForestClassifier
p = yaml.safe_load(open('params.yaml'))['entrainement']
tr = pd.read_csv('data/prepare/train.csv')                # sortie de preparer.py
X = tr.drop(columns=['customerID', 'Churn'])              # variables
y = tr['Churn']                                           # cible
m = RandomForestClassifier(n_estimators=p['n_estimators'],
                           max_depth=p['max_depth'], random_state=42).fit(X, y)
os.makedirs('models', exist_ok=True)
joblib.dump(m, 'models/model.pkl')                         # sauvegarde du modele
print('entrainement : modele ecrit dans models/model.pkl')
