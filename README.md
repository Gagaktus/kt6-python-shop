# Учебный магазин · КТ6

Покупатель регистрируется, смотрит каталог и оформляет заказ. Модератор пополняет каталог, администратор назначает роли. Интерфейс для демонстрации — Swagger UI, который поставляется с FastAPI.

## Публичный сервер

<!-- public-api --> Публичный адрес пока не подтверждён. После успешного деплоя здесь появится прямая ссылка на Swagger UI.

## Локальный запуск

В VS Code откройте папку `kt-py` и встроенный терминал. Запустите Docker Desktop в режиме Linux-контейнеров и выполните команду из папки с `docker-compose.yml`.

```console
docker compose up --build
```

Откройте [Swagger UI](http://localhost:8000/docs) или [ReDoc](http://localhost:8000/redoc). Compose запускает API, PostgreSQL, Redis и отдельный процесс Celery. API применяет миграции Alembic перед запуском. Для остановки используйте `docker compose down`. Данные PostgreSQL сохраняются в томе.

## Просмотр данных в pgAdmin

При локальном запуске Compose откройте [pgAdmin](http://localhost:5050). Войдите с адресом `admin@example.com` и паролем `local-pgadmin`. В дереве **Servers** откройте **KT6 shop (Docker)**. Пароль локального PostgreSQL — `123`. После первого запуска его таблицы доступны в **Databases → appdb → Schemas → public → Tables**.

Чтобы показать связь магазина с базой, добавьте товар через Swagger, откройте Query Tool в pgAdmin для базы магазина и выполните запросы. Во втором результате появится тот же товар и его цена.

```sql
SELECT current_database(), current_user;
SELECT id, name, price FROM products ORDER BY id;
```

## Сценарий для защиты

1. В Swagger раскройте `POST /auth/register`, нажмите **Try it out**, затем **Execute**. Пример тела запроса приведён ниже. Ответ содержит ID пользователя и ID фоновой задачи.
2. Нажмите **Authorize** и укажите email в поле **username**, а пароль в поле **password**. Откройте `GET /profile`. После обработки задачи Celery в поле `welcome_message` появится приветствие. По ID из ответа регистрации можно проверить `GET /tasks/{task_id}`. Если очередь была недоступна, повторите отправку через `POST /tasks/welcome`.
3. Чтобы продемонстрировать роли, сначала вызовите `GET /admin/stats` с обычным аккаунтом. Сервер вернёт 403. Назначьте своему учебному аккаунту роль администратора командой ниже и повторите запрос. Роль считывается из базы при каждом запросе. На Railway ту же SQL-команду можно выполнить в подключении к PostgreSQL.
4. Добавьте товар через `POST /products` и посмотрите `GET /products`. Для демонстрации разделения прав зарегистрируйте второго пользователя и войдите под его именем.
5. Передайте ID созданного товара в `POST /orders`. Например, при ID 1 тело запроса будет `{"product_ids": [1]}`. Каждый товар в заказе представлен одной единицей. Сервер берёт цены из каталога и считает сумму. В `GET /orders` покупатель увидит свои заказы.

**Регистрация**

```json
{"name": "Анна", "email": "anna@example.com", "password": "classroom123"}
```

**Назначение первого администратора в локальной базе**

```console
docker compose exec db psql -U postgres -d appdb -c "UPDATE users SET role = 'admin' WHERE email = 'anna@example.com';"
```

**Пример товара**

```json
{"name": "Тетрадь", "price": "39.90", "description": "48 листов в клетку"}
```

## Что посмотреть в коде

| Тема | Реализация |
| --- | --- |
| Маршруты и схемы | Модули в `routes/` принимают HTTP-запросы. Функции в `services.py` регистрируют покупателей, добавляют товары и рассчитывают сумму заказа. В `schemas.py` описаны входные и выходные Pydantic-модели. |
| PostgreSQL и Alembic | В `models.py` пользователь связан со своими заказами отношением один-ко-многим. Товары и заказы связаны через таблицу `order_product`. Изменения схемы находятся в `alembic/versions/`. |
| JWT и роли | Пароль хешируется с помощью bcrypt. При входе выдаётся JWT на 30 минут. `dependencies.py` проверяет токен и роль. Настроены явные CORS origins и ограничение в пять запросов входа с одного IP за минуту. |
| Фоновая задача | После регистрации API отправляет ID пользователя в Redis. Обработчик в `celery_app.py` сохраняет приветствие в PostgreSQL. |
| Автоматические проверки | `tests/` проверяет API через HTTP. GitHub Actions запускает тесты при push и pull request. |

## Тесты без Docker

Из папки проекта в PowerShell выполните команды для Python 3.12.

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python -m pytest -q
```

Локальные тесты применяют миграции к временной SQLite и выполняют задачи Celery в текущем процессе. При каждом push GitHub Actions запускает Docker Compose, проверяет API на отдельной тестовой PostgreSQL и выполняет `tests/check_running_shop.py` против работающего магазина. Эта проверка регистрирует пользователя, получает JWT и ждёт приветствия от отдельного Celery-воркера.

## Деплой через GitHub Actions

Workflow **Deploy to Railway** запускается при push в `main` или вручную из вкладки **Actions**. Сначала он запускает тесты API и Celery в Docker Compose. Затем публикует проверенный коммит на Railway, получает или создаёт публичный домен API и проверяет снаружи `/health`, каталог товаров, схему OpenAPI и Swagger UI. После проверки workflow записывает прямую ссылку в начало README.

1. В Railway выберите окружение `production`. Сервис API использует Dockerfile из корня проекта. Задайте `DATABASE_URL=${{Postgres.DATABASE_URL}}`, `REDIS_URL=${{Redis.REDIS_URL}}` и постоянный случайный `SECRET_KEY`. Имена в ссылках должны совпадать с именами сервисов PostgreSQL и Redis в вашем проекте.
2. Для отдельного сервиса Celery укажите ту же базу и Redis, а в **Start Command** — `celery -A celery_app worker --loglevel=info --concurrency=1`.
3. В **Railway → Project Settings → Tokens** создайте project token для `production`. В GitHub откройте **Settings → Secrets and variables → Actions** и сохраните токен как repository secret `RAILWAY_TOKEN`. Во вкладке **Variables** укажите `RAILWAY_WORKER_SERVICE` с именем сервиса Celery. Для API по умолчанию используется `kt6-python-shop`; если сервис называется иначе, укажите `RAILWAY_API_SERVICE`.
4. Если сервисы уже привязаны к GitHub для автоматического деплоя Railway, отключите этот триггер при переходе на workflow, чтобы один push запускал одну публикацию.
