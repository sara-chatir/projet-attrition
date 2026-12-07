import os, shutil, mlflow
from mlflow import MlflowClient
mlflow.set_tracking_uri('http://127.0.0.1:5000')
v = MlflowClient().get_model_version_by_alias('attrition', 'production').version
m = mlflow.sklearn.load_model('models:/attrition@production')
shutil.rmtree('model_export', ignore_errors=True)
mlflow.sklearn.save_model(m, 'model_export', serialization_format='cloudpickle')
open('model_export/VERSION', 'w').write(str(v))
print('modele attrition version', v, 'exporte dans model_export/')
