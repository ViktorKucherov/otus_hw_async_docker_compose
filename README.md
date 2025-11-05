# Проект: Flask приложение с PostgreSQL и Docker

## Описание

Веб-приложение для управления пользователями и постами с REST API и Swagger документацией.

## Структура проекта

- `app.py` - Flask приложение с REST API
- `flask_models.py` - модели SQLAlchemy для Flask
- `models.py` - асинхронные модели для оригинального задания
- `main.py` - асинхронный скрипт для загрузки данных из API
- `jsonplaceholder_requests.py` - функции для работы с JSONPlaceholder API
- `docker-compose.yml` - конфигурация Docker Compose
- `Dockerfile` - образ для Flask приложения
- `nginx.conf` - конфигурация Nginx
- `templates/` - HTML шаблоны
- `tests/` - тесты

## Требования

- Docker и Docker Compose
- Python 3.11+ (для локальной разработки)

## Быстрый старт

### Запуск через Docker Compose

```bash
docker-compose up -d
```

Приложение будет доступно по адресам:
- http://localhost - веб-интерфейс (через Nginx)
- http://localhost/swagger/ - Swagger документация API
- http://localhost:5000 - прямое подключение к Flask (без Nginx)

### Остановка

```bash
docker-compose down
```

### Остановка с удалением данных

```bash
docker-compose down -v
```

## Структура сервисов Docker Compose

1. **postgres** - PostgreSQL база данных
   - Порт: 5432
   - Пользователь: postgres
   - Пароль: postgres
   - База данных: postgres

2. **app** - Flask приложение
   - Запускается через Gunicorn (4 воркера)
   - Порт: 5000
   - Production-ready конфигурация

3. **nginx** - Reverse proxy
   - Порт: 80
   - Проксирует запросы к Flask приложению

4. **tests** - Контейнер для тестов
   - Запуск: `docker-compose --profile testing up tests`

## API Endpoints

### Пользователи

- `GET /api/users` - получить список пользователей
- `POST /api/users` - создать пользователя
- `GET /api/users/{id}` - получить пользователя по ID

### Посты

- `GET /api/posts` - получить список постов
- `POST /api/posts` - создать пост
- `GET /api/posts/{id}` - получить пост по ID

## Веб-интерфейс

- `/` - главная страница со списком всех пользователей и постов
- `/create_user` - форма для создания пользователя
- `/create_post` - форма для создания поста

## Переменные окружения

Можно создать файл `.env` в корне проекта:

```
DB_HOST=postgres
DB_PORT=5432
DB_USER=postgres
DB_PASSWORD=postgres
DB_NAME=postgres
SQLALCHEMY_PG_CONN_URI=postgresql://postgres:postgres@postgres:5432/postgres
```

## Логи

Просмотр логов сервисов:

```bash
docker-compose logs -f app
docker-compose logs -f postgres
docker-compose logs -f nginx
```

## Разработка

### Локальный запуск (без Docker)

1. Установите зависимости:
```bash
pip install -r requirements.txt
```

2. Настройте переменные окружения или используйте `.env` файл

3. Запустите Flask:
```bash
python app.py
```

Или через Gunicorn:
```bash
gunicorn --bind 0.0.0.0:5000 --workers 4 app:app
```

### Запуск тестов

```bash
docker-compose --profile testing up tests
```

Или локально:
```bash
pytest tests/ -v
```

## Production настройки

- Gunicorn с 4 воркерами
- Nginx как reverse proxy
- Connection pooling для PostgreSQL
- Health checks для БД
- Retry логика при инициализации БД

## Оригинальное задание

Проект включает решение оригинального задания по асинхронной работе с сетью и БД:
- Модуль `jsonplaceholder_requests.py` для работы с API
- Модуль `models.py` с асинхронными моделями
- Модуль `main.py` для загрузки данных из API в БД

Запуск оригинального скрипта:
```bash
python main.py
```
