# ДДС: веб-сервис учета движения денежных средств

Проект реализует тестовое задание из PDF: Django-приложение для создания, редактирования, удаления, просмотра и фильтрации записей ДДС, а также управления справочниками статусов, типов, категорий и подкатегорий.

## Возможности

- Главная страница с таблицей записей ДДС.
- Фильтры по периоду дат, статусу, типу, категории и подкатегории.
- Создание, редактирование и удаление записей.
- Управление справочниками: статусы, типы, категории, подкатегории.
- Логические зависимости:
  - категория относится к выбранному типу;
  - подкатегория относится к выбранной категории.
- Серверная валидация форм и API.
- Клиентская подгрузка зависимых списков категорий и подкатегорий.
- Django Admin и DRF API.

## Технологии

- Python 3.13
- Django 5.2
- Django REST Framework 3.16
- SQLite
- Server-rendered HTML, CSS, vanilla JavaScript

## Установка

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

## Настройка базы данных

```bash
.venv/bin/python manage.py migrate
```

Миграции создают начальные справочники:

- статусы: `Бизнес`, `Личное`, `Налог`;
- типы: `Пополнение`, `Списание`;
- категории: `Инфраструктура`, `Маркетинг`, `Продажи`;
- подкатегории: `VPS`, `Proxy`, `Farpost`, `Avito`, `Договоры`.

## Запуск

```bash
.venv/bin/python manage.py runserver
```

После запуска:

- интерфейс: `http://127.0.0.1:8000/`;
- API: `http://127.0.0.1:8000/api/`;
- админ-панель: `http://127.0.0.1:8000/admin/`.

Для входа в админ-панель создайте пользователя:

```bash
.venv/bin/python manage.py createsuperuser
```

## Проверка

```bash
.venv/bin/python manage.py test
.venv/bin/python manage.py check
.venv/bin/python manage.py makemigrations --check --dry-run
```

## Основные страницы

- `/` - список записей ДДС и фильтры.
- `/records/create/` - создание записи.
- `/dictionaries/` - управление справочниками.
- `/api/records/` - API записей ДДС.

## Docker-запуск

Контейнерная схема состоит из трех сервисов:

- `app` - Django + Gunicorn, без опубликованных портов, только внутренняя сеть.
- `frontend` - отдельный контейнер со статическими frontend/admin assets, без опубликованных портов, только внутренняя сеть.
- `web` - edge nginx, единственный сервис с опубликованным портом `8080`, проксирует приложение и статику.

Скопируйте пример окружения и задайте секрет:

```bash
cp .env.example .env
python3 - <<'PY'
from pathlib import Path
from secrets import token_urlsafe

path = Path(".env")
text = path.read_text()
text = text.replace("replace-this-with-a-long-random-secret", token_urlsafe(48))
path.write_text(text)
PY
```

Запуск:

```bash
docker compose up --build
```

После запуска приложение доступно на `http://127.0.0.1:8080/`.

Проверка контейнерной конфигурации:

```bash
.venv/bin/python scripts/check_container_security.py
docker compose config
```

## Docker security model

`compose.yaml` использует две сети:

- `backend` с `internal: true` - на ней находятся `app`, `frontend` и `web`; у `app` и `frontend` нет опубликованных портов и нет внешнего маршрута.
- `edge` - внешняя сеть только для `web`; только `web` принимает входящие подключения с хоста.

Дополнительные ограничения:

- production entrypoint использует Gunicorn, не Django `runserver`;
- `DJANGO_SECRET_KEY` обязателен при `DJANGO_DEBUG=0`;
- корневые файловые системы контейнеров read-only;
- все контейнеры используют `cap_drop: ALL` и `no-new-privileges`;
- nginx выставляет базовые security headers и CSP;
- SQLite хранится в именованном volume `sqlite_data`.

Для HTTPS production за TLS обычно отвечает внешний балансировщик или reverse proxy перед `web`. В таком окружении установите:

```env
DJANGO_COOKIE_SECURE=1
DJANGO_SECURE_SSL_REDIRECT=1
DJANGO_SECURE_HSTS_SECONDS=60
DJANGO_CSRF_TRUSTED_ORIGINS=https://your-domain.example
DJANGO_ALLOWED_HOSTS=your-domain.example
```
