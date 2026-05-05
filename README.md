![Header](img/image.png)

# Тестовое задание: Выгрузка из Google Docs в PostgreSQL

## Описание
Данный проект предназначен для автоматизации процесса выгрузки данных из Google Таблиц в базу данных PostgreSQL.

## Стек технологий
- **Python 3.10+**
- **Pandas**: для обработки данных.
- **SQLAlchemy**: для работы с базой данных.
- **Click**: для создания CLI интерфейса.
- **Google Sheets API**: для получения данных.
- **PostgreSQL**: выбрана в качестве основной БД.

## Почему PostgreSQL?
PostgreSQL выбрана, потому что она лучше подходит для проектов с растущим объемом данных. В отличие от SQLite, PostgreSQL хорошо работает при большой нагрузке, поддерживает много пользователей одновременно и эффективнее обрабатывает сложные запросы.

## Установка и запуск

1. **Клонирование репозитория:**
   ```bash
   git clone <url>
   cd giperTestTask
   ```

2. **Настройка окружения:**
   - Создайте виртуальное окружение:
     ```bash
     python -m venv venv
     ```
   - Активируйте его:
     - **Windows (PowerShell):** `.\venv\Scripts\activate`
     - **Linux/macOS:** `source venv/bin/activate`
   - Установите зависимости: 
     ```bash
     pip install -r requirements.txt
     ```
   - Создайте файл `.env` на основе `.env.example` и укажите параметры подключения к БД.
   - Положите файл `credentials.json` (OAuth 2.0 Client ID) в корневую директорию проекта.

3. **Запуск базы данных:**
   ```bash
   docker-compose up -d
   ```

4. **Запуск скрипта:**
   ```bash
   python main.py upload
   ```

5. **Проверка работоспособности:**
   ```bash
   docker exec -it test_task_postgres psql -U user -d test_db -c "SELECT * FROM тест;"
   ```

### Ошибки авторизации (403 Access Denied)
Если при входе через Google вы видите ошибку "Приложение не прошло проверку", это нормально для тестового режима.
Нужно:
1. В Google Cloud Console зайти в **OAuth consent screen**.
2. В разделе **Test users** нажать **+ ADD USERS** и добавить свою почту.
3. Либо перевести статус приложения в **Production** (кнопка "Publish App").

