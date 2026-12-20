import os
import hashlib
from concurrent.futures import ProcessPoolExecutor, as_completed

# ================= НАСТРОЙКА ПУТЕЙ =================
SOURCE_DIR = r"D:\\"
DEST_DIR = r"S:\\"
LOG_FILE = os.path.expanduser(r"~\\Desktop\\corrupted_files_py.txt")
MAX_WORKERS = None  # None — автоматически выберет количество ядер процессора
IGNORED_ROOT_DIRS = {"Games"}
# ===================================================

def calculate_sha256(file_path):
    """Быстрое поблочное чтение файла для расчета SHA256 (буфер 1 МБ)"""
    sha256 = hashlib.sha256()
    try:
        with open(file_path, 'rb') as f:
            while chunk := f.read(1048576):  
                sha256.update(chunk)
        return sha256.hexdigest()
    except Exception:
        return None

def check_single_file(src_file_path, source_dir, dest_dir):
    """Проверка одного файла: существование, размер, хэш"""
    rel_path = os.path.relpath(src_file_path, source_dir)
    dst_file_path = os.path.join(dest_dir, rel_path)
    
    # 1. Проверка существования
    if not os.path.exists(dst_file_path):
        return "MISSING", dst_file_path
        
    # 2. Быстрая проверка по размеру
    try:
        src_size = os.path.getsize(src_file_path)
        dst_size = os.path.getsize(dst_file_path)
        if src_size != dst_size:
            return "CORRUPTED_SIZE", dst_file_path
    except Exception:
        return "ACCESS_ERROR", src_file_path

    # 3. Побитовая проверка SHA256
    src_hash = calculate_sha256(src_file_path)
    dst_hash = calculate_sha256(dst_file_path)
    
    if src_hash is None or dst_hash is None:
        return "ACCESS_ERROR", src_file_path
        
    if src_hash != dst_hash:
        return "CORRUPTED_HASH", dst_file_path
        
    return "OK", dst_file_path

def main():
    print("Сканирование директорий и сбор размеров файлов. Пожалуйста, подождите...")
    files_with_sizes = []
    total_folders = 0

    for root, dirs, files in os.walk(SOURCE_DIR):
        if os.path.abspath(root) == os.path.abspath(SOURCE_DIR):
            dirs[:] = [d for d in dirs if d not in IGNORED_ROOT_DIRS]

        total_folders += len(dirs)
        for file in files:
            full_path = os.path.join(root, file)
            try:
                # Получаем размер сразу при сканировании для последующей сортировки
                size = os.path.getsize(full_path)
                files_with_sizes.append((size, full_path))
            except Exception:
                # Если нет доступа к файлу уже на этапе сканирования, запишем с нулевым размером
                files_with_sizes.append((0, full_path))

    # Сортируем список: от самых маленьких (0 байт) до самых больших
    print("Сортировка файлов по размеру...")
    files_with_sizes.sort(key=lambda x: x[0])
    
    # Вытаскиваем отсортированные пути
    all_source_files = [path for size, path in files_with_sizes]
    total_files = len(all_source_files)
    
    print(f"Найдено папок: {total_folders}")
    print(f"Найдено файлов для проверки: {total_files}")
    
    worker_count = MAX_WORKERS if MAX_WORKERS else os.cpu_count()
    print(f"Запуск проверки в {worker_count} процессов (сначала мелкие файлы)...\n")

    missing_files = []
    corrupted_files = []
    access_errors = []
    ok_count = 0
    checked_count = 0

    with ProcessPoolExecutor(max_workers=MAX_WORKERS) as executor:
        # Передаем отсортированные файлы в пул процессов
        futures = {
            executor.submit(check_single_file, path, SOURCE_DIR, DEST_DIR): path 
            for path in all_source_files
        }
        
        # as_completed возвращает результаты по мере их готовности. 
        # Так как мелкие файлы обработаются мгновенно, они первыми появятся в прогресс-баре.
        for future in as_completed(futures):
            status, path = future.result()
            checked_count += 1
            
            percent = (checked_count / total_files) * 100
            print(f"\rПрогресс: [{checked_count}/{total_files}] {percent:.1f}%", end="", flush=True)
            
            if status == "OK":
                ok_count += 1
            elif status == "MISSING":
                missing_files.append(f"[ОТСУТСТВУЕТ] {path}")
            elif status == "CORRUPTED_SIZE":
                corrupted_files.append(f"[ПОВРЕЖДЕН РАЗМЕР] {path}")
            elif status == "CORRUPTED_HASH":
                corrupted_files.append(f"[ПОВРЕЖДЕН ХЭШ] {path}")
            elif status == "ACCESS_ERROR":
                access_errors.append(f"[ОШИБКА ДОСТУПА] {path}")

    print("\n\n=== ПРОВЕРКА ЗАВЕРШЕНА ===")
    print(f"Успешно совпадают (OK): {ok_count}")
    print(f"Поврежденных файлов: {len(corrupted_files)}")
    print(f"Отсутствующих файлов: {len(missing_files)}")
    if access_errors:
        print(f"Ошибок доступа: {len(access_errors)}")

    all_problems = corrupted_files + missing_files + access_errors
    if all_problems:
        with open(LOG_FILE, "w", encoding="utf-8") as log:
            log.write("\n".join(all_problems))
        print(f"\nСписок проблемных файлов сохранен на Рабочий стол: {LOG_FILE}")
    else:
        print("\nОтлично! Все файлы скопировались на 100% корректно.")

if __name__ == "__main__":
    main()
