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

- **База данных**: PostgreSQL 15
- **Big Data**: Hadoop 3.2.1 + Hive 2.3.2
- **Визуализация**: Apache Superset
- **Пакетный менеджер**: UV (быстрая альтернатива pip)
- **Анализ данных**: Python (pandas, numpy)
- **ML**: scikit-learn (Random Forest)
- **Графики**: matplotlib, seaborn
- **Оркестрация**: Docker Compose
- **Внешние источники**: погодные данные, праздники США

## 🚀 Быстрый старт

### Вариант 1: С Makefile (рекомендуется)

```bash
# 1. Установка зависимостей
make setup
source .venv/bin/activate

# 2. Запуск инфраструктуры
make start

# 3. Инициализация Superset (первый запуск)
make superset-init

# 4. Загрузка данных
make load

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

# 3. Запуск инфраструктуры
docker-compose up -d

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

| Сервис | URL | Логин |
|--------|-----|-------|
| Jupyter | http://localhost:8888 | - |
| Superset | http://localhost:8088 | admin / admin |
| Hadoop UI | http://localhost:9870 | - |
| PostgreSQL | localhost:5432 | admin / admin123 |
| Hive | localhost:10000 | - |

### Анализ данных

**Jupyter Notebooks:**
- `01_data_exploration.ipynb` - Анализ и проверка гипотез
- `02_ml_model.ipynb` - ML модель предсказания чаевых

**Apache Superset:**
1. Добавьте источник данных PostgreSQL
2. Создайте дашборды для визуализации гипотез

**Примечание**: Данные должны быть в папке `data/` (Parquet файлы с https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page)

## 📁 Структура проекта

```
bigdata/
├── data/                           # Данные (Parquet файлы)
│   └── yellow_tripdata_*.parquet
├── notebooks/                      # Jupyter notebooks
│   ├── 01_data_exploration.ipynb
│   └── 02_ml_model.ipynb
├── scripts/                        # Скрипты обработки
│   ├── download_data.py
│   └── load_to_postgres.py
├── sql/                           # SQL схемы
│   └── 01_create_tables.sql
├── docker-compose.yml              # PostgreSQL, Hadoop, Hive, Superset, Jupyter
├── Makefile                        # Автоматизация команд
├── requirements.txt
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

1. **Погодные данные**: синтетические данные на основе сезонности
2. **Праздники США**: официальный календарь федеральных праздников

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
1. Описание датасета и задачи (1 мин)
2. Технологический стек (1 мин)
3. Проверка 3 гипотез с визуализацией (2 мин)
4. ML модель и результаты (1 мин)

## 🔗 Полезные ссылки

- [NYC TLC Trip Data](https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page)
- [Parquet Format](https://parquet.apache.org/)
- [PostgreSQL Docs](https://www.postgresql.org/docs/)

