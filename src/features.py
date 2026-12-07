import numpy as np, pandas as pd

def preparer(df, colonnes):
    """Nettoie des clients bruts et renvoie les colonnes attendues par le modele."""
    df = df.copy()
    df['TotalCharges'] = pd.to_numeric(df['TotalCharges'], errors='coerce').fillna(0)
    X = pd.get_dummies(df, dtype=int)                   # texte -> 0/1 (toutes les categories)
    X.columns = [c.replace(' ', '_') for c in X.columns]  # meme nommage que LightGBM
    return X.reindex(columns=colonnes, fill_value=0)    # memes colonnes, meme ordre qu'a l'entrainement

def phrase(col, v):
    """Traduit une variable en raison comprehensible."""
    col = col.replace(' ', '_')
    if col == 'SeniorCitizen' and v == 1: return 'client senior'
    if col == 'tenure': return f'client recent ({v} mois)'
    if col.startswith('Contract_') and v == 0: return 'contrat mensuel sans engagement'
    if col == 'InternetService_Fiber_optic' and v == 1: return 'abonne a la fibre (offre chere)'
    if col == 'PaymentMethod_Electronic_check' and v == 1: return 'paiement par cheque electronique'
    if col == 'PaperlessBilling_Yes' and v == 1: return 'facture electronique'
    if col == 'MonthlyCharges': return f'facture mensuelle elevee ({v:.0f} $)'
    if col == 'TotalCharges': return f'faible montant total paye ({v:.0f} $)'
    if col.endswith('_Yes') and v == 0: return 'sans option ' + col[:-4]
    if col.endswith('_Yes') and v == 1: return 'option souscrite : ' + col[:-4]
    return f'{col} = {v}'

def raisons(explainer, X, n=3):
    """Pour chaque client : les n variables qui augmentent le plus le risque (SHAP)."""
    sv = explainer(X).values
    sv = sv[:, :, 1] if sv.ndim == 3 else sv
    res = []
    for i in range(len(X)):
        top = [j for j in np.argsort(-sv[i])[:n] if sv[i, j] > 0]
        uniques = list(dict.fromkeys(phrase(X.columns[j], X.iloc[i, j]) for j in np.argsort(-sv[i]) if sv[i, j] > 0))
        res.append(uniques[:n])                         # sans doublons
    return res



