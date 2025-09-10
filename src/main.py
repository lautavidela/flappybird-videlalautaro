import pygame
from pygame.locals import *
import random

#Se importa modulos
from settings import *
from sprites import Bird, Pipe, Button
from ranking import cargar_ranking, guardar_ranking, dibujar_ranking

# --- INICIALIZACIÓN DE PYGAME ---
pygame.init()
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption('Flappy Bird')
clock = pygame.time.Clock()

# --- CARGAR ASSETS (IMÁGENES Y FUENTES) ---
font = pygame.font.Font('assets/fonts/PressStart2P-Regular.ttf', 40)
small_font = pygame.font.Font('assets/fonts/PressStart2P-Regular.ttf', 25)
bg_img = pygame.image.load('assets/img/bg.png')
ground_img = pygame.image.load('assets/img/ground.png')
button_img = pygame.image.load('assets/img/restart.png')

# --- FUNCIÓN AUXILIAR PARA DIBUJAR TEXTO ---
def draw_text(text, font, text_col, x, y):
    img = font.render(text, True, text_col)
    screen.blit(img, (x, y))

# --- FUNCIÓN PARA REINICIAR EL JUEGO ---
def reset_game():
    pipe_group.empty()
    flappy.rect.x = 100
    flappy.rect.y = int(SCREEN_HEIGHT / 2)
    flappy.vel = 0
    return 0

# --- CREACIÓN DE OBJETOS Y GRUPOS ---
pipe_group = pygame.sprite.Group()
bird_group = pygame.sprite.Group()
flappy = Bird(100, int(SCREEN_HEIGHT / 2))
bird_group.add(flappy)
button = Button(SCREEN_WIDTH // 2 - 50, SCREEN_HEIGHT // 2 - 100, button_img)

# --- VARIABLES DE ESTADO DEL JUEGO ---
ground_scroll = 0
flying = False
game_over = False
last_pipe = pygame.time.get_ticks() - PIPE_FREQUENCY
score = 0
pass_pipe = False
ranking = cargar_ranking() # Carga inicial
player_name = ''
entering_name = False
score_check_done = False
ground_y_pos = SCREEN_HEIGHT - 100

# --- BUCLE PRINCIPAL DEL JUEGO ---
run = True
while run:
    clock.tick(FPS)

    # DIBUJAR
    screen.blit(bg_img, (0, 0))
    pipe_group.draw(screen)
    bird_group.draw(screen)
    screen.blit(ground_img, (ground_scroll, ground_y_pos))
    draw_text(str(score), font, ORANGE, int(SCREEN_WIDTH / 2), 20)


    # LÓGICA DEL JUEGO ACTIVO
    if flying and not game_over:
        # Revisa si hay tuberías en la pantalla
        if len(pipe_group) > 0:
            bird = bird_group.sprites()[0]
            first_pipe = pipe_group.sprites()[0]

            if (bird.rect.left > first_pipe.rect.left and
                bird.rect.right < first_pipe.rect.right and
                not pass_pipe):
                pass_pipe = True
                
            # Cuando el pájaro ya cruzó la tubería por completo, sumamos el punto
            if pass_pipe and bird.rect.left > first_pipe.rect.right:
                score += 1
                pass_pipe = False
        
        time_now = pygame.time.get_ticks()
        if time_now - last_pipe > PIPE_FREQUENCY:
            pipe_height = random.randint(-100, 100)
            btm_pipe = Pipe(SCREEN_WIDTH, int(SCREEN_HEIGHT / 2) + pipe_height, -1)
            top_pipe = Pipe(SCREEN_WIDTH, int(SCREEN_HEIGHT / 2) + pipe_height, 1)
            pipe_group.add(btm_pipe, top_pipe)
            last_pipe = time_now

        ground_scroll -= SCROLL_SPEED
        if abs(ground_scroll) > 35:
            ground_scroll = 0
        
        pipe_group.update()
    
    bird_group.update(flying, game_over, entering_name)

    if pygame.sprite.groupcollide(bird_group, pipe_group, False, False) or flappy.rect.top < 0 or flappy.rect.bottom >= ground_y_pos:
        game_over = True
        flying = False

    if game_over:
        if not score_check_done:
            ranking = cargar_ranking()
            
            is_high_score = False
            if score > 0:
                if len(ranking) < 3:
                    #Si la tabla no está llena, solo entra si el puntaje no es un empate.
                    #Creamos una lista vacía para guardar solo los puntajes existentes.
                    existing_scores = []
                    #Recorremos el ranking y guardamos cada puntaje en la lista.
                    for entry in ranking:
                        existing_scores.append(entry[0])
                    #Ahora comprobamos si el nuevo puntaje ya existe.
                    if score not in existing_scores:
                        is_high_score = True
                else:
                    # Si la tabla está llena, debe superar al último.
                    # ranking[-1] es el último elemento, y ranking[-1][0] es su puntaje.
                    if score > ranking[-1][0]:
                        is_high_score = True
            
            if is_high_score:
                entering_name = True
            score_check_done = True

        if entering_name:
            draw_text('NUEVO RECORD!', font, ORANGE, int(SCREEN_WIDTH / 4), int(SCREEN_HEIGHT / 2) - 150)
            draw_text('Ingresa tu nombre:', small_font, ORANGE, int(SCREEN_WIDTH / 4) - 25, int(SCREEN_HEIGHT / 2) - 50)
            pygame.draw.rect(screen, ORANGE, (int(SCREEN_WIDTH / 2) - 150, int(SCREEN_HEIGHT / 2) - 10, 300, 50), 2)
            name_img = font.render(player_name, True, ORANGE)
            name_rect = name_img.get_rect(center=(SCREEN_WIDTH // 2, int(SCREEN_HEIGHT / 2) + 15))
            screen.blit(name_img, name_rect)
        else:
            dibujar_ranking(screen, small_font, ORANGE, ranking, draw_text)
            if button.draw(screen):
                game_over = False
                score_check_done = False
                player_name = ''
                score = reset_game()

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            run = False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE and not flying and not game_over:
                flying = True
            if entering_name:
                if event.key == pygame.K_RETURN and player_name:
                    ranking = guardar_ranking(ranking, score, player_name)
                    entering_name = False
                elif event.key == pygame.K_BACKSPACE:
                    player_name = player_name[:-1]
                elif len(player_name) < 10 and event.unicode.isalnum():
                    player_name += event.unicode
                    
    pygame.display.update()

pygame.quit()