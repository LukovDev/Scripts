#
# solarsim.py - Симуляция солнечной системы с использованием секторных координат.
#
# Управление:
# R - Реальное время / Время симуляции.
# I - Подробная информация о телах.
# Space - Стоп / Воспроизведение.
# ESC - Выход.
#


import pygame
import math

pygame.init()

# ================= ОКНО =================
W, H = 960, 540
screen = pygame.display.set_mode((W, H), pygame.RESIZABLE)
pygame.display.set_caption("Solar System — Stable N-Body (1:1)")
clock = pygame.time.Clock()
font = pygame.font.SysFont("consolas", 14)
paused = False
realtime = False
bodyinfo = False

# ================= КОНСТАНТЫ =================
G = 6.67430e-11
AU = 149_597_870_700
TIME_SCALE = 60 * 60 * 24    # 24 часа за секунду (стабильно)
MOUSE_MOVE_BUTTON = 3  # ПКМ.
visible_sectors_size = 16

# ================= СЕКТОРНАЯ СИСТЕМА =================
SECTOR_SIZE = 100_000.0 * 2
HALF_SECTOR = SECTOR_SIZE / 2

def normalize_position(sx, sy, x, y):
    # вычисляем сколько секторов нужно сдвинуть
    shift_x = int(math.floor((x + HALF_SECTOR) / SECTOR_SIZE))
    shift_y = int(math.floor((y + HALF_SECTOR) / SECTOR_SIZE))

    sx += shift_x
    sy += shift_y

    x -= shift_x * SECTOR_SIZE
    y -= shift_y * SECTOR_SIZE

    return sx, sy, x, y


# ================= КАМЕРА =================
cam_sx = cam_sy = 0
cam_x = cam_y = 0.0
zoom = 1 / AU * 350
dragging = False
last_mouse = (0, 0)

# ================= ЦВЕТА =================
BLACK = (0, 0, 0)
WHITE = (230, 230, 230)
YELLOW = (255, 210, 60)
GRAY = (170, 170, 170)
BLUE = (100, 150, 255)
RED = (200, 80, 80)
ORANGE = (220, 170, 120)
CYAN = (160, 220, 220)

# ================= ТЕЛО =================
class Body:
    def __init__(self, name, sx, sy, x, y, vx, vy, m, r, color):
        self.name = name
        self.sx = sx
        self.sy = sy
        self.x = float(x)
        self.y = float(y)
        self.vx = float(vx)
        self.vy = float(vy)
        self.ax = 0.0
        self.ay = 0.0
        self.mass = m
        self.radius = r
        self.color = color

    def global_offset(self, cam_sx, cam_sy):
        dx = (self.sx - cam_sx) * SECTOR_SIZE + self.x - cam_x
        dy = (self.sy - cam_sy) * SECTOR_SIZE + self.y - cam_y
        return dx, dy

    def draw(self):
        dx, dy = self.global_offset(cam_sx, cam_sy)
        sx = dx * zoom + W / 2
        sy = dy * zoom + H / 2
        r = max(1, int(self.radius * zoom))
        try:
            pygame.draw.circle(screen, self.color, (int(sx), int(sy)), r)
        except: pass

# ================= ФИЗИКА =================
def compute_accelerations(bodies):
    for b in bodies:
        b.ax = b.ay = 0.0
    for i, a in enumerate(bodies):
        for b in bodies[i + 1:]:
            dx = (b.sx - a.sx) * SECTOR_SIZE + (b.x - a.x)
            dy = (b.sy - a.sy) * SECTOR_SIZE + (b.y - a.y)
            r2 = dx*dx + dy*dy
            if r2 == 0:
                continue
            r = math.sqrt(r2)
            f = G / r2
            ax = f * dx / r
            ay = f * dy / r
            a.ax += ax * b.mass
            a.ay += ay * b.mass
            b.ax -= ax * a.mass
            b.ay -= ay * a.mass

# ================= СИСТЕМА =================
bodies = []

