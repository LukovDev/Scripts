
import os
import sys
import shutil


# Функция генерации виртуальной среды python:
def venv_generator(venv_path: str, pypi_path: str) -> None:
    print(f"{'< CREATING VIRTUAL ENVIRONMENT >':─^96}")

    # Создаём виртуальную среду:
    print(f"\n> Creating venv...\n")
    if os.path.exists(venv_path): shutil.rmtree(venv_path)
    os.system(f"\"{sys.executable}\" -m venv {venv_path}")

    # Получаем путь до папки с python и pip:
    bin_dir = os.path.join(venv_path, 'Scripts' if os.name == 'nt' else 'bin')

    # Активируем виртуальную среду:
    print("\n> Activating virtual environment...\n")
    os.system(f"\"{os.path.join(bin_dir, 'activate')}\"")

    # Обновляем pip:
    print(f"\n> Updating pip:")
    os.system(f"\"{os.path.join(bin_dir, 'python')}\" -m pip install --upgrade pip")

    # Загружаем список нужных библиотек:
    print("\n\n> Loading the PyPi list...")
    with open(pypi_path, "r+") as f: packages = [p.strip() for p in f.readlines() if p.strip()]

    # Устанавливаем все нужные библиотеки:
    for package in packages:
        print(f"\n\n> Installing [{package}]:")
        os.system(f"\"{os.path.join(bin_dir, 'pip')}\" install {package}")
    else: print()
    print(f"{'─'*96}")

venv_generator("venv", "pypi.txt")
