import time, statistics, os, mlflow, pandas as pd
mlflow.set_tracking_uri('http://127.0.0.1:5000')
X = pd.read_csv('data/prepare/test.csv').drop(columns=['customerID', 'Churn'])
runs = mlflow.search_runs(experiment_names=['attrition-comparaison'])
modeles = {r['tags.mlflow.runName']: f"runs:/{r['run_id']}/model" for _, r in runs.iterrows()}
modeles['random-forest (pipeline)'] = 'models:/attrition/4'        # version du pipeline
for nom, uri in modeles.items():
    dossier = mlflow.artifacts.download_artifacts(uri)                # copie locale
    taille = sum(os.path.getsize(os.path.join(d, f)) for d, _, fs in os.walk(dossier) for f in fs) / 1e6
    m = mlflow.pyfunc.load_model(uri)
    m.predict(X)                                                      # 1er appel : chauffe
    t = []
    for _ in range(10):                                               # 10 mesures, mediane
        d = time.perf_counter(); m.predict(X); t.append((time.perf_counter() - d) * 1000)
    print(f'{nom:28s} | taille : {taille:6.2f} Mo | latence : {statistics.median(t):7.1f} ms')