def add(name, dist, speed, mass, radius, color, parent=None):
    if parent:
        sx, sy = parent.sx, parent.sy
        x = parent.x + dist
        y = parent.y
        vx = parent.vx
        vy = parent.vy + speed
    else:
        sx = sy = 0
        x, y = dist, 0
        vx, vy = 0, speed
    sx, sy, x, y = normalize_position(sx, sy, x, y)
    bodies.append(Body(name, sx, sy, x, y, vx, vy, mass, radius, color))

# --- Солнце ---
sun = Body("Sun", 0, 0, 0, 0, 0, 0, 1.9885e30, 6.9634e8, YELLOW)
bodies.append(sun)

# --- Планеты + луны ---
add("Mercury", 0.387*AU, 47_360, 3.301e23, 2.44e6, GRAY)
add("Venus", 0.723*AU, 35_020, 4.867e24, 6.05e6, WHITE)
earth = Body("Earth", 0, 0, AU, 0, 0, 29_780, 5.972e24, 6.371e6, BLUE)
bodies.append(earth)
add("Moon", 384_400_000, 1_022, 7.342e22, 1.737e6, GRAY, earth)

mars = Body("Mars", 0,0, 1.524*AU, 0, 0, 24_077, 6.417e23, 3.389e6, RED)
bodies.append(mars)
add("Phobos", 9_376_000, 2_138, 1.06e16, 11_000, GRAY, mars)
add("Deimos", 23_463_000, 1_351, 1.48e15, 6_000, GRAY, mars)

jupiter = Body("Jupiter",0,0, 5.203*AU,0,0,13_070,1.898e27,6.99e7,ORANGE)
bodies.append(jupiter)
add("Io", 421_800_000, 17_334, 8.93e22, 1.82e6, GRAY, jupiter)
add("Europa", 671_100_000, 13_740, 4.8e22, 1.56e6, WHITE, jupiter)
add("Ganymede", 1_070_400_000, 10_880, 1.48e23, 2.63e6, GRAY, jupiter)
add("Callisto", 1_882_700_000, 8_200, 1.08e23, 2.41e6, GRAY, jupiter)

saturn = Body("Saturn",0,0, 9.537*AU,0,0,9_680,5.683e26,5.82e7,(210,180,140))
bodies.append(saturn)
add("Titan", 1_221_870_000, 5_570, 1.345e23, 2.575e6, ORANGE, saturn)
add("Rhea", 527_000_000, 8_480, 2.3e21, 764_000, GRAY, saturn)

uranus = Body("Uranus",0,0, 19.19*AU,0,0,6_800,8.681e25,2.536e7,CYAN)
bodies.append(uranus)
add("Titania", 436_000_000, 3_640, 3.4e21, 788_000, GRAY, uranus)

neptune = Body("Neptune",0,0, 30.07*AU,0,0,5_430,1.024e26,2.462e7,(100,100,255))
bodies.append(neptune)
add("Triton", 354_800_000, 4_390, 2.14e22, 1.353e6, GRAY, neptune)

# ================= ИНИЦИАЛИЗАЦИЯ =================
compute_accelerations(bodies)

