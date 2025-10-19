import json
import os

def load_executors():
    base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../'))
    path = os.path.join(base_dir, 'data', 'executors.json')
    
    if not os.path.exists(path):
        print("⚠️ Файл data/executors.json не найден.")
        return []
    
    with open(path, 'r', encoding='utf-8') as f:
        return json.load(f)
