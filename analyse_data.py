import pandas as pd

# Charger le fichier JSONL correctement
file_path = 'equation_gpt_train_math.jsonl'

try:
    # Lecture des lignes JSON
    data = pd.read_json(file_path, lines=True)

    # Normalisation des colonnes si elles contiennent des données imbriquées
    if isinstance(data.iloc[0].get("completion"), dict):
        data = pd.json_normalize(data)

    # Analyse des données après nettoyage
    data_info = {
        "head": data.head().to_dict(),  # Aperçu des premières lignes
        "info": data.info(),           # Informations sur les colonnes
        "shape": data.shape,           # Dimensions des données
        "columns": data.columns.tolist(),  # Noms des colonnes
        "missing_values": data.isnull().sum().to_dict()  # Valeurs manquantes par colonne
    }

    print("Analyse des données après nettoyage :")
    print(data_info)

except ValueError as e:
    print(f"Erreur lors de la lecture du fichier JSONL : {e}")