# ================= ЦИКЛ =================
running = True
while running:
    time_scale = TIME_SCALE
    if realtime: time_scale = 1
    dt = clock.tick(60)/1000 * time_scale

    for e in pygame.event.get():
        if e.type == pygame.QUIT:
            running = False
        elif e.type == pygame.VIDEORESIZE:
            W,H = e.size
        elif e.type == pygame.KEYDOWN:
            if e.key == pygame.K_ESCAPE: running=False
            if e.key == pygame.K_SPACE: paused = not paused
            if e.key == pygame.K_r: realtime = not realtime
            if e.key == pygame.K_i: bodyinfo = not bodyinfo
        elif e.type == pygame.MOUSEBUTTONDOWN:
            if e.button == MOUSE_MOVE_BUTTON: dragging=True; last_mouse=e.pos
            elif e.button == 4: zoom*=1.1
            elif e.button == 5: zoom/=1.1
        elif e.type == pygame.MOUSEBUTTONUP and e.button == MOUSE_MOVE_BUTTON:
            dragging=False
        elif e.type == pygame.MOUSEMOTION and dragging:
            dx,dy = e.pos[0]-last_mouse[0], e.pos[1]-last_mouse[1]
            cam_x-=dx/zoom
            cam_y-=dy/zoom
            cam_sx, cam_sy, cam_x, cam_y = normalize_position(cam_sx, cam_sy, cam_x, cam_y)
            last_mouse=e.pos

    # --- LEAPFROG ---
    if not paused:
        for b in bodies:
            b.x += b.vx*dt + 0.5*b.ax*dt*dt
            b.y += b.vy*dt + 0.5*b.ay*dt*dt
            b.sx, b.sy, b.x, b.y = normalize_position(b.sx, b.sy, b.x, b.y)
        old_acc = [(b.ax,b.ay) for b in bodies]
        compute_accelerations(bodies)
        for b,(ax,ay) in zip(bodies, old_acc):
            b.vx += 0.5*(ax+b.ax)*dt
            b.vy += 0.5*(ay+b.ay)*dt

    # --- РЕНДЕР ---
    # --- добавим в твой код в блок рендера ---
    screen.fill(BLACK)

    # ==== РИСУЕМ СЕКТОРНУЮ СЕТКУ ====
    # определяем видимые сектора по камере
    if SECTOR_SIZE * zoom >= 4.0:  # Если размер сектора более, или равно 4 пикселя на экране, рисуем сетку.
        visible_sectors_x = range(int(cam_sx)-visible_sectors_size, int(cam_sx)+visible_sectors_size)
        visible_sectors_y = range(int(cam_sy)-visible_sectors_size, int(cam_sy)+visible_sectors_size)
        for sx in visible_sectors_x:
            for sy in visible_sectors_y:
                # верхний левый угол сектора
                x0 = (sx - cam_sx)*SECTOR_SIZE+HALF_SECTOR - cam_x
                y0 = (sy - cam_sy)*SECTOR_SIZE+HALF_SECTOR - cam_y
                rect = pygame.Rect(
                    x0*zoom + W/2 - 1,
                    y0*zoom + H/2 - 1,
                    SECTOR_SIZE*zoom + 1,
                    SECTOR_SIZE*zoom + 1
                )
                pygame.draw.rect(screen, (64,64,64), rect, 1)

    # ==== РИСУЕМ ТЕЛА И КООРДИНАТЫ ====
    for b in bodies:
        b.draw()
        if bodyinfo:
            text_offset = [4, 4]  # Отступ всех строк от центра тела.
            line_offset = 15  # Отступ по высоте для каждой строки.
            sx, sy, lx, ly = normalize_position(b.sx, b.sy, b.x, b.y)
            dx, dy = b.global_offset(cam_sx, cam_sy)
            # Направление линии по скорости:
            speed_mag = math.sqrt(b.vx**2 + b.vy**2)
            if speed_mag > 0:
                x1 = dx * zoom + W/2 + (b.vx / speed_mag * 2 * b.radius) * zoom
                y1 = dy * zoom + H/2 + (b.vy / speed_mag * 2 * b.radius) * zoom
                pygame.draw.line(screen, (255, 0, 0), (dx * zoom + W/2, dy * zoom + H/2), (x1, y1), 2)
            lines = [
                f"N:[{b.name}]",
                f"S:[{sx}, {sy}]",
                f"L:[{lx:0.3f}, {ly:0.3f}]",
                f"V:[{b.vx:0.3f}, {b.vy:0.3f}]",
            ]
            for index, line in enumerate(lines):
                screen.blit(
                    font.render(line, True, WHITE),
                    (dx*zoom + W/2 + text_offset[0],
                     dy*zoom + H/2 + text_offset[1] + line_offset*index)
                )
    screen.blit(font.render("Stable Leapfrog | RMB drag | Wheel zoom", True, WHITE), (10,10))
    pygame.display.flip()

pygame.quit()
