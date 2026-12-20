# Импортируем библиотеки:
import sys
import pygame
from random import randint
from pygame.locals import *
pygame.init()


# Переменные:
if True:
	FPS = 8
	title = "Змейка"
	Run = True

	MapList = []  # ----- Список ячеек карты.
	MapCellSize = 32  # - Размер одной ячейки в пикселях.
	MapWidth = 33  # -- Ширина карты. 42
	MapHeight = 18  # - Высота карты. 22

	window_size = [MapWidth*MapCellSize, MapHeight*MapCellSize]


# Окно:
if True:
	screen = pygame.display.set_mode(window_size)  # - Экран.
	pygame.display.set_caption(title)  # Устанавливаем заголовок окна.
	# pygame.display.set_icon(pygame.image.load("icon.png").convert_alpha())
	clock = pygame.time.Clock()


# Класс змейки:
class Player:
	def __init__(self, PosCellX, PosCellY):
		self.PosCellX = PosCellX
		self.PosCellY = PosCellY
		self.MovUp = True
		self.MovLeft = False
		self.MovDown = False
		self.MovRight = False
		self.Length = 1
		self.Snakes = [(PosCellX, PosCellY)]

	def Update(self):
		global FPS
		keys = pygame.key.get_pressed()
		
		# Движение вверх:
		if (keys[pygame.K_w] or keys[pygame.K_UP]) and not self.MovDown:
			self.MovUp = True
			self.MovLeft = False
			self.MovDown = False
			self.MovRight = False
		elif (keys[pygame.K_a] or keys[pygame.K_LEFT]) and not self.MovRight:
			self.MovUp = False
			self.MovLeft = True
			self.MovDown = False
			self.MovRight = False
		elif (keys[pygame.K_s] or keys[pygame.K_DOWN]) and not self.MovUp:
			self.MovUp = False
			self.MovLeft = False
			self.MovDown = True
			self.MovRight = False
		elif (keys[pygame.K_d] or keys[pygame.K_RIGHT]) and not self.MovLeft:
			self.MovUp = False
			self.MovLeft = False
			self.MovDown = False
			self.MovRight = True

		# Движение вверх:
		if self.MovUp:
			if self.PosCellY == 0:
				self.PosCellY = MapHeight - 1
			else:
				self.PosCellY -= 1

		# Движение влево:
		elif self.MovLeft:
			if self.PosCellX == 0:
				self.PosCellX = MapWidth - 1
			else:
				self.PosCellX -= 1

		# Движение вниз:
		elif self.MovDown:
			if self.PosCellY == MapHeight - 1:
				self.PosCellY = 0
			else:
				self.PosCellY += 1

		# Движение вправо:
		elif self.MovRight:
			if self.PosCellX == MapWidth - 1:
				self.PosCellX = 0
			else:
				self.PosCellX += 1

		self.Snakes.reverse()
		self.Snakes.append((self.PosCellX*MapCellSize, self.PosCellY*MapCellSize))
		self.Snakes = self.Snakes[-self.Length:]
		self.Snakes.reverse()

		# Если Голова игрока находится в том же месте что и яблоко:
		if MapList[self.PosCellX][self.PosCellY] == "apple":
			MapList[self.PosCellX][self.PosCellY] = ""
			MapList[randint(0, MapWidth-1)][randint(0, MapHeight-1)] = "apple"
			self.Length += 1
			FPS += 1


# Настройка игры:
if True:
	# Создание сетки:
	for x in range(MapWidth):
		LineList = []
		for y in range(MapHeight):
			LineList.append("")
		MapList.append(LineList)

	# Объект класса игрока:
	player = Player(int(MapWidth / 2), int(MapHeight / 2))
	MapList[int(MapWidth / 4)][int(MapHeight / 2)] = "apple"


# Функция отрисовки карты:
def DrawMap():
	for x in range(MapWidth):
		for y in range(MapHeight):
			x_pixel = x * MapCellSize
			y_pixel = y * MapCellSize

			if MapList[x][y] == "apple":
				pygame.draw.rect(screen, (255, 16, 16), [x_pixel, y_pixel, MapCellSize, MapCellSize])

			pygame.draw.rect(screen, (16, 16, 16), [x_pixel, y_pixel, MapCellSize, MapCellSize], 1)


# Игровой цикл:
while Run:
	for event in pygame.event.get():
		if event.type == pygame.QUIT:
			pygame.quit()  # --- Закрытие окна.
			sys.exit()  # ------ Закрытие программы из фона.

	# Пре-цикличные штуки:
	if True:
		screen.fill((0, 0, 0))  # Очистка экрана.
		pygame.display.set_caption(title + f" | Длина: {player.Length}")  # Устанавливаем заголовок окна.

	# Основное:
	if True:
		player.Update()  # Обновляем змейку.

		DrawMap()  # Отрисовываем карту

		for snake_index in range(len(player.Snakes)):
			# Отрисовываем змейку:
			Colors = []
			for step in range(len(player.Snakes)):
				Colors.append(step / len(player.Snakes))
			else:
				Colors.append(1)
				Colors.reverse()
			ColorsLen = len(Colors)
			for step in range(ColorsLen):
				Colors[step] *= 255
			pygame.draw.rect(screen, (0, Colors[snake_index], 0), [player.Snakes[snake_index][0], player.Snakes[snake_index][1], MapCellSize, MapCellSize])
			pygame.draw.rect(screen, (0, 128, 0), [player.Snakes[snake_index][0], player.Snakes[snake_index][1], MapCellSize, MapCellSize], 2)

		# Если змейка ест себя:
		if len(player.Snakes) != len(set(player.Snakes)):
			player.Length = 1
			FPS = 8

	# Отрисовка:
	if True:
		pygame.display.update()  # - Обновить экран.
		clock.tick(FPS)  # --------- Задержка цикла.
