import csv

def save_backgrounds_to_csv(backgrounds, filename="card_backgrounds.csv"):
    """Guarda los backgrounds únicos en un archivo CSV, evitando duplicados."""
    try:
        # Leer backgrounds existentes para evitar duplicados
        existing_backgrounds = set()
        try:
            with open(filename, mode='r', encoding='utf-8') as file:
                reader = csv.reader(file)
                next(reader, None)  # Saltar header
                for row in reader:
                    if row:
                        existing_backgrounds.add(row[0])
        except FileNotFoundError:
            pass  # El archivo no existe aún
        
        # Filtrar backgrounds nuevos
        new_backgrounds = [bg for bg in backgrounds if bg not in existing_backgrounds]
        
        if new_backgrounds:
            # Abrir en modo append si el archivo existe, sino crear nuevo
            file_exists = existing_backgrounds or False
            mode = 'a' if file_exists else 'w'
            
            with open(filename, mode=mode, newline='', encoding='utf-8') as file:
                writer = csv.writer(file)
                if not file_exists:
                    writer.writerow(["Background URL"])
                for bg in new_backgrounds:
                    writer.writerow([bg])
            
            print(f"Guardados {len(new_backgrounds)} nuevos backgrounds en {filename}")
        else:
            print("No hay nuevos backgrounds para guardar")
            
    except Exception as e:
        print(f"Error al guardar en CSV: {e}")
