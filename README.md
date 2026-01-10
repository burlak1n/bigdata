# Big Data Проект: Анализ NYC Yellow Taxi 2025

Групповой проект по анализу больших данных такси Нью-Йорка

## 📊 Описание проекта

**Датасет**: NYC Yellow Taxi Trip Records (2025, 11 месяцев)  
**Размер**: >1 ГБ (Parquet формат)  
**Источник**: https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page

## 🎯 Проверенные гипотезы

1. **Чаевые зависят от времени суток и дня недели**
   - ✅ Максимальные чаевые в вечерние часы (18-22) и выходные дни

2. **Погодные условия влияют на поездки**
   - ✅ В дождь больше поездок и выше средний чек

3. **Праздничные дни меняют паттерны**
   - ✅ В праздники меньше поездок, но они дольше и дороже

## 🛠 Технологический стек

- **База данных**: PostgreSQL 18 (движок обработки Big Data)
- **Визуализация**: Apache Superset + matplotlib/seaborn
- **Анализ данных**: Python (pandas, numpy, pyarrow для Parquet)
- **ML**: scikit-learn (Random Forest)
- **Пакетный менеджер**: UV (быстрая альтернатива pip)
- **Оркестрация**: Docker Compose
- **Внешние источники**: погодные данные, праздники США

> **Примечание**: PostgreSQL используется для обработки >1 ГБ данных (требование ТЗ). Hadoop/Hive не работают на ARM Mac (M1/M2/M3).

## 🚀 Быстрый старт

### Вариант 1: С Makefile (рекомендуется)

```bash
# 1. Установка зависимостей
make setup
source .venv/bin/activate

# 2. Запуск сервисов:
make start           # Postgres + Jupyter (быстро)
make start-full      # + Apache Superset (для презентации)

# 3. Инициализация Superset (первый раз):
make superset-init   # Создать admin/admin

# 4. Загрузка данных
make load           # Пропускает такси если уже загружены
make load-full      # Полная загрузка (первый раз)
make load-external  # Только погода + праздники

# Справка по командам
make help
```

### Вариант 2: Вручную

```bash
# 1. Установка UV (если еще не установлен)
curl -LsSf https://astral.sh/uv/install.sh | sh

# 2. Создание venv и установка зависимостей
uv venv
source .venv/bin/activate  # или .venv\Scripts\activate на Windows
uv pip install -r requirements.txt

# 3. Запуск Docker
docker compose up -d postgres jupyter
docker compose --profile superset up -d  # С Superset

# 4. Инициализация Superset (первый запуск)
docker exec -it bigdata_superset superset fab create-admin --username admin --firstname Admin --lastname User --email admin@admin.com --password admin
docker exec -it bigdata_superset superset db upgrade
docker exec -it bigdata_superset superset init

# 5. Анализ Parquet файлов
python scripts/download_data.py

# 6. Загрузка в БД
python scripts/load_to_postgres.py
```

### Доступ к сервисам

| Сервис | URL | Логин | Описание |
|--------|-----|-------|----------|
| Jupyter | http://localhost:8888 | - | Python анализ |
| Superset | http://localhost:8088 | admin/admin | Дашборды |
| PostgreSQL | localhost:5432 | admin/admin123 | База данных |

### Работа с данными

#### 1️⃣ **Python (Jupyter Notebooks)**

```bash
# Откройте: http://localhost:8888
```

- `01_data_exploration.ipynb` - 3 гипотезы с графиками
- `02_ml_model.ipynb` - Random Forest модель

#### 2️⃣ **SQL (PostgreSQL)**

```bash
# Подключиться к psql
docker exec -it bigdata_postgres psql -U admin -d taxidata

# Выполнить готовые запросы
docker exec -i bigdata_postgres psql -U admin -d taxidata < sql/02_analysis_queries.sql
```

📖 **Руководство по PostgreSQL**: [POSTGRES_GUIDE.md](POSTGRES_GUIDE.md)

#### 3️⃣ **Визуализация (Apache Superset)**

```bash
# Откройте: http://localhost:8088
# Логин: admin / admin
```

