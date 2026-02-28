import csv
import os


def load_background_mapping(csv_path):
    """Carga el mapeo de Background URL a Name desde el archivo CSV."""
    mapping = {}
    if os.path.exists(csv_path):
        with open(csv_path, 'r', encoding='utf-8') as file:
            reader = csv.DictReader(file)
            for row in reader:
                mapping[row['Background URL']] = row['Name']
    return mapping


def translate_background_to_name(background_url, mapping):
    """Traduce un Background URL al valor de Name usando el mapeo."""
    return mapping.get(background_url, "Unknown")
