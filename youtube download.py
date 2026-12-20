#
# Код для скачивания видео с ютуба.
# pip install yt-dlp
#

import yt_dlp

# Ввод ссылки
url = "https://www.youtube.com/watch?v=GPew1F7tJBo&list=RDGPew1F7tJBo&start_radio=1&ab_channel=MakanParsii"

# Настройка параметров загрузки
options = {
    'format': 'bv*+ba/b[ext=mp4]/b',
    'merge_output_format': 'mp4',
    'outtmpl': '%(title)s.%(ext)s',
}

# Скачивание видео
with yt_dlp.YoutubeDL(options) as ydl:
    ydl.download([url])

print("Загрузка завершена!")
