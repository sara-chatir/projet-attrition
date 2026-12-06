import mlflow, shap, pandas as pd
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
mlflow.set_tracking_uri('http://127.0.0.1:5000')
m = mlflow.sklearn.load_model('models:/attrition@production')     # modele en production
X = pd.read_csv('data/prepare/test.csv').drop(columns=['customerID', 'Churn'])
sv = shap.TreeExplainer(m)(X)                                     # une explication par client
if sv.values.ndim == 3: sv = sv[:, :, 1]                          # garder la classe "part"
shap.plots.beeswarm(sv, max_display=12, show=False)
plt.savefig('reports/shap_global.png', dpi=110, bbox_inches='tight')
imp = pd.Series(abs(sv.values).mean(axis=0), index=X.columns).sort_values(ascending=False)
print('Top 8 des variables :'); print(imp.head(8).round(3).to_string())
