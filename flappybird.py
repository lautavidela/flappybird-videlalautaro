import pygame
from pygame.locals import *
import random

pygame.init()

clock = pygame.time.Clock()
fps = 60

screen_width = 700
screen_height = 750

screen = pygame.display.set_mode((screen_width, screen_height))
pygame.display.set_caption('Flappy Bird')

#define la fuente
font = pygame.font.Font('PressStart2P-Regular.ttf', 40)

#define los colores
orange = (244, 127, 38)

#define las variables del juego
ground_scroll = 0
scroll_speed = 4
flying = False
game_over = False
pipe_gap = 150
pipe_frequency = 1500 #milisegundos
last_pipe = pygame.time.get_ticks() - pipe_frequency
score = 0
pass_pipe = False

# --- INICIO DE CÓDIGO AÑADIDO ---

# Define variables para el ranking
small_font = pygame.font.Font('PressStart2P-Regular.ttf', 25) # Fuente para el texto del ranking
ranking_file = 'ranking.txt'
ranking = []
player_name = ''
entering_name = False
score_check_done = False # Variable para asegurar que el chequeo de récord se hace una sola vez

def cargar_ranking():
    """Carga los puntajes desde el archivo de texto al iniciar el juego."""
    try:
        with open(ranking_file, 'r') as f:
            # Lee cada línea y la convierte en una tupla (puntaje, nombre)
            scores = [line.strip().split(',') for line in f]
            # Convierte el puntaje a entero y lo guarda como (int, str), luego lo ordena
            return sorted([(int(s), n) for s, n in scores], key=lambda x: x[0], reverse=True)
    except FileNotFoundError:
        # Si el archivo no existe, retorna una lista vacía
        return []
    except (ValueError, IndexError):
        # Si el archivo está corrupto o mal formateado, también retorna una lista vacía
        return []

def guardar_ranking(new_score, new_name):
    """Añade un nuevo puntaje, ordena la lista y guarda los 3 mejores en el archivo."""
    global ranking
    ranking.append((new_score, new_name))
    # Ordena la lista de mayor a menor puntaje
    ranking.sort(key=lambda x: x[0], reverse=True)
    # Mantiene solo los 3 mejores puntajes
    ranking = ranking[:3]
    with open(ranking_file, 'w') as f:
        for s, n in ranking:
            f.write(f"{s},{n}\n")

