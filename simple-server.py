#
# server.py - Основной файл программы работающей на сервере. Запускает сам сервис.
#
# Запуск:
# pip install uvicorn fastapi
#
# Для теста и во время разработки:
# uvicorn server:service --host 127.0.0.1 --port 8000 --reload
#
# Для полноценного запуска:
# uvicorn server:service --host 127.0.0.1 --port 8000 --workers 9
#


# Импортируем:
from fastapi import FastAPI, Request, Response
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware

service = FastAPI()

# Разрешаем CORS:
service.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@service.post("/")
async def index(request: Request) -> Response:
    data = await request.json()
    print("Получены данные:", data)
    return JSONResponse(data, 200)