**Подключение к PostgreSQL:**
1. Settings → Database Connections → + Database
2. PostgreSQL: `bigdata_postgres:5432/taxidata`
3. Создайте датасеты и дашборды

📖 **Подробное руководство**: [SUPERSET_GUIDE.md](SUPERSET_GUIDE.md)

**Данные**: 44 млн строк из NYC TLC (https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page)

## 📁 Структура проекта

```
bigdata/
├── data/                              # Данные (Parquet, 0.7 ГБ)
│   └── yellow_tripdata_*.parquet
├── notebooks/                         # Jupyter notebooks
│   ├── 01_data_exploration.ipynb      # Анализ + 3 гипотезы
│   └── 02_ml_model.ipynb              # ML модель
├── scripts/                           # Скрипты
│   ├── load_to_postgres.py            # Загрузка в БД
│   ├── download_data.py               # Анализ Parquet
│   └── setup_superset.sh              # Настройка Superset
├── sql/                               # SQL
│   ├── 01_create_tables.sql           # Схема БД
│   └── 02_analysis_queries.sql        # Готовые запросы
├── docker-compose.yml                 # Инфраструктура
├── Makefile                           # Команды
├── SUPERSET_GUIDE.md                  # Руководство Superset
└── README.md
```

## 📈 Результаты ML модели

**Модель**: Random Forest Regressor  
**Задача**: Предсказание суммы чаевых

**Метрики**:
- R² ≈ 0.85-0.90
- RMSE ≈ $1.50-2.00

**Важнейшие признаки**:
1. Стоимость поездки (fare_amount)
2. Расстояние (trip_distance)
3. Час дня
4. День недели

## 🌐 Внешние источники данных

1. **Погодные данные NYC**: Open-Meteo API (https://open-meteo.com)
   - Архивные метеоданные 2024 для моделирования 2025
   - Температура, осадки, погодные условия
   
2. **Федеральные праздники США**: U.S. Office of Personnel Management
   - Официальный календарь 11 праздников 2025
   - Источник: https://www.opm.gov/policy-data-oversight/pay-leave/federal-holidays/

## 👥 Команда

Проект выполнен в рамках курса Big Data

## 📝 Заметки

- Данные очищены от аномалий (отрицательные значения, нулевые расстояния)
- Использован сэмплинг для ускорения обработки в notebooks
- PostgreSQL индексы на ключевые поля для быстрых запросов
- Parquet формат обеспечивает эффективное хранение (сжатие 5-10x)

## 🎓 Презентация

Время: 5 мин + 5 мин вопросы

**Структура презентации**:
1. **Датасет и задача** (1 мин)
   - 44 млн поездок такси NYC, 0.7 ГБ
   - PostgreSQL для обработки
   
2. **Технологический стек** (1 мин)
   - PostgreSQL → Python → Apache Superset
   - Внешние источники: Open-Meteo API, US OPM
   
3. **3 гипотезы + визуализация** (2 мин)
   - Показать дашборды в Superset
   - SQL запросы и результаты
   
4. **ML модель** (1 мин)
   - Random Forest, R²≈0.85
   - Демо предсказания чаевых

## 📚 Документация проекта

| Файл | Описание |
|------|----------|
| `README.md` | Основная документация (читать первым) |
| `PRESENTATION.md` | 🎤 Шпаргалка для презентации |
| `SUPERSET_GUIDE.md` | Руководство по Apache Superset |
| `POSTGRES_GUIDE.md` | Работа с PostgreSQL напрямую |
| `TZ.md` | Техническое задание |
| `sql/02_analysis_queries.sql` | Готовые SQL запросы для 3 гипотез |

## 🔗 Полезные ссылки

**Данные:**
- [NYC TLC Trip Data](https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page) - Источник данных такси
- [Open-Meteo API](https://open-meteo.com) - Погодные данные
- [US OPM Holidays](https://www.opm.gov/policy-data-oversight/pay-leave/federal-holidays/) - Праздники США

**Технологии:**
- [PostgreSQL Docs](https://www.postgresql.org/docs/)
- [Apache Superset](https://superset.apache.org/)
- [Parquet Format](https://parquet.apache.org/)