def dibujar_ranking():
    """Dibuja la tabla de los mejores 3 puntajes en la pantalla de Game Over."""
    if len(ranking) > 0:
        title_text = 'Ranking'
        title_img = small_font.render(title_text, True, orange)
        title_rect = title_img.get_rect(center=(screen_width // 2, screen_height // 2))
        draw_text(title_text, small_font, orange, title_rect.x, title_rect.y)
        
        y_offset = 40
        for i, (s, n) in enumerate(ranking):
            rank_text = f'{i + 1}. {n}: {s}'
            rank_img = small_font.render(rank_text, True, orange)
            rank_rect = rank_img.get_rect(center=(screen_width // 2, title_rect.centery + y_offset))
            draw_text(rank_text, small_font, orange, rank_rect.x, rank_rect.y)
            y_offset += 40

# Cargar el ranking al iniciar el juego
ranking = cargar_ranking()

# --- FIN DE CÓDIGO AÑADIDO ---


#cargar imágenes
bg = pygame.image.load('img/bg.png')
ground_img = pygame.image.load('img/ground.png')
button_img = pygame.image.load('img/restart.png')


#función para mostrar texto en pantalla
def draw_text(text, font, text_col, x, y):
	img = font.render(text, True, text_col)
	screen.blit(img, (x, y))

def reset_game():
	# --- INICIO DE CÓDIGO MODIFICADO ---
	global score_check_done, entering_name, player_name
	pipe_group.empty()
	flappy.rect.x = 100
	flappy.rect.y = int(screen_height / 2)
	# Reinicia las variables del ranking para la siguiente partida
	score_check_done = False
	entering_name = False
	player_name = ''
	score = 0
	return score
	# --- FIN DE CÓDIGO MODIFICADO ---


class Bird(pygame.sprite.Sprite):

	def __init__(self, x, y):
		pygame.sprite.Sprite.__init__(self)
		self.images = []
		self.index = 0
		self.counter = 0
		for num in range (1, 4):
			img = pygame.image.load(f"img/bird{num}.png")
			self.images.append(img)
		self.image = self.images[self.index]
		self.rect = self.image.get_rect()
		self.rect.center = [x, y]
		self.vel = 0
		self.clicked = False

	def update(self):

		if flying == True:
			#aplicar gravedad
			self.vel += 0.5
			if self.vel > 8:
				self.vel = 8
			if self.rect.bottom < 768:
				self.rect.y += int(self.vel)

		if game_over == False:
			#salto
			# --- INICIO DE CÓDIGO MODIFICADO (salto con barra espaciadora) ---
			keys = pygame.key.get_pressed()
			if keys[pygame.K_SPACE] and self.clicked == False and not entering_name:
				self.clicked = True
				self.vel = -10
			
			if not keys[pygame.K_SPACE]:
				self.clicked = False
			# --- FIN DE CÓDIGO MODIFICADO ---

			#manejar la animación
			flap_cooldown = 5
			self.counter += 1
			
			if self.counter > flap_cooldown:
				self.counter = 0
				self.index += 1
				if self.index >= len(self.images):
					self.index = 0
				self.image = self.images[self.index]


			#rotar el pájaro
			self.image = pygame.transform.rotate(self.images[self.index], self.vel * -2)
		else:
			#apuntar el pájaro hacia el suelo
			self.image = pygame.transform.rotate(self.images[self.index], -90)



class Pipe(pygame.sprite.Sprite):

	def __init__(self, x, y, position):
		pygame.sprite.Sprite.__init__(self)
		self.image = pygame.image.load("img/pipe.png")
		self.rect = self.image.get_rect()
		#la variable de posición determina si la tubería viene de arriba o de abajo
		#posición 1 es desde arriba, -1 es desde abajo
		if position == 1:
			self.image = pygame.transform.flip(self.image, False, True)
			self.rect.bottomleft = [x, y - int(pipe_gap / 2)]
		elif position == -1:
			self.rect.topleft = [x, y + int(pipe_gap / 2)]


	def update(self):
		self.rect.x -= scroll_speed
		if self.rect.right < 0:
			self.kill()



class Button():
	def __init__(self, x, y, image):
		self.image = image
		self.rect = self.image.get_rect()
		self.rect.topleft = (x, y)

	def draw(self):
		action = False

		#obtener la posición del mouse
		pos = pygame.mouse.get_pos()

		#verificar si el mouse está sobre el botón y si se hizo clic
		if self.rect.collidepoint(pos):
			if pygame.mouse.get_pressed()[0] == 1:
				action = True

		#dibujar el botón
		screen.blit(self.image, (self.rect.x, self.rect.y))

		return action



pipe_group = pygame.sprite.Group()
bird_group = pygame.sprite.Group()

flappy = Bird(100, int(screen_height / 2))

bird_group.add(flappy)

#crear instancia del botón de reinicio
button = Button(screen_width // 2 - 50, screen_height // 2 - 100, button_img)


run = True
while run:

	clock.tick(fps)

	#dibujar fondo
	screen.blit(bg, (0,0))

	pipe_group.draw(screen)
	bird_group.draw(screen)
	bird_group.update()

	#dibujar y desplazar el suelo
	screen.blit(ground_img, (ground_scroll, 768))

	#verificar el puntaje
	if len(pipe_group) > 0:
		if bird_group.sprites()[0].rect.left > pipe_group.sprites()[0].rect.left\
			and bird_group.sprites()[0].rect.right < pipe_group.sprites()[0].rect.right\
			and pass_pipe == False:
			pass_pipe = True
		if pass_pipe == True:
			if bird_group.sprites()[0].rect.left > pipe_group.sprites()[0].rect.right:
				score += 1
				pass_pipe = False
	draw_text(str(score), font, orange, int(screen_width / 2), 20)


	#buscar colisión
	if pygame.sprite.groupcollide(bird_group, pipe_group, False, False) or flappy.rect.top < 0:
		game_over = True
	#una vez que el pájaro toca el suelo, se acaba el juego y deja de volar
	if flappy.rect.bottom >= 768:
		game_over = True
		flying = False


	if flying == True and game_over == False:
		#generar nuevas tuberías
		time_now = pygame.time.get_ticks()
		if time_now - last_pipe > pipe_frequency:
			pipe_height = random.randint(-100, 100)
			btm_pipe = Pipe(screen_width, int(screen_height / 2) + pipe_height, -1)
			top_pipe = Pipe(screen_width, int(screen_height / 2) + pipe_height, 1)
			pipe_group.add(btm_pipe)
			pipe_group.add(top_pipe)
			last_pipe = time_now

		pipe_group.update()

		ground_scroll -= scroll_speed
		if abs(ground_scroll) > 35:
			ground_scroll = 0
	

	#verificar si el juego terminó y reiniciar
	if game_over == True:
		# Comprobar si es un nuevo récord, pero solo una vez por partida
		if not score_check_done:
			if len(ranking) == 0:
				# Si no hay ranking, cualquier puntaje mayor a 0 es un récord.
				is_high_score = score > 0
			else:
				# Si ya hay ranking, el puntaje debe ser mayor que el del primer lugar.
				is_high_score = score > ranking[0][0]

			if is_high_score:
				entering_name = True
			score_check_done = True

		if entering_name:
			draw_text('NUEVO RECORD!', font, orange, int(screen_width / 2) - 200, int(screen_height / 2) - 150)
			draw_text('Ingresa tu nombre:', small_font, orange, int(screen_width / 2) - 150, int(screen_height / 2) - 50)
			# Dibuja un rectángulo como campo de texto
			pygame.draw.rect(screen, orange, (int(screen_width / 2) - 150, int(screen_height / 2) - 10, 300, 50), 2)
			
			# CORRECCIÓN DEL TEXTO: Centrar el nombre del jugador dentro del recuadro
			name_img = font.render(player_name, True, orange)
			# Usar el centro del recuadro para posicionar el texto dinámicamente
			name_rect = name_img.get_rect(center=(screen_width // 2, int(screen_height / 2) + 15))
			screen.blit(name_img, name_rect)
		else:
			# Si no se está ingresando un nombre, muestra el botón de reinicio y el ranking
			dibujar_ranking()
			if button.draw():
				game_over = False
				score = reset_game()


	for event in pygame.event.get():
		if event.type == pygame.QUIT:
			run = False
		if event.type == pygame.KEYDOWN and flying == False and game_over == False:
			if event.key == pygame.K_SPACE:
				flying = True


		# Manejo de eventos de teclado solo cuando se está ingresando el nombre
		if event.type == pygame.KEYDOWN and entering_name:
			if event.key == pygame.K_RETURN and player_name != '': # Presionar Enter para confirmar
				guardar_ranking(score, player_name)
				ranking = cargar_ranking() # Recargar para mostrar el ranking actualizado
				entering_name = False
			elif event.key == pygame.K_BACKSPACE: # Tecla de borrar
				player_name = player_name[:-1]
			else:
				# Añadir caracter si es alfanumérico y el nombre no es muy largo
				if len(player_name) < 10:
					player_name += event.unicode


	pygame.display.update()

pygame.quit()