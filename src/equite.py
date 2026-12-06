import mlflow, pandas as pd
from fairlearn.metrics import MetricFrame, selection_rate, false_positive_rate
from sklearn.metrics import recall_score
mlflow.set_tracking_uri('http://127.0.0.1:5000')
m = mlflow.sklearn.load_model('models:/attrition@production')
te = pd.read_csv('data/prepare/test.csv')
X, y = te.drop(columns=['customerID', 'Churn']), te['Churn']
proba = m.predict_proba(X)[:, 1]
cible = (proba >= pd.Series(proba).quantile(0.80)).astype(int)     # top 20 % = clients cibles
groupes = {'genre': te['gender_Male'].map({0: 'femme', 1: 'homme'}),
           'senior': te['SeniorCitizen'].map({0: 'non senior', 1: 'senior'})}
for nom, g in groupes.items():
    mf = MetricFrame(metrics={'taux_ciblage': selection_rate, 'rappel': recall_score,
                              'fausses_alertes': false_positive_rate},
                     y_true=y, y_pred=cible, sensitive_features=g)
    print(f'--- {nom} ---'); print(mf.by_group.round(3).to_string())
    print('ecart max :', mf.difference().round(3).to_dict()); print()
