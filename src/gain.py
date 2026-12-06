import yaml, mlflow, numpy as np, pandas as pd
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
P = yaml.safe_load(open('params.yaml'))
g, n_budget = P['gain'], P['campagne']['nb_contacts']
te = pd.read_csv('data/prepare/test.csv')
X, y = te.drop(columns=['customerID', 'Churn']), te['Churn'].values
mlflow.set_tracking_uri('http://127.0.0.1:5000')
m = mlflow.sklearn.load_model('models:/attrition@production')
ordre = np.argsort(-m.predict_proba(X)[:, 1])                 # du plus risque au moins risque
valeur = te['MonthlyCharges'].values * g['taux_marge'] * g['duree_retention_mois']
def gain(idx):                                                # gain net si on contacte ces clients
    retenu = (y[idx] * valeur[idx]).sum() * g['taux_acceptation']
    return retenu - len(idx) * g['cout_offre']
ks = np.arange(10, len(te) + 1, 10)
g_modele = [gain(ordre[:k]) for k in ks]
rng = np.random.default_rng(0)
g_hasard = [gain(rng.permutation(len(te))[:k]) for k in ks]
best = ks[int(np.argmax(g_modele))]
print(f'budget {n_budget} contacts : gain net modele = {gain(ordre[:n_budget]):.0f} $ | hasard = {gain(rng.permutation(len(te))[:n_budget]):.0f} $')
print(f'meilleur budget : {best} contacts -> gain net = {max(g_modele):.0f} $')
plt.plot(ks, g_modele, label='ciblage par le modele')
plt.plot(ks, g_hasard, label='ciblage au hasard')
plt.axhline(0, color='grey'); plt.axvline(best, ls='--', color='grey')
plt.xlabel('nombre de clients contactes'); plt.ylabel('gain net ($)'); plt.legend()
plt.savefig('reports/gain.png', dpi=110, bbox_inches='tight')
