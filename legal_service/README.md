# LegalService - Юридический сервис с чатом

Ламповый и плавный юридический сервис с возможностью переписываться с другими пользователями в реальном времени.

## Технологии

- **Backend**: Django 6.1
- **WebSocket**: Django Channels + Daphne
- **Frontend**: jQuery, CSS3 с плавными анимациями
- **База данных**: SQLite (для продакшена можно PostgreSQL)
- **Channel Layer**: Redis (channels_redis)

## Функционал

- ✅ Регистрация и авторизация пользователей
- ✅ Личный кабинет пользователя и юриста
- ✅ Каталог юридических услуг
- ✅ Создание заявок на консультацию
- ✅ **Чат в реальном времени** между клиентом и юристом (WebSocket)
- ✅ Индикатор набора текста в чате
- ✅ Плавный и современный UI с анимациями
- ✅ Адаптивный дизайн

## Установка

### 1. Установка зависимостей

```bash
pip install django daphne channels channels_redis
```

### 2. Запуск Redis (обязательно для работы WebSocket)

```bash
# Docker
docker run -d -p 6379:6379 redis:latest

# Или локально
redis-server
```

### 3. Миграции

```bash
cd legal_service
python manage.py migrate
```

### 4. Создание суперпользователя

```bash
python manage.py createsuperuser
```

### 5. Запуск сервера

```bash
# Для разработки (HTTP)
python manage.py runserver 0.0.0.0:8000

# Для production с WebSocket (нужен Redis!)
daphne -b 0.0.0.0 -p 8000 config.asgi:application
```

## Доступ

- Главная страница: http://localhost:8000/
- Админка: http://localhost:8000/admin/
- Логин: admin / admin123

## Структура проекта

```
legal_service/
├── config/                 # Настройки проекта
│   ├── settings.py        # Настройки Django
│   ├── urls.py            # URL маршруты
│   └── asgi.py            # ASGI конфигурация для WebSocket
├── core/                   # Основное приложение
│   ├── models.py          # Модели (ChatRoom, Message, LegalService, Consultation)
│   ├── views.py           # Представления
│   ├── websocket.py       # WebSocket consumer для чата
│   ├── admin.py           # Админка
│   └── templates/core/    # HTML шаблоны
│       ├── base.html      # Базовый шаблон
│       ├── home.html      # Главная страница
│       ├── dashboard.html # Личный кабинет
│       ├── chat.html      # Чат
│       ├── login.html     # Вход
│       └── register.html  # Регистрация
└── manage.py
```

## Как работает чат

1. Пользователь создаёт заявку на консультацию
2. Автоматически создаётся комната чата с юристом
3. Оба пользователя могут общаться в реальном времени через WebSocket
4. Сообщения сохраняются в базе данных
5. Есть индикатор "печатает..."

## Особенности UI

- Плавные градиенты и тени
- Анимации при наведении и появлении элементов
- Современная типографика (Montserrat)
- Мягкая цветовая палитра
- Адаптивность под мобильные устройства

## Лицензия

MIT
