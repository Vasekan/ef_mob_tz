# Backend

Backend-сервис на FastAPI + PostgreSQL для пользователей и статей с ролевой моделью доступа (user / moderator / admin).  
Авторизация реализована через JWT Bearer-токены.

---

## Стек

- FastAPI
- SQLAlchemy 
- Alembic 
- PostgreSQL

---

## Сущности и БД

### Таблица `users`
Хранит пользователей системы.

Поля:
- `id` (UUID, PK)
- `username` (string)
- `first_name` (string)
- `last_name` (string)
- `password` (string)
- `is_active` (bool)
- `role` (`user` | `moderator` | `admin`)


### Таблица `articles`
Хранит статьи пользователей.

Поля:
- `id` (UUID, PK)
- `user_id` (UUID, FK )
- `title` (string)
- `text` (text)
- `created_at` (datetime)


---

## Роли и доступ

### user
- может регистрироваться и входить
- может смотреть статьи
- может создавать статьи
- может редактировать только свои статьи
- может удалять только свои статьи
- может менять информацию о себе
- может деактивировать (удалить) свой аккаунт 

### moderator
- всё, что может user
- может редактировать любые статьи
- удалять статьи не может, кроме своих

### admin
- полный доступ ко всем операциям
- может обновлять пользователей по id (кроме admin-пользователя)
- может деактивировать пользователей по id (кроме admin-пользователя)
- может редактировать любые статьи
- может удалять любые статьи

---


## Ручки API

## Auth

`POST /auth/register`  
Регистрация нового пользователя

`POST /auth/login`  
Вход в систему

`GET /auth/me`  
Получение данных текущего пользователя

`PATCH /auth/me`  
Обновление данных текущего пользователя

`DELETE /auth/me`  
Деактивация текущего пользователя

## Articles

`POST /articles`  
Создание новой статьи

`GET /articles`  
Получение списка всех статей

`GET /articles/{article_id}`  
Получение статьи по ID

`PATCH /articles/{article_id}`  
Обновление статьи

`DELETE /articles/{article_id}`  
Удаление статьи

## Admin

`GET /admin/users`  
Получение списка всех пользователей

`PATCH /admin/users/{user_id}`  
Обновление пользователя

`DELETE /admin/users/{user_id}`  
Деактивация пользователя

---

## Запуск

Команда для запуска backend

```bash
docker compose up
```