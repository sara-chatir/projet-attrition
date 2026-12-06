import pandas as pd, mlflow, mlflow.sklearn
from flaml import AutoML
from sklearn.metrics import f1_score, average_precision_score
tr = pd.read_csv('data/prepare/train.csv')               # memes fichiers
te = pd.read_csv('data/prepare/test.csv')
Xtr, ytr = tr.drop(columns=['customerID', 'Churn']), tr['Churn']
Xte, yte = te.drop(columns=['customerID', 'Churn']), te['Churn']
a = AutoML()
a.fit(Xtr, ytr, task='classification', metric='ap',      # ap = PR-AUC
      estimator_list=['lgbm', 'rf', 'extra_tree', 'lrl1'],
      max_iter=60, time_budget=-1, seed=42, verbose=0)    # budget en essais : reproductible
proba = a.predict_proba(Xte)[:, 1]
top = proba >= pd.Series(proba).quantile(0.80)
mets = {'f1': f1_score(yte, (proba >= 0.5).astype(int)),
        'pr_auc': average_precision_score(yte, proba),
        'rappel_top20': float(yte[top].sum() / yte.sum())}
print('modele retenu :', a.best_estimator, '| config :', a.best_config)
print('flaml :', {k: round(v, 4) for k, v in mets.items()})
mlflow.set_tracking_uri('http://127.0.0.1:5000')
mlflow.set_experiment('attrition-comparaison')
with mlflow.start_run(run_name='flaml-60-essais'):
    mlflow.log_params({'outil': 'flaml', 'max_iter': 60, 'modele': a.best_estimator})
    mlflow.log_metrics(mets)
    mlflow.sklearn.log_model(a.model.estimator, name='model', serialization_format='cloudpickle')
