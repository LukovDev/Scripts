import cv2
import os
import re

# Настройки
folder_path = 'C:\\Users\\user\\Desktop\\100GOPRO'
output_video_path = "timelapse.mp4"
fps = 10  # Количество кадров в секунду

# Получаем список файлов в папке
images = [f for f in os.listdir(folder_path) if f.lower().endswith(('.jpg', '.jpeg', '.png'))]

# Сортируем файлы по имени (важно, чтобы таймлапс шел по порядку)
# Используем natural sort, чтобы файлы типа 1.jpg, 2.jpg... 10.jpg шли правильно
images.sort(key=lambda x: int(re.search(r'\d+', x).group()) if re.search(r'\d+', x) else 0)

if not images:
    print("Изображения не найдены в указанной папке.")
else:
    # Читаем первое изображение, чтобы узнать размер
    first_image_path = os.path.join(folder_path, images[0])
    frame = cv2.imread(first_image_path)
    height, width, layers = frame.shape

    # Создаем объект для записи видео (используем кодек MP4V)
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    video = cv2.VideoWriter(output_video_path, fourcc, fps, (width, height))

    print("Создаем видео...")
    for image in images:
        img_path = os.path.join(folder_path, image)
        print(f"Frame: {img_path}")
        frame = cv2.imread(img_path)
        video.write(frame)

    # Освобождаем память
    video.release()
    print(f"Готово! Видео сохранено по пути: {output_video_path}")
