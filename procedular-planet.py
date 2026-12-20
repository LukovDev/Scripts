import pygame
from pygame.locals import *
from OpenGL.GL import *
from OpenGL.GLU import *
import noise
import math
import time

pygame.init()
width, height = 800, 600
display = (width, height)
pygame.display.set_mode(display, DOUBLEBUF | OPENGL)
pygame.display.set_caption('Illuminated Sphere')

glMatrixMode(GL_PROJECTION)
gluPerspective(45, (display[0] / display[1]), 0.1, 50.0)
glRotatef(180, 0, 1, 0)
glTranslatef(0.0, 0.0, 10)

def perlin_noise(x, y, z):
    return noise.pnoise3(x, y, z, octaves=3, persistence=0.75, lacunarity=2.0, repeatx=1024, repeaty=1024, repeatz=1024, base=0)

def get_vertex(radius, num_slices, num_stacks, noise_enabled):
    vertices = []
    normals = []
    indices = []

    for i in range(num_stacks + 1):
        lat = math.pi * (-0.5 + i / num_stacks)
        y = math.sin(lat)
        r = math.cos(lat)

        for j in range(num_slices + 1):
            lng = 2 * math.pi * j / num_slices
            x = r * math.cos(lng)
            z = r * math.sin(lng)

            if noise_enabled: h = radius + 0.5 * perlin_noise(x, y, z)
            else: h = radius

            vertices.extend([x * h, y * h, z * h])
            normals.extend([x, y, z])

    for i in range(num_stacks):
        for j in range(num_slices):
            indices.extend([
                i * (num_slices + 1) + j,
                (i + 1) * (num_slices + 1) + j,
                i * (num_slices + 1) + j + 1,
            ])
            indices.extend([
                i * (num_slices + 1) + j + 1,
                (i + 1) * (num_slices + 1) + j,
                (i + 1) * (num_slices + 1) + j + 1,
            ])
    return vertices, normals, indices

def draw_perlin_sphere(radius, num_slices, num_stacks, color, noise_enabled):
    vertices, normals, indices = get_vertex(radius, num_slices, num_stacks, noise_enabled)

    glColor(*color)
    glBegin(GL_TRIANGLES)
    for i in range(0, len(indices), 3):
        for j in range(3):
            vertex_index = indices[i + j]
            normal = normals[vertex_index * 3: vertex_index * 3 + 3]
            glVertex3fv(vertices[vertex_index * 3: vertex_index * 3 + 3])
            glNormal3fv(normal)
    glEnd()

def setup_lighting():
    glEnable(GL_LIGHTING)
    glEnable(GL_LIGHT0)
    glLightfv(GL_LIGHT0, GL_POSITION, (0, 5, -10, 1))
    glLightfv(GL_LIGHT0, GL_DIFFUSE, (0.75, 0.75, 0.75, 1))
    glLightfv(GL_LIGHT0, GL_SPECULAR, (1, 1, 1, 1))
    glEnable(GL_COLOR_MATERIAL)
    glColorMaterial(GL_FRONT_AND_BACK, GL_AMBIENT_AND_DIFFUSE)

def main():
    setup_lighting()

    glEnable(GL_DEPTH_TEST)
    glEnable(GL_NORMALIZE)
    # Включаем поддержку альфа канала:
    glEnable(GL_ALPHA_TEST)

    # Включаем смешивание цветов (например, для альфа канала):
    glEnable(GL_BLEND)
    
    # Позволяет смешивать цвет объекта с фоном или другими объектами:
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                quit()

        # glMatrixMode(GL_PROJECTION)
        # glLoadIdentity()  # Обнуляем матрицу проекции перед каждым кадром
        # gluPerspective(45, (display[0] / display[1]), 0.1, 50.0)

        glMatrixMode(GL_MODELVIEW)
        # glLoadIdentity()  # Обнуляем матрицу модели перед каждым кадром
        # glTranslatef(0.0, 0.0, -10)
        glRotatef(1, True, True, True)
        glLightfv(GL_LIGHT0, GL_POSITION, (math.sin(time.time())*10, math.cos(time.time())*10, 0, 1))
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
        draw_perlin_sphere(2.0, 24, 12, (.5, 1, .5), True)
        draw_perlin_sphere(2.0, 24, 12, (0, .5, 1, 0.8), False)
        pygame.display.flip()
        pygame.time.wait(0)

if __name__ == "__main__":
    main()
