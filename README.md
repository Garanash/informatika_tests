# Система тестирования по информатике (ОГЭ/ЕГЭ)

Веб-приложение для создания и прохождения тестов по информатике в формате ОГЭ и ЕГЭ.

## Структура проекта

- `backend/` - Backend на FastAPI (Python)
- `frontend/` - Frontend на React + TypeScript

## Установка и запуск

### Требования

- Python 3.9+
- Node.js 18+
- PostgreSQL 12+

### Backend

1. Установите PostgreSQL и создайте базу данных:
```sql
CREATE DATABASE informatika_tests;
```

2. Перейдите в директорию backend:
```bash
cd backend
```

3. Создайте виртуальное окружение:
```bash
python -m venv venv
source venv/bin/activate  # для Linux/Mac
# или
venv\Scripts\activate  # для Windows
```

4. Установите зависимости:
```bash
pip install -r requirements.txt
```

5. Создайте файл `.env`:
```bash
DATABASE_URL=postgresql://user:password@localhost:5432/informatika_tests
SECRET_KEY=your-secret-key-here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
UPLOAD_DIR=uploads
CORS_ORIGINS=["http://localhost:3000","http://localhost:5173","http://localhost:3001"]
```

6. **ВАЖНО: Выполните парсинг задач один раз:**
```bash
python parse_tasks.py
```
Этот скрипт загрузит все задачи с сайта kpolyakov.spb.ru в базу данных.

7. Запустите сервер:
```bash
uvicorn main:app --reload --port 8000
```

### Frontend

1. Перейдите в директорию frontend:
```bash
cd frontend
```

2. Установите зависимости:
```bash
npm install
```

3. Запустите dev-сервер:
```bash
npm run dev
```

Приложение будет доступно по адресу `http://localhost:3000`

## Функциональность

### Админ-панель (`/admin`)

- **Управление задачами**: добавление, редактирование, удаление задач (задачи уже загружены через скрипт парсинга)
- **Создание вариантов**: составление вариантов тестов из существующих задач
- **Просмотр результатов**: просмотр всех попыток прохождения тестов учениками

### Интерфейс для учеников (`/test/:shareLink`)

- Прохождение теста по уникальной ссылке
- Ввод ответов на задачи
- Автоматическая проверка результатов
- Отображение результатов с цветовой индикацией (зеленый - правильно, красный - неправильно)

## API Endpoints

### Задачи
- `GET /api/v1/tasks` - список задач
- `GET /api/v1/tasks/{id}` - получить задачу
- `POST /api/v1/tasks` - создать задачу
- `PUT /api/v1/tasks/{id}` - обновить задачу
- `DELETE /api/v1/tasks/{id}` - удалить задачу
- `GET /api/v1/tasks/topics/list` - список тем

### Варианты тестов
- `GET /api/v1/test-variants` - список вариантов
- `GET /api/v1/test-variants/{id}` - получить вариант
- `GET /api/v1/test-variants/share/{shareLink}` - получить вариант по ссылке (публичный)
- `POST /api/v1/test-variants` - создать вариант
- `PUT /api/v1/test-variants/{id}` - обновить вариант
- `DELETE /api/v1/test-variants/{id}` - удалить вариант

### Попытки прохождения
- `POST /api/v1/test-attempts/submit/{shareLink}` - отправить ответы на тест
- `GET /api/v1/test-attempts/variant/{variantId}` - получить попытки по варианту
- `GET /api/v1/test-attempts/attempt/{attemptId}/details` - детали попытки

### Парсер
- `POST /api/v1/parser/parse` - парсить задачи с сайта
- `GET /api/v1/parser/topics` - получить доступные темы

## База данных

Проект использует PostgreSQL. Модели данных:

- **Task** - задачи
- **TestVariant** - варианты тестов
- **TestVariantTask** - связь задач с вариантами
- **TestAttempt** - попытки прохождения тестов
- **TestAnswer** - ответы учеников

## Особенности

- Поддержка изображений в задачах
- Автоматическое скачивание и сохранение изображений при парсинге
- Уникальные ссылки для каждого варианта теста
- Детальная статистика по результатам
- Цветовая индикация правильных/неправильных ответов

