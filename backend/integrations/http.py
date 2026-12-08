import requests

def get_json(url, params=None, timeout=15):
    response = requests.get(url, params=params or {}, timeout=timeout)
    response.raise_for_status()
    return response.json()
