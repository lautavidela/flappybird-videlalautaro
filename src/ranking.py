# src/ranking.py

# Ruta al archivo de ranking, relativa a la carpeta principal del proyecto
ranking_file = 'ranking.txt'

def cargar_ranking():
    """
    Carga los puntajes desde el archivo de texto.
    Si el archivo no existe o está corrupto, devuelve una lista vacía.
    """
    try:
        with open(ranking_file, 'r') as f:
            # Lee las líneas, ignora las que estén vacías
            lines = [line.strip() for line in f if line.strip()]
            scores = [line.split(',') for line in lines]
            # Se asegura de que cada línea tenga 2 partes (puntaje, nombre)
            valid_scores = [(int(s), n) for s, n in scores if len(s) > 0 and len(n) > 0]
            return sorted(valid_scores, key=lambda x: x[0], reverse=True)
    except (FileNotFoundError, ValueError, IndexError):
        # Si algo falla (archivo no existe, texto no es número, etc.), empieza de cero
        return []

def guardar_ranking(ranking, new_score, new_name):
    """
    Añade un nuevo puntaje, ordena la lista, la limita a 3 y guarda en el archivo.
    """
    ranking.append((new_score, new_name))
    ranking.sort(key=lambda x: x[0], reverse=True)
    # Mantiene solo los 3 mejores puntajes
    ranking = ranking[:3]
    with open(ranking_file, 'w') as f:
        for score, name in ranking:
            f.write(f"{score},{name}\n")
    return ranking

def dibujar_ranking(screen, font, color, ranking_data, draw_text_func):
    """
    Dibuja la tabla de los mejores 3 puntajes en la pantalla.
    """
    if not ranking_data: # Si la lista de ranking está vacía, no dibuja nada
        return

    title_text = 'Ranking'
    title_img = font.render(title_text, True, color)
    title_rect = title_img.get_rect(center=(screen.get_width() // 2, screen.get_height() // 2))
    draw_text_func(title_text, font, color, title_rect.x, title_rect.y)
    
    y_offset = 40
    for i, (score, name) in enumerate(ranking_data):
        rank_text = f'{i + 1}. {name}: {score}'
        rank_img = font.render(rank_text, True, color)
        rank_rect = rank_img.get_rect(center=(screen.get_width() // 2, title_rect.centery + y_offset))
        draw_text_func(rank_text, font, color, rank_rect.x, rank_rect.y)
        y_offset += 40