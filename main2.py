import pygame
import random
import math
import sys

# Inicializar pygame
pygame.init()

# Constantes
ANCHO = 1200
ALTO = 800
FPS = 60
NEGRO = (0, 0, 0)
BLANCO = (255, 255, 255)
ROJO = (255, 0, 0)
VERDE = (0, 255, 0)
AZUL = (0, 0, 255)
AMARILLO = (255, 255, 0)
GRIS = (128, 128, 128)
MARRON = (101, 67, 33)
VERDE_MILITAR = (75, 83, 32)
ROJO_SANGRE = (139, 0, 0)
NARANJA = (255, 165, 0)

def crear_sprite_soldado(color_uniforme, ancho=40, alto=50):
    """Crear un sprite de soldado más realista"""
    superficie = pygame.Surface((ancho, alto), pygame.SRCALPHA)
    
    # Casco
    pygame.draw.circle(superficie, (60, 60, 60), (ancho//2, 8), 8)
    
    # Cara
    pygame.draw.circle(superficie, (255, 220, 177), (ancho//2, 15), 6)
    
    # Cuerpo (chaleco)
    pygame.draw.rect(superficie, color_uniforme, (ancho//2-8, 20, 16, 20))
    
    # Brazos
    pygame.draw.rect(superficie, color_uniforme, (ancho//2-15, 25, 6, 15))
    pygame.draw.rect(superficie, color_uniforme, (ancho//2+9, 25, 6, 15))
    
    # Piernas
    pygame.draw.rect(superficie, color_uniforme, (ancho//2-6, 40, 5, 10))
    pygame.draw.rect(superficie, color_uniforme, (ancho//2+1, 40, 5, 10))
    
    # Arma
    pygame.draw.rect(superficie, (40, 40, 40), (ancho//2+8, 18, 12, 3))
    
    # Detalles del equipamiento
    pygame.draw.circle(superficie, (139, 69, 19), (ancho//2-3, 25), 2)  # Placa de identificación
    pygame.draw.rect(superficie, (34, 139, 34), (ancho//2+2, 28, 3, 3))  # Equipo
    
    return superficie

def crear_sprite_bala():
    """Crear sprite de bala más realista"""
    superficie = pygame.Surface((8, 3), pygame.SRCALPHA)
    pygame.draw.ellipse(superficie, (255, 215, 0), (0, 0, 8, 3))
    pygame.draw.ellipse(superficie, (255, 255, 0), (1, 0, 4, 3))
    return superficie

def crear_sprite_explosion(radio):
    """Crear sprite de explosión"""
    superficie = pygame.Surface((radio*2, radio*2), pygame.SRCALPHA)
    # Múltiples círculos para efecto de explosión
    pygame.draw.circle(superficie, (255, 69, 0), (radio, radio), radio)
    pygame.draw.circle(superficie, (255, 140, 0), (radio, radio), radio//2)
    pygame.draw.circle(superficie, (255, 255, 0), (radio, radio), radio//4)
    return superficie

class Particula:
    def __init__(self, x, y, vel_x, vel_y, color, vida):
        self.x = x
        self.y = y
        self.vel_x = vel_x
        self.vel_y = vel_y
        self.color = color
        self.vida = vida
        self.vida_inicial = vida
        self.gravedad = 0.2
        
    def actualizar(self):
        self.x += self.vel_x
        self.y += self.vel_y
        self.vel_y += self.gravedad  # Gravedad
        self.vida -= 1
        return self.vida > 0
    
    def dibujar(self, pantalla):
        alpha = int(255 * (self.vida / self.vida_inicial))
        color_con_alpha = (*self.color[:3], alpha)
        s = pygame.Surface((4, 4), pygame.SRCALPHA)
        s.fill(color_con_alpha)
        pantalla.blit(s, (int(self.x), int(self.y)))

class Jugador:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.ancho = 40
        self.alto = 50
        self.velocidad = 5
        self.vida = 100
        self.vida_max = 100
        self.municion = 30
        self.municion_max = 30
        self.recargando = False
        self.tiempo_recarga = 0
        self.arma = "M4A1"
        self.sprite = crear_sprite_soldado(VERDE_MILITAR, self.ancho, self.alto)
        self.angulo = 0
        self.kills = 0
        self.experiencia = 0
        
    def mover(self, teclas):
        if teclas[pygame.K_w] and self.y > 0:
            self.y -= self.velocidad
        if teclas[pygame.K_s] and self.y < ALTO - self.alto:
            self.y += self.velocidad
        if teclas[pygame.K_a] and self.x > 0:
            self.x -= self.velocidad
        if teclas[pygame.K_d] and self.x < ANCHO - self.ancho:
            self.x += self.velocidad
    
    def calcular_angulo(self, mouse_pos):
        dx = mouse_pos[0] - (self.x + self.ancho // 2)
        dy = mouse_pos[1] - (self.y + self.alto // 2)
        self.angulo = math.atan2(dy, dx)
    
    def disparar(self, mouse_pos):
        if self.municion > 0 and not self.recargando:
            dx = mouse_pos[0] - (self.x + self.ancho // 2)
            dy = mouse_pos[1] - (self.y + self.alto // 2)
            distancia = math.sqrt(dx**2 + dy**2)
            if distancia > 0:
                vel_x = (dx / distancia) * 12
                vel_y = (dy / distancia) * 12
                self.municion -= 1
                
                # Crear flash del disparo
                particulas = []
                for _ in range(5):
                    p_vel_x = random.uniform(-2, 2) + vel_x * 0.3
                    p_vel_y = random.uniform(-2, 2) + vel_y * 0.3
                    particulas.append(Particula(
                        self.x + self.ancho // 2, 
                        self.y + self.alto // 2,
                        p_vel_x, p_vel_y, 
                        NARANJA, 15
                    ))
                
                return Bala(self.x + self.ancho // 2, self.y + self.alto // 2, vel_x, vel_y, True), particulas
        return None, []
    
    def recargar(self):
        if not self.recargando and self.municion < self.municion_max:
            self.recargando = True
            self.tiempo_recarga = pygame.time.get_ticks() + 2500  # 2.5 segundos
    
    def actualizar(self):
        if self.recargando and pygame.time.get_ticks() > self.tiempo_recarga:
            self.municion = self.municion_max
            self.recargando = False
    
    def recibir_danio(self, danio):
        self.vida -= danio
        if self.vida <= 0:
            self.vida = 0
    
    def dibujar(self, pantalla, mouse_pos):
        # Calcular ángulo para rotar el sprite
        self.calcular_angulo(mouse_pos)
        
        # Rotar sprite
        sprite_rotado = pygame.transform.rotate(self.sprite, -math.degrees(self.angulo))
        rect_rotado = sprite_rotado.get_rect(center=(self.x + self.ancho//2, self.y + self.alto//2))
        pantalla.blit(sprite_rotado, rect_rotado)
        
        # Línea de puntería
        end_x = self.x + self.ancho//2 + math.cos(self.angulo) * 50
        end_y = self.y + self.alto//2 + math.sin(self.angulo) * 50
        pygame.draw.line(pantalla, ROJO, 
                        (self.x + self.ancho//2, self.y + self.alto//2),
                        (end_x, end_y), 2)

class Enemigo:
    def __init__(self, x, y, tipo="soldado"):
        self.x = x
        self.y = y
        self.ancho = 35
        self.alto = 45
        self.velocidad = random.uniform(1.5, 2.5)
        self.vida = 75 if tipo == "soldado" else 150  # Más resistente
        self.vida_max = self.vida
        self.ultimo_disparo = 0
        self.cadencia_disparo = random.randint(1200, 1800)
        self.tipo = tipo
        self.sprite = crear_sprite_soldado((139, 0, 0), self.ancho, self.alto)
        self.angulo = 0
        self.estado = "patrullando"  # patrullando, atacando, herido
        self.precision = random.uniform(0.7, 0.9)
        
    def mover_hacia_jugador(self, jugador):
        dx = jugador.x - self.x
        dy = jugador.y - self.y
        distancia = math.sqrt(dx**2 + dy**2)
        
        if distancia > 0:
            # Movimiento más inteligente
            if distancia < 50:  # Muy cerca, retroceder
                self.x -= (dx / distancia) * self.velocidad * 0.5
                self.y -= (dy / distancia) * self.velocidad * 0.5
                self.estado = "atacando"
            elif distancia > 300:  # Muy lejos, acercarse
                self.x += (dx / distancia) * self.velocidad
                self.y += (dy / distancia) * self.velocidad
                self.estado = "patrullando"
            else:  # Distancia óptima, mantenerse
                # Movimiento lateral ocasional
                if random.random() < 0.1:
                    perpendicular_x = -dy / distancia
                    perpendicular_y = dx / distancia
                    self.x += perpendicular_x * self.velocidad * random.choice([-1, 1])
                    self.y += perpendicular_y * self.velocidad * random.choice([-1, 1])
                self.estado = "atacando"
    
    def disparar_al_jugador(self, jugador):
        tiempo_actual = pygame.time.get_ticks()
        if tiempo_actual - self.ultimo_disparo > self.cadencia_disparo:
            dx = jugador.x - self.x
            dy = jugador.y - self.y
            distancia = math.sqrt(dx**2 + dy**2)
            
            if distancia > 0 and distancia < 350:
                # Añadir imprecisión
                precision_factor = self.precision
                vel_x = (dx / distancia) * 8 * precision_factor + random.uniform(-1, 1)
                vel_y = (dy / distancia) * 8 * precision_factor + random.uniform(-1, 1)
                self.ultimo_disparo = tiempo_actual
                
                # Crear flash del disparo enemigo
                particulas = []
                for _ in range(3):
                    p_vel_x = random.uniform(-1, 1) + vel_x * 0.2
                    p_vel_y = random.uniform(-1, 1) + vel_y * 0.2
                    particulas.append(Particula(
                        self.x + self.ancho // 2, 
                        self.y + self.alto // 2,
                        p_vel_x, p_vel_y, 
                        ROJO_SANGRE, 10
                    ))
                
                return Bala(self.x + self.ancho // 2, self.y + self.alto // 2, vel_x, vel_y, False), particulas
        return None, []
    
    def recibir_danio(self, danio):
        self.vida -= danio
        self.estado = "herido"
        return self.vida <= 0
    
    def dibujar(self, pantalla):
        # Cambiar color si está herido
        if self.estado == "herido" and self.vida > 0:
            sprite_herido = crear_sprite_soldado((100, 0, 0), self.ancho, self.alto)
            pantalla.blit(sprite_herido, (self.x, self.y))
        else:
            pantalla.blit(self.sprite, (self.x, self.y))
        
        # Barra de vida más detallada
        ancho_barra = self.ancho
        alto_barra = 6
        vida_porcentaje = self.vida / self.vida_max
        
        # Fondo de la barra
        pygame.draw.rect(pantalla, NEGRO, (self.x, self.y - 12, ancho_barra, alto_barra))
        
        # Barra de vida con colores según el estado
        if vida_porcentaje > 0.6:
            color_vida = VERDE
        elif vida_porcentaje > 0.3:
            color_vida = AMARILLO
        else:
            color_vida = ROJO
            
        pygame.draw.rect(pantalla, color_vida, (self.x, self.y - 12, ancho_barra * vida_porcentaje, alto_barra))
        pygame.draw.rect(pantalla, BLANCO, (self.x, self.y - 12, ancho_barra, alto_barra), 1)

class Bala:
    def __init__(self, x, y, vel_x, vel_y, del_jugador):
        self.x = x
        self.y = y
        self.vel_x = vel_x
        self.vel_y = vel_y
        self.del_jugador = del_jugador
        self.radio = 2
        self.sprite = crear_sprite_bala()
        self.angulo = math.atan2(vel_y, vel_x)
        
    def actualizar(self):
        self.x += self.vel_x
        self.y += self.vel_y
        return (0 <= self.x <= ANCHO and 0 <= self.y <= ALTO)
    
    def dibujar(self, pantalla):
        # Rotar sprite de bala según dirección
        sprite_rotado = pygame.transform.rotate(self.sprite, -math.degrees(self.angulo))
        rect = sprite_rotado.get_rect(center=(int(self.x), int(self.y)))
        pantalla.blit(sprite_rotado, rect)
        
        # Estela de la bala
        trail_length = 15
        end_x = self.x - math.cos(self.angulo) * trail_length
        end_y = self.y - math.sin(self.angulo) * trail_length
        color = (255, 255, 100) if self.del_jugador else (255, 100, 100)
        pygame.draw.line(pantalla, color, (self.x, self.y), (end_x, end_y), 2)

class Powerup:
    def __init__(self, x, y, tipo):
        self.x = x
        self.y = y
        self.tipo = tipo
        self.ancho = 25
        self.alto = 25
        self.tiempo_vida = pygame.time.get_ticks() + 15000
        self.animacion = 0
        
    def actualizar(self):
        self.animacion += 0.2
        return pygame.time.get_ticks() < self.tiempo_vida
    
    def dibujar(self, pantalla):
        # Efecto de flotación
        offset_y = int(math.sin(self.animacion) * 3)
        y_actual = self.y + offset_y
        
        if self.tipo == "vida":
            # Dibujar cruz médica
            pygame.draw.rect(pantalla, BLANCO, (self.x, y_actual, self.ancho, self.alto))
            pygame.draw.rect(pantalla, ROJO, (self.x + 10, y_actual + 5, 5, 15))
            pygame.draw.rect(pantalla, ROJO, (self.x + 5, y_actual + 10, 15, 5))
        elif self.tipo == "municion":
            # Dibujar caja de munición
            pygame.draw.rect(pantalla, (139, 69, 19), (self.x, y_actual, self.ancho, self.alto))
            pygame.draw.rect(pantalla, AMARILLO, (self.x + 5, y_actual + 5, 15, 4))
            pygame.draw.rect(pantalla, AMARILLO, (self.x + 5, y_actual + 11, 15, 4))
            pygame.draw.rect(pantalla, AMARILLO, (self.x + 5, y_actual + 17, 15, 4))
        
        # Brillo
        pygame.draw.rect(pantalla, AMARILLO, (self.x, y_actual, self.ancho, self.alto), 2)

class Juego:
    def __init__(self):
        self.pantalla = pygame.display.set_mode((ANCHO, ALTO))
        pygame.display.set_caption("Modern Combat Ops - Call of Duty Style")
        self.reloj = pygame.time.Clock()
        self.jugador = Jugador(ANCHO // 2, ALTO // 2)
        self.enemigos = []
        self.balas = []
        self.particulas = []
        self.powerups = []
        self.puntuacion = 0
        self.oleada = 1
        self.enemigos_eliminados = 0
        self.fuente = pygame.font.Font(None, 36)
        self.fuente_pequena = pygame.font.Font(None, 24)
        self.fuente_grande = pygame.font.Font(None, 48)
        self.tiempo_ultimo_enemigo = 0
        self.tiempo_ultimo_powerup = 0
        self.juego_terminado = False
        self.tiempo_oleada = 0
        
    def crear_fondo(self):
        """Crear un fondo más elaborado"""
        fondo = pygame.Surface((ANCHO, ALTO))
        fondo.fill((101, 67, 33))  # Color base tierra
        
        # Añadir textura
        for _ in range(200):
            x = random.randint(0, ANCHO)
            y = random.randint(0, ALTO)
            color_variacion = random.randint(-20, 20)
            color = (max(0, 101 + color_variacion), 
                    max(0, 67 + color_variacion), 
                    max(0, 33 + color_variacion))
            pygame.draw.circle(fondo, color, (x, y), random.randint(2, 8))
        
        return fondo
    
    def generar_enemigos(self):
        tiempo_actual = pygame.time.get_ticks()
        max_enemigos = min(self.oleada + 3, 10)  # Máximo 10 enemigos
        
        if tiempo_actual - self.tiempo_ultimo_enemigo > max(1000, 3000 - self.oleada * 200):
            if len(self.enemigos) < max_enemigos:
                lado = random.randint(0, 3)
                if lado == 0:  # Arriba
                    x, y = random.randint(0, ANCHO), -50
                elif lado == 1:  # Derecha
                    x, y = ANCHO + 50, random.randint(0, ALTO)
                elif lado == 2:  # Abajo
                    x, y = random.randint(0, ANCHO), ALTO + 50
                else:  # Izquierda
                    x, y = -50, random.randint(0, ALTO)
                
                # Tipo de enemigo según oleada
                tipo = "soldado" if self.oleada < 5 else random.choice(["soldado", "elite"])
                self.enemigos.append(Enemigo(x, y, tipo))
                self.tiempo_ultimo_enemigo = tiempo_actual
    
    def generar_powerups(self):
        tiempo_actual = pygame.time.get_ticks()
        if tiempo_actual - self.tiempo_ultimo_powerup > 12000:  # Cada 12 segundos
            x = random.randint(50, ANCHO - 50)
            y = random.randint(50, ALTO - 50)
            # Más probabilidad de vida si está herido
            if self.jugador.vida < 50:
                tipo = random.choices(["vida", "municion"], weights=[0.7, 0.3])[0]
            else:
                tipo = random.choice(["vida", "municion"])
            self.powerups.append(Powerup(x, y, tipo))
            self.tiempo_ultimo_powerup = tiempo_actual
    
    def colisiones(self):
        particulas_impacto = []
        
        # Colisiones bala-enemigo
        for bala in self.balas[:]:
            if bala.del_jugador:
                for enemigo in self.enemigos[:]:
                    if (bala.x - bala.radio < enemigo.x + enemigo.ancho and
                        bala.x + bala.radio > enemigo.x and
                        bala.y - bala.radio < enemigo.y + enemigo.alto and
                        bala.y + bala.radio > enemigo.y):
                        
                        # Crear partículas de impacto
                        for _ in range(8):
                            p_vel_x = random.uniform(-3, 3)
                            p_vel_y = random.uniform(-3, 3)
                            particulas_impacto.append(Particula(
                                bala.x, bala.y, p_vel_x, p_vel_y, ROJO_SANGRE, 20
                            ))
                        
                        if enemigo.recibir_danio(35):
                            self.enemigos.remove(enemigo)
                            self.puntuacion += 150
                            self.enemigos_eliminados += 1
                            self.jugador.kills += 1
                            self.jugador.experiencia += 25
                            
                            # Explosion al morir
                            for _ in range(15):
                                p_vel_x = random.uniform(-5, 5)
                                p_vel_y = random.uniform(-5, 5)
                                particulas_impacto.append(Particula(
                                    enemigo.x + enemigo.ancho//2, 
                                    enemigo.y + enemigo.alto//2,
                                    p_vel_x, p_vel_y, NARANJA, 30
                                ))
                        
                        self.balas.remove(bala)
                        break
        
        # Colisiones bala-jugador
        for bala in self.balas[:]:
            if not bala.del_jugador:
                if (bala.x - bala.radio < self.jugador.x + self.jugador.ancho and
                    bala.x + bala.radio > self.jugador.x and
                    bala.y - bala.radio < self.jugador.y + self.jugador.alto and
                    bala.y + bala.radio > self.jugador.y):
                    
                    self.jugador.recibir_danio(15)
                    
                    # Partículas de impacto en jugador
                    for _ in range(5):
                        p_vel_x = random.uniform(-2, 2)
                        p_vel_y = random.uniform(-2, 2)
                        particulas_impacto.append(Particula(
                            bala.x, bala.y, p_vel_x, p_vel_y, ROJO, 15
                        ))
                    
                    self.balas.remove(bala)
        
        self.particulas.extend(particulas_impacto)
        
        # Colisiones jugador-powerup
        for powerup in self.powerups[:]:
            if (self.jugador.x < powerup.x + powerup.ancho and
                self.jugador.x + self.jugador.ancho > powerup.x and
                self.jugador.y < powerup.y + powerup.alto and
                self.jugador.y + self.jugador.alto > powerup.y):
                
                if powerup.tipo == "vida":
                    self.jugador.vida = min(self.jugador.vida_max, self.jugador.vida + 40)
                    self.puntuacion += 50
                elif powerup.tipo == "municion":
                    self.jugador.municion = self.jugador.municion_max
                    self.jugador.recargando = False
                    self.puntuacion += 25
                
                # Partículas de recogida
                for _ in range(10):
                    p_vel_x = random.uniform(-3, 3)
                    p_vel_y = random.uniform(-3, 3)
                    color = VERDE if powerup.tipo == "vida" else AZUL
                    self.particulas.append(Particula(
                        powerup.x + powerup.ancho//2,
                        powerup.y + powerup.alto//2,
                        p_vel_x, p_vel_y, color, 25
                    ))
                
                self.powerups.remove(powerup)
    
    def actualizar(self):
        if self.juego_terminado:
            return
        
        mouse_pos = pygame.mouse.get_pos()
        teclas = pygame.key.get_pressed()
        self.jugador.mover(teclas)
        self.jugador.actualizar()
        
        # Sistema de oleadas mejorado
        if self.enemigos_eliminados >= self.oleada * 6:
            self.oleada += 1
            self.enemigos_eliminados = 0
            self.tiempo_oleada = pygame.time.get_ticks() + 3000  # 3 segundos de pausa
        
        self.generar_enemigos()
        self.generar_powerups()
        
        # Actualizar enemigos
        for enemigo in self.enemigos:
            enemigo.mover_hacia_jugador(self.jugador)
            nueva_bala, nuevas_particulas = enemigo.disparar_al_jugador(self.jugador)
            if nueva_bala:
                self.balas.append(nueva_bala)
                self.particulas.extend(nuevas_particulas)
        
        # Actualizar balas
        for bala in self.balas[:]:
            if not bala.actualizar():
                self.balas.remove(bala)
        
        # Actualizar partículas
        for particula in self.particulas[:]:
            if not particula.actualizar():
                self.particulas.remove(particula)
        
        # Actualizar powerups
        for powerup in self.powerups[:]:
            if not powerup.actualizar():
                self.powerups.remove(powerup)
        
        self.colisiones()
        
        if self.jugador.vida <= 0:
            self.juego_terminado = True
    
    def dibujar_hud_avanzado(self):
        # Panel de información principal
        panel_alto = 120
        panel_superficie = pygame.Surface((ANCHO, panel_alto), pygame.SRCALPHA)
        panel_superficie.fill((0, 0, 0, 180))
        self.pantalla.blit(panel_superficie, (0, 0))
        
        # Información del jugador
        texto_mision = self.fuente_pequena.render("OPERACIÓN: DESERT STORM", True, AMARILLO)
        self.pantalla.blit(texto_mision, (10, 5))
        
        # Barra de vida estilizada
        vida_ancho, vida_alto = 300, 25
        vida_x, vida_y = 10, 30
        vida_porcentaje = self.jugador.vida / self.jugador.vida_max
        
        # Fondo de la barra
        pygame.draw.rect(self.pantalla, (50, 50, 50), (vida_x, vida_y, vida_ancho, vida_alto))
        
        # Barra de vida con gradiente
        if vida_porcentaje > 0.6:
            color_vida = VERDE
        elif vida_porcentaje > 0.3:
            color_vida = AMARILLO
        else:
            color_vida = ROJO
            
        pygame.draw.rect(self.pantalla, color_vida, (vida_x, vida_y, vida_ancho * vida_porcentaje, vida_alto))
        pygame.draw.rect(self.pantalla, BLANCO, (vida_x, vida_y, vida_ancho, vida_alto), 2)
        
        # Texto de vida
        texto_vida = self.fuente_pequena.render(f"HP: {int(self.jugador.vida)}/{self.jugador.vida_max}", True, BLANCO)
        self.pantalla.blit(texto_vida, (vida_x + 5, vida_y + 5))
        
        # Estado del arma
        arma_y = 65
        color_municion = ROJO if self.jugador.municion <= 5 else BLANCO
        texto_arma = self.fuente_pequena.render(f"Arma: {self.jugador.arma}", True, BLANCO)
        texto_municion = self.fuente_pequena.render(f"Munición: {self.jugador.municion}/{self.jugador.municion_max}", True, color_municion)
        
        self.pantalla.blit(texto_arma, (10, arma_y))
        self.pantalla.blit(texto_municion, (150, arma_y))
        
        # Estado de recarga con barra de progreso
        if self.jugador.recargando:
            tiempo_restante = max(0, self.jugador.tiempo_recarga - pygame.time.get_ticks())
            progreso = 1 - (tiempo_restante / 2500)  # 2.5 segundos total
            
            # Barra de recarga
            recarga_ancho = 200
            recarga_alto = 8
            recarga_x = 320
            pygame.draw.rect(self.pantalla, (50, 50, 50), (recarga_x, arma_y + 10, recarga_ancho, recarga_alto))
            pygame.draw.rect(self.pantalla, AMARILLO, (recarga_x, arma_y + 10, recarga_ancho * progreso, recarga_alto))
            pygame.draw.rect(self.pantalla, BLANCO, (recarga_x, arma_y + 10, recarga_ancho, recarga_alto), 1)
            
            texto_recarga = self.fuente_pequena.render("RECARGANDO...", True, AMARILLO)
            self.pantalla.blit(texto_recarga, (recarga_x, arma_y - 5))
        
        # Estadísticas del jugador
        stats_x = 10
        stats_y = 95
        texto_kills = self.fuente_pequena.render(f"Kills: {self.jugador.kills}", True, BLANCO)
        texto_exp = self.fuente_pequena.render(f"XP: {self.jugador.experiencia}", True, BLANCO)
        
        self.pantalla.blit(texto_kills, (stats_x, stats_y))
        self.pantalla.blit(texto_exp, (stats_x + 80, stats_y))
        
        # Información de la misión (lado derecho)
        info_x = ANCHO - 300
        
        # Panel de misión
        pygame.draw.rect(self.pantalla, (0, 0, 0, 180), (info_x - 10, 10, 290, 100))
        pygame.draw.rect(self.pantalla, AMARILLO, (info_x - 10, 10, 290, 100), 2)
        
        texto_puntuacion = self.fuente.render(f"Puntuación: {self.puntuacion:,}", True, BLANCO)
        texto_oleada = self.fuente.render(f"Oleada: {self.oleada}", True, AMARILLO)
        texto_enemigos = self.fuente_pequena.render(f"Enemigos restantes: {len(self.enemigos)}", True, BLANCO)
        
        self.pantalla.blit(texto_puntuacion, (info_x, 20))
        self.pantalla.blit(texto_oleada, (info_x, 50))
        self.pantalla.blit(texto_enemigos, (info_x, 75))
        
        # Minimapa (esquina superior derecha)
        mapa_size = 150
        mapa_x = ANCHO - mapa_size - 10
        mapa_y = 120
        
        # Fondo del minimapa
        pygame.draw.rect(self.pantalla, (0, 50, 0, 180), (mapa_x, mapa_y, mapa_size, mapa_size))
        pygame.draw.rect(self.pantalla, VERDE, (mapa_x, mapa_y, mapa_size, mapa_size), 2)
        
        # Jugador en minimapa
        jugador_x_mapa = int(mapa_x + (self.jugador.x / ANCHO) * mapa_size)
        jugador_y_mapa = int(mapa_y + (self.jugador.y / ALTO) * mapa_size)
        pygame.draw.circle(self.pantalla, AZUL, (jugador_x_mapa, jugador_y_mapa), 3)
        
        # Enemigos en minimapa
        for enemigo in self.enemigos:
            enemigo_x_mapa = int(mapa_x + (enemigo.x / ANCHO) * mapa_size)
            enemigo_y_mapa = int(mapa_y + (enemigo.y / ALTO) * mapa_size)
            pygame.draw.circle(self.pantalla, ROJO, (enemigo_x_mapa, enemigo_y_mapa), 2)
        
        # Powerups en minimapa
        for powerup in self.powerups:
            powerup_x_mapa = int(mapa_x + (powerup.x / ANCHO) * mapa_size)
            powerup_y_mapa = int(mapa_y + (powerup.y / ALTO) * mapa_size)
            color = VERDE if powerup.tipo == "vida" else AMARILLO
            pygame.draw.circle(self.pantalla, color, (powerup_x_mapa, powerup_y_mapa), 2)
        
        # Controles (parte inferior)
        controles_y = ALTO - 150
        panel_controles = pygame.Surface((ANCHO, 150), pygame.SRCALPHA)
        panel_controles.fill((0, 0, 0, 120))
        self.pantalla.blit(panel_controles, (0, controles_y))
        
        controles = [
            "CONTROLES DE COMBATE:",
            "WASD - Movimiento táctico",
            "Mouse - Apuntar y disparar", 
            "R - Recarga rápida",
            "ESC - Abandonar misión"
        ]
        
        for i, control in enumerate(controles):
            color = AMARILLO if i == 0 else GRIS
            fuente = self.fuente_pequena if i > 0 else self.fuente_pequena
            texto = fuente.render(control, True, color)
            self.pantalla.blit(texto, (20, controles_y + 10 + i * 25))
        
        # Notificación de oleada nueva
        tiempo_actual = pygame.time.get_ticks()
        if hasattr(self, 'tiempo_oleada') and tiempo_actual < self.tiempo_oleada:
            texto_nueva_oleada = self.fuente_grande.render(f"¡OLEADA {self.oleada}!", True, AMARILLO)
            rect = texto_nueva_oleada.get_rect(center=(ANCHO//2, ALTO//2 - 100))
            
            # Fondo semi-transparente
            fondo_notif = pygame.Surface((rect.width + 40, rect.height + 20), pygame.SRCALPHA)
            fondo_notif.fill((0, 0, 0, 200))
            self.pantalla.blit(fondo_notif, (rect.x - 20, rect.y - 10))
            
            self.pantalla.blit(texto_nueva_oleada, rect)
    
    def dibujar_efectos_ambientales(self):
        """Añadir efectos ambientales como humo y polvo"""
        # Partículas de ambiente ocasionales
        if random.random() < 0.02:  # 2% de probabilidad cada frame
            x = random.randint(0, ANCHO)
            y = ALTO
            vel_x = random.uniform(-0.5, 0.5)
            vel_y = random.uniform(-1, -0.5)
            self.particulas.append(Particula(x, y, vel_x, vel_y, (139, 119, 101), 120))
    
    def dibujar_crosshair(self, mouse_pos):
        """Dibujar mira táctica"""
        x, y = mouse_pos
        tamaño = 15
        grosor = 2
        
        # Líneas de la mira
        pygame.draw.line(self.pantalla, VERDE, (x - tamaño, y), (x - 5, y), grosor)
        pygame.draw.line(self.pantalla, VERDE, (x + 5, y), (x + tamaño, y), grosor)
        pygame.draw.line(self.pantalla, VERDE, (x, y - tamaño), (x, y - 5), grosor)
        pygame.draw.line(self.pantalla, VERDE, (x, y + 5), (x, y + tamaño), grosor)
        
        # Círculo central
        pygame.draw.circle(self.pantalla, VERDE, (x, y), 3, 1)
        
        # Indicador de precisión
        if self.jugador.municion > 0 and not self.jugador.recargando:
            pygame.draw.circle(self.pantalla, (0, 255, 0, 50), (x, y), 25, 1)
        else:
            pygame.draw.circle(self.pantalla, (255, 0, 0, 50), (x, y), 25, 1)
    
    def dibujar_game_over(self):
        """Pantalla de game over mejorada"""
        # Overlay principal
        overlay = pygame.Surface((ANCHO, ALTO), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 200))
        self.pantalla.blit(overlay, (0, 0))
        
        # Panel central
        panel_ancho = 600
        panel_alto = 400
        panel_x = (ANCHO - panel_ancho) // 2
        panel_y = (ALTO - panel_alto) // 2
        
        pygame.draw.rect(self.pantalla, (50, 0, 0), (panel_x, panel_y, panel_ancho, panel_alto))
        pygame.draw.rect(self.pantalla, ROJO, (panel_x, panel_y, panel_ancho, panel_alto), 3)
        
        # Título
        texto_titulo = self.fuente_grande.render("MISIÓN FALLIDA", True, ROJO)
        rect_titulo = texto_titulo.get_rect(center=(ANCHO//2, panel_y + 60))
        self.pantalla.blit(texto_titulo, rect_titulo)
        
        # Subtítulo
        texto_subtitulo = self.fuente.render("KIA - Killed In Action", True, BLANCO)
        rect_subtitulo = texto_subtitulo.get_rect(center=(ANCHO//2, panel_y + 110))
        self.pantalla.blit(texto_subtitulo, rect_subtitulo)
        
        # Estadísticas finales
        estadisticas = [
            f"Puntuación Final: {self.puntuacion:,}",
            f"Oleadas Completadas: {self.oleada - 1}",
            f"Enemigos Eliminados: {self.jugador.kills}",
            f"Experiencia Ganada: {self.jugador.experiencia} XP"
        ]
        
        y_stats = panel_y + 160
        for i, stat in enumerate(estadisticas):
            texto = self.fuente_pequena.render(stat, True, BLANCO)
            rect = texto.get_rect(center=(ANCHO//2, y_stats + i * 30))
            self.pantalla.blit(texto, rect)
        
        # Ranking simulado
        if self.puntuacion > 5000:
            rango = "VETERANO"
            color_rango = AMARILLO
        elif self.puntuacion > 2000:
            rango = "SOLDADO EXPERIMENTADO"
            color_rango = VERDE
        elif self.puntuacion > 500:
            rango = "SOLDADO REGULAR" 
            color_rango = BLANCO
        else:
            rango = "RECLUTA"
            color_rango = GRIS
        
        texto_rango = self.fuente.render(f"Rango Alcanzado: {rango}", True, color_rango)
        rect_rango = texto_rango.get_rect(center=(ANCHO//2, panel_y + 300))
        self.pantalla.blit(texto_rango, rect_rango)
        
        # Instrucciones
        texto_instrucciones = self.fuente_pequena.render("ESPACIO - Nueva Misión | ESC - Retirada", True, GRIS)
        rect_instrucciones = texto_instrucciones.get_rect(center=(ANCHO//2, panel_y + 350))
        self.pantalla.blit(texto_instrucciones, rect_instrucciones)
    
    def reiniciar(self):
        """Reiniciar el juego"""
        self.jugador = Jugador(ANCHO // 2, ALTO // 2)
        self.enemigos = []
        self.balas = []
        self.particulas = []
        self.powerups = []
        self.puntuacion = 0
        self.oleada = 1
        self.enemigos_eliminados = 0
        self.tiempo_ultimo_enemigo = 0
        self.tiempo_ultimo_powerup = 0
        self.juego_terminado = False
        self.tiempo_oleada = 0
    
    def ejecutar(self):
        """Bucle principal del juego"""
        ejecutando = True
        fondo = self.crear_fondo()
        
        # Ocultar cursor del sistema
        pygame.mouse.set_visible(False)
        
        while ejecutando:
            mouse_pos = pygame.mouse.get_pos()
            
            for evento in pygame.event.get():
                if evento.type == pygame.QUIT:
                    ejecutando = False
                
                elif evento.type == pygame.KEYDOWN:
                    if evento.key == pygame.K_ESCAPE:
                        ejecutando = False
                    elif evento.key == pygame.K_r and not self.juego_terminado:
                        self.jugador.recargar()
                    elif evento.key == pygame.K_SPACE and self.juego_terminado:
                        self.reiniciar()
                        fondo = self.crear_fondo()  # Nuevo fondo
                
                elif evento.type == pygame.MOUSEBUTTONDOWN and not self.juego_terminado:
                    if evento.button == 1:  # Click izquierdo
                        nueva_bala, nuevas_particulas = self.jugador.disparar(mouse_pos)
                        if nueva_bala:
                            self.balas.append(nueva_bala)
                            self.particulas.extend(nuevas_particulas)
            
            # Actualizar
            self.actualizar()
            self.dibujar_efectos_ambientales()
            
            # Dibujar
            self.pantalla.blit(fondo, (0, 0))
            
            # Dibujar partículas de fondo primero
            for particula in self.particulas:
                particula.dibujar(self.pantalla)
            
            # Dibujar objetos del juego
            if not self.juego_terminado:
                self.jugador.dibujar(self.pantalla, mouse_pos)
            
            for enemigo in self.enemigos:
                enemigo.dibujar(self.pantalla)
            
            for bala in self.balas:
                bala.dibujar(self.pantalla)
            
            for powerup in self.powerups:
                powerup.dibujar(self.pantalla)
            
            # Dibujar interfaz
            self.dibujar_hud_avanzado()
            
            # Dibujar mira personalizada
            if not self.juego_terminado:
                self.dibujar_crosshair(mouse_pos)
            
            # Dibujar pantalla de game over
            if self.juego_terminado:
                self.dibujar_game_over()
            
            pygame.display.flip()
            self.reloj.tick(FPS)
        
        pygame.quit()
        sys.exit()

# Ejecutar el juego
if __name__ == "__main__":
    print("🎮 INICIANDO MODERN COMBAT OPS 🎮")
    print("=" * 40)
    print("Cargando assets táctticos...")
    print("Preparando campo de batalla...")
    print("¡Misión iniciada!")
    print("=" * 40)
    
    juego = Juego()
    juego.ejecutar()