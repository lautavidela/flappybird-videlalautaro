import pygame
from settings import *

class Pajaro(pygame.sprite.Sprite):
    def __init__(self, x, y):
        pygame.sprite.Sprite.__init__(self)
        self.imagenes = []
        self.indice = 0
        self.contador = 0
        for num in range(1, 4):
            img = pygame.image.load(f"assets/img/bird{num}.png")
            self.imagenes.append(img)
        self.image = self.imagenes[self.indice]
        self.rect = self.image.get_rect()
        self.rect.center = [x, y]
        self.velocidad = 0
        self.presionado = False

    def update(self, volando, fin_juego, ingresando_nombre):
        if volando:
            self.velocidad += 0.5
            if self.velocidad > 8:
                self.velocidad = 8
            if self.rect.bottom < 768:
                self.rect.y += int(self.velocidad)

        if not fin_juego:
            teclas = pygame.key.get_pressed()
            if teclas[pygame.K_SPACE] and not self.presionado and not ingresando_nombre:
                self.presionado = True
                self.velocidad = -10
            
            if not teclas[pygame.K_SPACE]:
                self.presionado = False

            tiempo_entre_aleteos = 5
            self.contador += 1
            if self.contador > tiempo_entre_aleteos:
                self.contador = 0
                self.indice += 1
                if self.indice >= len(self.imagenes):
                    self.indice = 0
                self.image = self.imagenes[self.indice]

            self.image = pygame.transform.rotate(self.imagenes[self.indice], self.velocidad * -2)
        else:
            self.image = pygame.transform.rotate(self.imagenes[self.indice], -90)

class Tuberia(pygame.sprite.Sprite):
    def __init__(self, x, y, posicion):
        pygame.sprite.Sprite.__init__(self)
        self.image = pygame.image.load("assets/img/pipe.png")
        self.rect = self.image.get_rect()
        if posicion == 1:
            self.image = pygame.transform.flip(self.image, False, True)
            self.rect.bottomleft = [x, y - int(ESPACIO_TUBERIA / 2)]
        elif posicion == -1:
            self.rect.topleft = [x, y + int(ESPACIO_TUBERIA / 2)]

    def update(self):
        self.rect.x -= VELOCIDAD_DESPLAZAMIENTO
        if self.rect.right < 0:
            self.kill()

class Boton():
    def __init__(self, x, y, imagen):
        self.image = imagen
        self.rect = self.image.get_rect()
        self.rect.topleft = (x, y)

    def draw(self, pantalla):
        accion = False
        pos = pygame.mouse.get_pos()
        if self.rect.collidepoint(pos):
            if pygame.mouse.get_pressed()[0] == 1:
                accion = True
        pantalla.blit(self.image, (self.rect.x, self.rect.y))
        return accion