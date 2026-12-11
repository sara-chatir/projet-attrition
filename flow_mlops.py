import sys, subprocess, json, yaml, joblib, mlflow, mlflow.sklearn
from prefect import flow, task, get_run_logger

@task(retries=2, retry_delay_seconds=10)              # 2 reessais en cas d'echec
def reproduire():
    r = subprocess.run(['dvc', 'repro'], capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(r.stderr[-2000:])
    get_run_logger().info(r.stdout[-1500:])
    return 'up to date' not in r.stdout                # True si quelque chose a change

@task
def lire_metriques():
    return json.load(open('reports/metrics.json'))

@task
def controler(mets):                                   # regle de qualite
    seuil = yaml.safe_load(open('params.yaml'))['validation']['seuil_pr_auc']
    if mets['pr_auc'] < seuil:
        raise ValueError(f"PR-AUC {mets['pr_auc']} < seuil {seuil} : modele refuse")
    get_run_logger().info(f"PR-AUC {mets['pr_auc']} >= {seuil} : modele accepte")

@task(retries=2, retry_delay_seconds=30)
def enregistrer(mets):
    P = yaml.safe_load(open('params.yaml'))
    mlflow.set_tracking_uri('http://127.0.0.1:5000')
    mlflow.set_experiment('attrition-pipeline')
    with mlflow.start_run(run_name='prefect-reentrainement'):
        mlflow.log_params({**P['preparation'], **P['entrainement']})
        mlflow.log_metrics(mets)
        info = mlflow.sklearn.log_model(joblib.load('models/model.pkl'), name='model',
                                        registered_model_name='attrition', serialization_format='cloudpickle')
    return info.registered_model_version

@task
def surveiller_derive(fichier='data/clients_mois.csv'):   # surveillance des donnees
    r = subprocess.run([sys.executable, 'src/derive.py', fichier], capture_output=True, text=True)
    log = get_run_logger()
    (log.warning if r.returncode else log.info)(r.stdout + r.stderr[-1500:])
    return r.returncode != 0                           # True si derive forte

@flow(name='reentrainement-attrition', log_prints=True)
def reentrainement(forcer: bool = False):
    if surveiller_derive():
        print('ALERTE : derive forte des donnees, verifier puis reentrainer sur des donnees recentes')
    change = reproduire()
    mets = lire_metriques()
    controler(mets)
    if not change and not forcer:
        print('rien n a change (donnees, code, reglages) : aucune nouvelle version')
        return
    v = enregistrer(mets)
    print(f'version {v} enregistree dans MLflow : a promouvoir en production apres verification')

if __name__ == '__main__':
    reentrainement()


