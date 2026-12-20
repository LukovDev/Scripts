import time
import math
from math import *
from glm import *
import pygame
import sys

# Инициализация Pygame
pygame.init()

# Настройки окна
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Простое Pygame окно")

bullets = []
delta_time = 1/60
old_pos = vec2(0)
framerate = 0
bps = 1
is_hit = False
interpool_force = vec2(0)
interpool_pos = vec2(0)

class Target:
    position: vec2 = vec2(WIDTH/2, 64)
    velocity: vec2 = vec2(0, 0)

class Bullet:
    speed: float = 5

    def __init__(self, pos: vec2, angle: float) -> None:
        self.position = pos
        self.angle = angle

    def update(self, delta_time: float) -> None:
        self.position.x += sin(radians(self.angle+90)) * (Bullet.speed)
        self.position.y -= cos(radians(self.angle+90)) * (Bullet.speed)

def calculate_bullet_angle(target_pos, target_vel, start_pos, bullet_speed):
    distance = length(start_pos.xy - (target_pos.xy + target_vel.xy))
    time_to_hit = distance / bullet_speed

    target_next_pos = vec2(
        target_pos.x + target_vel.x * time_to_hit,
        target_pos.y + target_vel.y * time_to_hit
    )

    angle = degrees(atan2(
        target_next_pos.y - start_pos.y,
        target_next_pos.x - start_pos.x
    ))

    return angle

# Основной цикл игры
running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    # Заполнение окна белым цветом
    screen.fill((255, 255, 255))
    framerate = framerate+1 if framerate < 60 else 0
    start_time = time.time()

    interpool_force += (pygame.mouse.get_pos()-interpool_pos)*0.5
    interpool_force *= 0.5
    interpool_pos += interpool_force

    Target.position.xy = pygame.mouse.get_pos()
    # Target.position.xy = interpool_pos
    # Target.position.xy = WIDTH/2 + sin(time.time()) * 256, HEIGHT/2 + cos(time.time()) * 256
    # Target.position.x = WIDTH/2 + sin(time.time()) * 256

    Target.velocity.xy = Target.position.xy - old_pos.xy
    old_pos.xy = Target.position.xy

    pygame.draw.circle(screen, (0, 0, 255), (WIDTH/2, HEIGHT/2), 16)

    # Обновление пуль:
    is_hit = False
    for b in list(bullets):
        b.update(delta_time)
        if length(Target.position.xy - b.position.xy) <= (4 + 8):
            bullets.remove(b)
            is_hit = True
        pygame.draw.circle(screen, (0, 255, 0), b.position.xy, 4)

        if not (0 <= b.position.x <= WIDTH and 0 <= b.position.y <= HEIGHT):
            if b in bullets: bullets.remove(b)

    color = (255, 0, 0) if not is_hit else (255, 255, 0)
    pygame.draw.circle(screen, color, Target.position.xy, 8)

    angle = calculate_bullet_angle(Target.position.xy, Target.velocity.xy, vec2(WIDTH/2, HEIGHT/2), Bullet.speed)

    if len(bullets) < 100 and framerate%bps+1 == bps:
        bullets.append(Bullet(vec2(WIDTH/2, HEIGHT/2), angle))

    pygame.draw.line(screen, (255, 128, 0), (WIDTH/2, HEIGHT/2), Target.position.xy, 1)
    pygame.draw.line(screen, (128, 0, 255), (WIDTH/2, HEIGHT/2), (WIDTH/2 + (sin(radians(-angle+90)) * 64), HEIGHT/2 + (cos(radians(-angle+90)) * 64)), 1)

    # Обновление экрана
    pygame.display.flip()
    time.sleep(1/60)
    delta_time = time.time() - start_time

# Завершение работы Pygame
pygame.quit()
sys.exit()
