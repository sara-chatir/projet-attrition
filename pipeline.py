import sys, subprocess, json, yaml, joblib, mlflow, mlflow.sklearn
P = yaml.safe_load(open('params.yaml'))
mlflow.set_tracking_uri('http://127.0.0.1:5000')
mlflow.set_experiment('attrition-pipeline')
with mlflow.start_run(run_name='pipeline'):                     # run parent
    for etape in ['preparer', 'entrainer', 'evaluer']:
        with mlflow.start_run(run_name=etape, nested=True):     # runs enfants
            subprocess.run([sys.executable, f'src/{etape}.py'], check=True)
    mets = json.load(open('reports/metrics.json'))
    mlflow.log_params({**P['preparation'], **P['entrainement']})
    mlflow.log_metrics(mets)
    mlflow.log_artifact('reports/confusion.png')
    seuil = P['validation']['seuil_pr_auc']
    if mets['pr_auc'] >= seuil:                                 # regle de validation
        mlflow.sklearn.log_model(joblib.load('models/model.pkl'), name='model',
                                 registered_model_name='attrition',
                                 skops_trusted_types=['sklearn.tree._tree.Tree'])
        print(f"modele accepte (PR-AUC {mets['pr_auc']} >= {seuil}) et enregistre")
    else:
        mlflow.set_tag('statut', 'refuse')
        raise SystemExit(f"modele refuse : PR-AUC {mets['pr_auc']} < seuil {seuil}")
