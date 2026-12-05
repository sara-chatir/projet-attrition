import pandas as pd, mlflow, mlflow.sklearn
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score, average_precision_score
tr = pd.read_csv('data/prepare/train.csv')               # memes fichiers que le pipeline
te = pd.read_csv('data/prepare/test.csv')
Xtr, ytr = tr.drop(columns=['customerID', 'Churn']), tr['Churn']
Xte, yte = te.drop(columns=['customerID', 'Churn']), te['Churn']
mlflow.set_tracking_uri('http://127.0.0.1:5000')
mlflow.set_experiment('attrition-comparaison')
with mlflow.start_run(run_name='reference-logreg'):
    m = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)).fit(Xtr, ytr)
    proba = m.predict_proba(Xte)[:, 1]
    top = proba >= pd.Series(proba).quantile(0.80)
    mets = {'f1': f1_score(yte, (proba >= 0.5).astype(int)),
            'pr_auc': average_precision_score(yte, proba),
            'rappel_top20': float(yte[top].sum() / yte.sum())}
    mlflow.log_param('modele', 'regression logistique')
    mlflow.log_metrics(mets)
    mlflow.sklearn.log_model(m, name='model')
    print('reference :', {k: round(v, 4) for k, v in mets.items()})
