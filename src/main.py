import pygame
from pygame.locals import *
import random

# Se importan módulos
from settings import *
from sprites import Pajaro, Tuberia, Boton
from ranking import cargar_ranking, guardar_ranking, dibujar_ranking

# --- INICIALIZACIÓN DE PYGAME ---
pygame.init()
pantalla = pygame.display.set_mode((ANCHO_PANTALLA, ALTO_PANTALLA))
pygame.display.set_caption('Flappy Bird')
reloj = pygame.time.Clock()

# --- CARGAR ASSETS (IMÁGENES Y FUENTES) ---
fuente = pygame.font.Font('assets/fonts/PressStart2P-Regular.ttf', 40)
fuente_pequena = pygame.font.Font('assets/fonts/PressStart2P-Regular.ttf', 25)
imagen_fondo = pygame.image.load('assets/img/bg.png')
imagen_suelo = pygame.image.load('assets/img/ground.png')
imagen_boton = pygame.image.load('assets/img/restart.png')

# --- FUNCIÓN AUXILIAR PARA DIBUJAR TEXTO ---
def dibujar_texto(texto, fuente, color_texto, x, y):
    imagen = fuente.render(texto, True, color_texto)
    pantalla.blit(imagen, (x, y))

# --- FUNCIÓN PARA REINICIAR EL JUEGO ---
def reiniciar_juego():
    grupo_tuberias.empty()
    pajaro.rect.x = 100
    pajaro.rect.y = int(ALTO_PANTALLA / 2)
    pajaro.velocidad = 0
    return 0

# --- CREACIÓN DE OBJETOS Y GRUPOS ---
grupo_tuberias = pygame.sprite.Group()
grupo_pajaros = pygame.sprite.Group()
pajaro = Pajaro(100, int(ALTO_PANTALLA / 2))
grupo_pajaros.add(pajaro)
boton_reiniciar = Boton(ANCHO_PANTALLA // 2 - 50, ALTO_PANTALLA // 2 - 100, imagen_boton)

# --- VARIABLES DE ESTADO DEL JUEGO ---
desplazamiento_suelo = 0
volando = False
fin_juego = False
ultimo_tuberia = pygame.time.get_ticks() - FRECUENCIA_TUBERIA
puntaje = 0
paso_tuberia = False
ranking = cargar_ranking()  # Carga inicial
nombre_jugador = ''
ingresando_nombre = False
verificacion_puntaje = False
pos_y_suelo = ALTO_PANTALLA - 100

# --- BUCLE PRINCIPAL DEL JUEGO ---
ejecutando = True
while ejecutando:
    reloj.tick(FPS)

    # DIBUJAR
    pantalla.blit(imagen_fondo, (0, 0))
    grupo_tuberias.draw(pantalla)
    grupo_pajaros.draw(pantalla)
    pantalla.blit(imagen_suelo, (desplazamiento_suelo, pos_y_suelo))
    dibujar_texto(str(puntaje), fuente, ORANGE, int(ANCHO_PANTALLA / 2), 20)

    # LÓGICA DEL JUEGO ACTIVO
    if volando and not fin_juego:
        if len(grupo_tuberias) > 0:
            pajaro_actual = grupo_pajaros.sprites()[0]
            primera_tuberia = grupo_tuberias.sprites()[0]

            if (pajaro_actual.rect.left > primera_tuberia.rect.left and
                pajaro_actual.rect.right < primera_tuberia.rect.right and
                not paso_tuberia):
                paso_tuberia = True
                
            if paso_tuberia and pajaro_actual.rect.left > primera_tuberia.rect.right:
                puntaje += 1
                paso_tuberia = False
        
        tiempo_actual = pygame.time.get_ticks()
        if tiempo_actual - ultimo_tuberia > FRECUENCIA_TUBERIA:
            altura_tuberia = random.randint(-100, 100)
            tuberia_inferior = Tuberia(ANCHO_PANTALLA, int(ALTO_PANTALLA / 2) + altura_tuberia, -1)
            tuberia_superior = Tuberia(ANCHO_PANTALLA, int(ALTO_PANTALLA / 2) + altura_tuberia, 1)
            grupo_tuberias.add(tuberia_inferior, tuberia_superior)
            ultimo_tuberia = tiempo_actual

        desplazamiento_suelo -= VELOCIDAD_DESPLAZAMIENTO
        if abs(desplazamiento_suelo) > 35:
            desplazamiento_suelo = 0
        
        grupo_tuberias.update()
    
    grupo_pajaros.update(volando, fin_juego, ingresando_nombre)

    if pygame.sprite.groupcollide(grupo_pajaros, grupo_tuberias, False, False) or pajaro.rect.top < 0 or pajaro.rect.bottom >= pos_y_suelo:
        fin_juego = True
        volando = False

    if fin_juego:
        if not verificacion_puntaje:
            ranking = cargar_ranking()
            
            es_record = False
            if puntaje > 0:
                if len(ranking) < 3:
                    puntajes_existentes = []
                    for entrada in ranking:
                        puntajes_existentes.append(entrada[0])
                    if puntaje not in puntajes_existentes:
                        es_record = True
                else:
                    if puntaje > ranking[-1][0]:
                        es_record = True
            
            if es_record:
                ingresando_nombre = True
            verificacion_puntaje = True

        if ingresando_nombre:
            dibujar_texto('NUEVO RECORD!', fuente, ORANGE, int(ANCHO_PANTALLA / 4), int(ALTO_PANTALLA / 2) - 150)
            dibujar_texto('Ingresa tu nombre:', fuente_pequena, ORANGE, int(ANCHO_PANTALLA / 4) - 25, int(ALTO_PANTALLA / 2) - 50)
            pygame.draw.rect(pantalla, ORANGE, (int(ANCHO_PANTALLA / 2) - 150, int(ALTO_PANTALLA / 2) - 10, 300, 50), 2)
            imagen_nombre = fuente.render(nombre_jugador, True, ORANGE)
            rect_nombre = imagen_nombre.get_rect(center=(ANCHO_PANTALLA // 2, int(ALTO_PANTALLA / 2) + 15))
            pantalla.blit(imagen_nombre, rect_nombre)
        else:
            dibujar_ranking(pantalla, fuente_pequena, ORANGE, ranking, dibujar_texto)
            if boton_reiniciar.draw(pantalla):
                fin_juego = False
                verificacion_puntaje = False
                nombre_jugador = ''
                puntaje = reiniciar_juego()

    for evento in pygame.event.get():
        if evento.type == pygame.QUIT:
            ejecutando = False
        if evento.type == pygame.KEYDOWN:
            if evento.key == pygame.K_SPACE and not volando and not fin_juego:
                volando = True
            if ingresando_nombre:
                if evento.key == pygame.K_RETURN and nombre_jugador:
                    ranking = guardar_ranking(ranking, puntaje, nombre_jugador)
                    ingresando_nombre = False
                elif evento.key == pygame.K_BACKSPACE:
                    nombre_jugador = nombre_jugador[:-1]
                elif len(nombre_jugador) < 10 and evento.unicode.isalnum():
                    nombre_jugador += evento.unicode
                    
    pygame.display.update()

pygame.quit()