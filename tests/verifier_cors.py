import requests
for origine in ['http://localhost:8081', 'http://site-pirate.com']:
    r = requests.options('http://127.0.0.1:8000/v1/predict', headers={
        'Origin': origine, 'Access-Control-Request-Method': 'POST',
        'Access-Control-Request-Headers': 'content-type,x-api-key'})
    autorise = r.headers.get('access-control-allow-origin') == origine
    print(f'{origine:28s} -> {"AUTORISE" if autorise else "REFUSE"} ({r.status_code})')
