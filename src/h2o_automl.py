import h2o, pandas as pd, mlflow, mlflow.h2o
from h2o.automl import H2OAutoML
from sklearn.metrics import f1_score, average_precision_score
h2o.init(url='http://127.0.0.1:54321')                     # serveur du terminal 3
tr = pd.read_csv('data/prepare/train.csv').drop(columns='customerID')   # memes fichiers
te = pd.read_csv('data/prepare/test.csv')
htr = h2o.H2OFrame(tr)
hte = h2o.H2OFrame(te.drop(columns='customerID'))
htr['Churn'] = htr['Churn'].asfactor()                     # classification
aml = H2OAutoML(max_models=10, seed=42, exclude_algos=['DeepLearning'],
                sort_metric='AUCPR')
aml.train(y='Churn', training_frame=htr)
print(aml.leaderboard.as_data_frame()[['model_id', 'aucpr', 'auc']].head(8).to_string(index=False))
proba = aml.leader.predict(hte).as_data_frame()['p1'].values   # score de risque
y = te['Churn']
top = proba >= pd.Series(proba).quantile(0.80)
mets = {'f1': f1_score(y, (proba >= 0.5).astype(int)),
        'pr_auc': average_precision_score(y, proba),
        'rappel_top20': float(y[top].sum() / y.sum())}
print('modele retenu :', aml.leader.model_id)
print('h2o :', {k: round(v, 4) for k, v in mets.items()})
mlflow.set_tracking_uri('http://127.0.0.1:5000')
mlflow.set_experiment('attrition-comparaison')
with mlflow.start_run(run_name='h2o-automl-10'):
    mlflow.log_params({'outil': 'h2o', 'max_models': 10, 'modele': aml.leader.model_id})
    mlflow.log_metrics(mets)
    mlflow.h2o.log_model(aml.leader, name='model')
