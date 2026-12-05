import sys, mlflow, mlflow.sklearn, pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import f1_score, average_precision_score
n_estimators = int(sys.argv[1]) if len(sys.argv) > 1 else 300   # 1er argument
max_depth    = int(sys.argv[2]) if len(sys.argv) > 2 else 12    # 2e argument
mlflow.set_tracking_uri('http://127.0.0.1:5000')   # serveur MLflow
mlflow.set_experiment('attrition-telco')           # regroupe les executions
mlflow.sklearn.autolog()                           # capture automatique
# --- nettoyage ---
df = pd.read_csv('data/telco.csv')
df['TotalCharges'] = pd.to_numeric(df['TotalCharges'], errors='coerce').fillna(0)  # texte -> nombre
df = df.drop(columns='customerID')                 # identifiant : pas predictif
y = (df.pop('Churn') == 'Yes').astype(int)         # Yes/No -> 1/0
X = pd.get_dummies(df, drop_first=True)            # colonnes texte -> 0/1
# --- entrainement ---
Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.25, random_state=42, stratify=y)
with mlflow.start_run(run_name=f'rf-{n_estimators}-{max_depth}'):
    m = RandomForestClassifier(n_estimators=n_estimators, max_depth=max_depth,
                               random_state=42).fit(Xtr, ytr)
    f1 = f1_score(yte, m.predict(Xte))
    pr_auc = average_precision_score(yte, m.predict_proba(Xte)[:, 1])
    mlflow.log_metric('f1_test', f1)
    mlflow.log_metric('pr_auc_test', pr_auc)
    print('F1 =', round(f1, 4), '| PR-AUC =', round(pr_auc, 4))
