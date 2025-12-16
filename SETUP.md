# Инструкция по настройке

## Требования

- Python 3.9+
- Node.js 18+
- PostgreSQL 12+

## Настройка базы данных

1. Установите PostgreSQL и создайте базу данных:
```sql
CREATE DATABASE informatika_tests;
```

2. Создайте пользователя (опционально):
```sql
CREATE USER testuser WITH PASSWORD 'testpass';
GRANT ALL PRIVILEGES ON DATABASE informatika_tests TO testuser;
```

3. Обновите `DATABASE_URL` в файле `backend/.env`:
```
DATABASE_URL=postgresql://testuser:testpass@localhost:5432/informatika_tests
```

## Настройка Backend

1. Перейдите в директорию backend:
```bash
cd backend
```

2. Создайте виртуальное окружение:
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# или
venv\Scripts\activate  # Windows
```

3. Установите зависимости:
```bash
pip install -r requirements.txt
```

4. Создайте файл `.env`:
```bash
cp .env.example .env
# Отредактируйте .env и укажите правильный DATABASE_URL
```

5. Запустите сервер:
```bash
uvicorn main:app --reload --port 8000
```

Или используйте скрипт:
```bash
./run.sh
```

## Настройка Frontend

1. Перейдите в директорию frontend:
```bash
cd frontend
```

2. Установите зависимости:
```bash
npm install
```

3. (Опционально) Создайте файл `.env`:
```bash
cp .env.example .env
# Отредактируйте .env если нужно изменить URL API
```

4. Запустите dev-сервер:
```bash
npm run dev
```

Приложение будет доступно по адресу `http://localhost:3000`

## Использование

1. Откройте админ-панель: `http://localhost:3000/admin`

2. Для парсинга задач:
   - Перейдите на вкладку "Задачи"
   - Нажмите "Парсить с сайта"
   - Выберите тип экзамена и тему
   - Нажмите "Начать парсинг"

3. Для создания варианта теста:
   - Перейдите на вкладку "Варианты"
   - Нажмите "Создать вариант"
   - Заполните форму и выберите задачи
   - Скопируйте ссылку для учеников

4. Для прохождения теста:
   - Откройте ссылку вида: `http://localhost:3000/test/{shareLink}`
   - Заполните ответы
   - Нажмите "Проверить"

5. Для просмотра результатов:
   - В админ-панели перейдите на вкладку "Результаты"
   - Выберите вариант теста
   - Просмотрите все попытки и детали

## Примечания

- Изображения из задач автоматически скачиваются и сохраняются в папке `backend/uploads/`
- Убедитесь, что папка `uploads` существует и доступна для записи
- При первом запуске таблицы базы данных создаются автоматически

