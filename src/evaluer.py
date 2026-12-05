import json, os, joblib, pandas as pd
import matplotlib; matplotlib.use('Agg')                   # pas de fenetre graphique
import matplotlib.pyplot as plt
from sklearn.metrics import f1_score, average_precision_score, ConfusionMatrixDisplay
te = pd.read_csv('data/prepare/test.csv')
X, y = te.drop(columns=['customerID', 'Churn']), te['Churn']
m = joblib.load('models/model.pkl')
proba = m.predict_proba(X)[:, 1]                           # score de risque
pred = (proba >= 0.5).astype(int)
# rappel dans le top 20 % : on garde les 20 % les plus risques
top = proba >= pd.Series(proba).quantile(0.80)
mets = {'f1': round(f1_score(y, pred), 4),
        'pr_auc': round(average_precision_score(y, proba), 4),
        'rappel_top20': round(y[top].sum() / y.sum(), 4)}
os.makedirs('reports', exist_ok=True)
json.dump(mets, open('reports/metrics.json', 'w'), indent=2)
ConfusionMatrixDisplay.from_predictions(y, pred)
plt.savefig('reports/confusion.png', dpi=110, bbox_inches='tight')
print('evaluation :', mets)
