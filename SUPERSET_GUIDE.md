# 📊 Руководство по Apache Superset

## Быстрый старт

### 1. Запуск Superset

```bash
make start-full            # Запустить с Superset
make superset-init         # Настроить (первый раз)
make superset-dashboards   # Автоматически создать дашборды
```

### 2. Вход в систему

- URL: http://localhost:8088
- Логин: `admin`
- Пароль: `admin`

## 🚀 Создание дашбордов

### Способ 1: Автоматически (экспериментально)

```bash
make superset-dashboards
```

Скрипт попытается создать:
- Подключение к PostgreSQL
- Datasets (таблицы)
- Базовые таблицы с данными

### Способ 2: Вручную через UI (рекомендуется)

**Шаги для создания дашборда:**

1. **Откройте Superset**: http://localhost:8088
2. **Зайдите в SQL Lab** → Напишите запрос → **Save** → Create Chart
3. **Повторите для всех графиков**
4. **Dashboards → + Dashboard** → Перетащите графики

**Готовые SQL запросы** см. ниже ⬇️

---

## Подключение к PostgreSQL (ручное)

### Способ 1: Через UI (рекомендуется)

1. **Settings → Database Connections → + Database**

2. **Выберите PostgreSQL**

3. **Заполните данные:**
   ```
   Host: bigdata_postgres
   Port: 5432
   Database name: taxidata
   Username: admin
   Password: admin123
   ```

4. **Test Connection → Connect**

### Способ 2: SQLAlchemy URI

```
postgresql://admin:admin123@bigdata_postgres:5432/taxidata
```

## Создание Datasets

### 1. Добавьте таблицы

**Data → Datasets → + Dataset**

Создайте 3 датасета:
- `taxi_trips` (основные данные)
- `weather_data` (погода)
- `holidays` (праздники)

### 2. Настройте поля

Для `taxi_trips`:
- **Temporal Column**: `pickup_datetime`
- **Metrics**: создайте метрики
  - `COUNT(*)` → trips_count
  - `AVG(tip_amount)` → avg_tip
  - `AVG(total_amount)` → avg_total

## Готовые SQL для анализа

### Гипотеза 1: Чаевые по часам

```sql
SELECT 
    EXTRACT(HOUR FROM pickup_datetime) AS hour,
    AVG(tip_amount / NULLIF(fare_amount, 0) * 100) AS avg_tip_percent
FROM taxi_trips
WHERE fare_amount > 0
GROUP BY hour
ORDER BY hour;
```

**График**: Line Chart
- X-axis: hour
- Y-axis: avg_tip_percent

### Гипотеза 2: Погода vs Поездки

```sql
SELECT 
    w.conditions,
    COUNT(t.id) AS trips_count,
    AVG(t.total_amount) AS avg_total
FROM taxi_trips t
JOIN weather_data w ON DATE(t.pickup_datetime) = w.date
GROUP BY w.conditions;
```

**График**: Bar Chart
- X-axis: conditions
- Y-axis: trips_count

### Гипотеза 3: Праздники vs Обычные дни

```sql
SELECT 
    CASE 
        WHEN h.id IS NOT NULL THEN 'Holiday'
        ELSE 'Regular Day'
    END AS day_type,
    COUNT(t.id) AS trips_count,
    AVG(t.total_amount) AS avg_total
FROM taxi_trips t
LEFT JOIN holidays h ON DATE(t.pickup_datetime) = h.date
GROUP BY day_type;
```

**График**: Big Number with Trend

## Создание Dashboard

### 1. Charts → + Chart

**Выберите тип графика:**
- Line Chart (временные ряды)
- Bar Chart (сравнения)
- Heatmap (час × день)
- Big Number (ключевые метрики)
- Table (детальные данные)

### 2. Dashboards → + Dashboard

**Добавьте графики:**
- Перетащите созданные Charts
- Настройте фильтры
- Добавьте текстовые блоки

### 3. Рекомендуемая структура

```
📊 NYC Taxi Analysis Dashboard
├── 📈 Гипотеза 1: Чаевые
│   ├── Line: % чаевых по часам
│   ├── Bar: Чаевые по дням недели
│   └── Heatmap: Час × День
│
├── 🌦️ Гипотеза 2: Погода
│   ├── Bar: Поездки по погоде
│   └── Line: Температура vs Поездки
│
├── 🎉 Гипотеза 3: Праздники
│   ├── Big Number: Поездок в праздники
│   └── Table: Статистика по праздникам
│
└── 📊 Общая статистика
    ├── Big Number: Всего поездок
    ├── Big Number: Средний чек
    └── Pie: Типы оплаты
```

## SQL Запросы из файла

Готовые запросы для анализа в:
```
sql/02_analysis_queries.sql
```

Можно выполнить:
1. **Через Superset**: SQL Lab → Run Query
2. **Через psql**:
   ```bash
   docker exec -it bigdata_postgres psql -U admin -d taxidata -f /docker-entrypoint-initdb.d/02_analysis_queries.sql
   ```

## Экспорт и Шаринг

### Экспорт Dashboard

**Dashboards → ... → Export**

Формат: ZIP файл с конфигурацией

### Публичный доступ

```bash
# В настройках Dashboard
Edit → Advanced → Public
```

## Troubleshooting

### Ошибка подключения к БД

```bash
# Проверьте, что PostgreSQL запущен
docker ps | grep postgres

# Проверьте подключение
docker exec bigdata_superset psql -h bigdata_postgres -U admin -d taxidata
```

### Superset не видит таблицы

```sql
-- Обновите схему в SQL Lab
REFRESH SCHEMA;
```

### Медленные запросы

- Добавьте индексы (уже есть в `01_create_tables.sql`)
- Используйте LIMIT в тестовых запросах
- Включите кэширование в Superset

## Полезные ссылки

- [Superset Docs](https://superset.apache.org/docs/intro)
- [Visualization Types](https://superset.apache.org/docs/configuration/visualization-types)
- [SQL Lab Guide](https://superset.apache.org/docs/using-superset/sql-lab)
