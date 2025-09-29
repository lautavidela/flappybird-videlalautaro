archivo_ranking = 'ranking.txt'

def cargar_ranking():
    try:
        with open(archivo_ranking, 'r') as f:
            lineas = [linea.strip() for linea in f if linea.strip()]
            puntajes = [linea.split(',') for linea in lineas]
            puntajes_validos = [(int(p), n) for p, n in puntajes if len(p) > 0 and len(n) > 0]
            return sorted(puntajes_validos, key=lambda x: x[0], reverse=True)
    except (FileNotFoundError, ValueError, IndexError):
        return []

def guardar_ranking(ranking, nuevo_puntaje, nuevo_nombre):
    ranking.append((nuevo_puntaje, nuevo_nombre))
    ranking.sort(key=lambda x: x[0], reverse=True)
    ranking = ranking[:3]
    with open(archivo_ranking, 'w') as f:
        for puntaje, nombre in ranking:
            f.write(f"{puntaje},{nombre}\n")
    return ranking

def dibujar_ranking(pantalla, fuente, color, datos_ranking, funcion_dibujar_texto):
    if not datos_ranking:
        return

    texto_titulo = 'Ranking'
    imagen_titulo = fuente.render(texto_titulo, True, color)
    rect_titulo = imagen_titulo.get_rect(center=(pantalla.get_width() // 2, pantalla.get_height() // 2))
    funcion_dibujar_texto(texto_titulo, fuente, color, rect_titulo.x, rect_titulo.y)
    
    desplazamiento_y = 40
    for i, (puntaje, nombre) in enumerate(datos_ranking):
        texto_ranking = f'{i + 1}. {nombre}: {puntaje}'
        imagen_ranking = fuente.render(texto_ranking, True, color)
        rect_ranking = imagen_ranking.get_rect(center=(pantalla.get_width() // 2, rect_titulo.centery + desplazamiento_y))
        funcion_dibujar_texto(texto_ranking, fuente, color, rect_ranking.x, rect_ranking.y)
        desplazamiento_y += 40