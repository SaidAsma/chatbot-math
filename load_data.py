import json

def load_math_data(file_path='equation_gpt_train_math.jsonl'):
    data = []
    with open(file_path, 'r', encoding='utf-8') as f:
        for line in f:
            data.append(json.loads(line))
    return data

# Charger les données
math_data = load_math_data()
