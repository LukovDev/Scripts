#
# debug.py - Отладка работы кода. Реализует логирование всех действий в коде.
#


# Импортируем:
import os
import sys
from colorama import Fore
from datetime import datetime


# Структура цветов для удобства:
class ForeColors:
    WT = Fore.LIGHTWHITE_EX
    LY = Fore.LIGHTYELLOW_EX
    YW = Fore.YELLOW
    MT = Fore.LIGHTMAGENTA_EX
    RD = Fore.RED
    CN = Fore.LIGHTCYAN_EX
    RT = Fore.RESET


# Класс отладки:
class Debug:
    log_list: list = []

    # Уровни логирования:
    class LogLevel:
        DEBUG:   int = 0
        WARNING: int = 1
        ERROR:   int = 2
        FATAL:   int = 3

    # Инициализируем вывод отладочных сообщений в консоль:
    @staticmethod
    def init() -> None:
        if sys.platform == "win32":
            os.system("cls")
        elif sys.platform == "darwin":
            print("\033c", end="")
        else: os.system("clear")

    # Получить текущее время:
    @staticmethod
    def get_time() -> str:
        now = datetime.now()
        return f"{now.strftime('%d.%m.%y %H:%M:%S')}.{now.microsecond//1000}"

    # Сообщение отладки:
    @staticmethod
    def log(message: str, by: str = "", loglvl: int = 0) -> None:
        c = ForeColors
        t = Debug.get_time()
        log_type = "LOG"
        by = f"{by}: " if by else ""

        text = f"[{t}][{log_type}]: {by}{message}"
        color_text = f"{c.WT}[{c.LY}{t}{c.WT}][{c.MT}{log_type}{c.WT}]: {c.CN}{by}{c.WT}{message}{c.RT}"

        Debug.log_list.append(text)
        if loglvl <= Debug.LogLevel.DEBUG: print(color_text)

    # Сообщение предупреждение:
    @staticmethod
    def warning(message: str, by: str = "", loglvl: int = 0) -> None:
        c = ForeColors
        t = Debug.get_time()
        log_type = "WARNING"
        by = f"{by}: " if by else ""

        text = f"[{t}][{log_type}]: {by}{message}"
        color_text = f"{c.WT}[{c.LY}{t}{c.WT}][{c.MT}{log_type}{c.WT}]: {c.CN}{by}{c.YW}{message}{c.RT}"

        Debug.log_list.append(text)
        if loglvl <= Debug.LogLevel.WARNING: print(color_text)

    # Сообщение об ошибке:
    @staticmethod
    def error(message: str, by: str = "", loglvl: int = 0) -> None:
        c = ForeColors
        t = Debug.get_time()
        log_type = "ERROR"
        by = f"{by}: " if by else ""

        text = f"[{t}][{log_type}]: {by}{message}"
        color_text = f"{c.WT}[{c.LY}{t}{c.WT}][{c.MT}{log_type}{c.WT}]: {c.CN}{by}{c.RD}{message}{c.RT}"

        Debug.log_list.append(text)
        if loglvl <= Debug.LogLevel.ERROR: print(color_text)

    # Сообщение о фатальной ошибке:
    @staticmethod
    def fatal(message: str, by: str = "", loglvl: int = 0) -> None:
        c = ForeColors
        t = Debug.get_time()
        log_type = "FATAL"
        by = f"{by}: " if by else ""

        text = f"[{t}][{log_type}]: {by}{message}"
        color_text = f"{c.RD}[{t}][{log_type}]: {by}{message}{c.RT}"

        Debug.log_list.append(text)
        if loglvl <= Debug.LogLevel.FATAL: print(color_text)

    # Сохранить логи:
    @staticmethod
    def save(path: str, file: str = None, numeration: bool = True) -> None:
        # Проверяем существует ли путь:
        fp = os.path.join(os.getcwd(), path)
        if not os.path.isdir(fp): return
        # Определяем имя и расширение файла:
        name = "debuglog" if file is None else os.path.splitext(file)[0]
        extension = ".log" if file is None else os.path.splitext(file)[1]
        # Определяем номер файла:
        try: n = max([int(f.split("-")[1].split(".")[0]) for f in os.listdir(fp) if f.startswith(name+"-")]+[-1])+1
        except ValueError: n = 0
        # Сохраняем файл:
        name = f"{name}-{1 if n == 0 else n}" if numeration else name
        with open(os.path.join(fp, f"{name}{extension}"), "w+") as f:
            for l in Debug.log_list: f.write(f"{l}\n")
