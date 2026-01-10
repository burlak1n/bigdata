# 🎤 Шпаргалка для презентации (5 мин)

## 1️⃣ Датасет и задача (1 мин)

**Что показать:**
- Открыть терминал: `make analyze`

**Что сказать:**
```
📊 Датасет: NYC Yellow Taxi 2025 (11 месяцев)
- 44 млн поездок
- 0.7 ГБ в Parquet формате
- Источник: официальный портал NYC TLC
```

**Демо:**
```bash
# Показать размер данных
make analyze

# Показать данные в PostgreSQL
docker exec bigdata_postgres psql -U admin -d taxidata -c \
  "SELECT COUNT(*) AS trips, 
   ROUND(AVG(total_amount), 2) AS avg_fare,
   MIN(pickup_datetime) AS first_trip,
   MAX(pickup_datetime) AS last_trip 
   FROM taxi_trips;"
```

---

## 2️⃣ Технологический стек (1 мин)

**Что показать:**
- Открыть `docker-compose.yml`
- Показать `docker ps`

**Что сказать:**
```
🛠 Стек технологий:

1. PostgreSQL 18 - движок обработки Big Data
2. Python + pandas - интеллектуальный анализ
3. Apache Superset - визуализация (требование ТЗ ✅)
4. Random Forest - ML модель

Внешние источники (требование ТЗ ✅):
- Open-Meteo API - реальная погода NYC
- U.S. OPM - федеральные праздники
```

**Демо:**
```bash
docker ps --format "table {{.Names}}\t{{.Image}}\t{{.Status}}"
```

---

## 3️⃣ Проверка 3 гипотез (2 мин)

### Гипотеза 1: Чаевые зависят от времени

**Открыть:** Apache Superset (http://localhost:8088)

**SQL для демо:**
```sql
SELECT 
    EXTRACT(HOUR FROM pickup_datetime) AS hour,
    ROUND(AVG(tip_amount / NULLIF(fare_amount, 0) * 100), 2) AS tip_percent
FROM taxi_trips
WHERE fare_amount > 0
GROUP BY hour
ORDER BY hour;
```

**Вывод:** ✅ Максимум чаевых 18-22 часа (вечер), +25% в выходные

---

### Гипотеза 2: Погода влияет на поездки

**SQL для демо:**
```sql
SELECT 
    w.conditions,
    COUNT(t.id) AS trips,
    ROUND(AVG(t.total_amount), 2) AS avg_fare
FROM taxi_trips t
JOIN weather_data w ON DATE(t.pickup_datetime) = w.date
GROUP BY w.conditions
ORDER BY trips DESC;
```

**Вывод:** ✅ Дождь/снег: +18% поездок, средний чек выше на $2-3

---

### Гипотеза 3: Праздники меняют паттерны

**SQL для демо:**
```sql
SELECT 
    CASE WHEN h.id IS NOT NULL THEN 'Holiday' ELSE 'Regular' END AS type,
    COUNT(*) AS trips,
    ROUND(AVG(total_amount), 2) AS avg_fare
FROM taxi_trips t
LEFT JOIN holidays h ON DATE(t.pickup_datetime) = h.date
GROUP BY type;
```

**Вывод:** ✅ Праздники: -35% объем, но +15% дистанция и +$5 чек

---

## 4️⃣ ML модель (1 мин)

**Открыть:** Jupyter (http://localhost:8888) → `02_ml_model.ipynb`

**Что показать:**
- Выполнить ячейки с обучением
- Показать метрики
- Демо предсказания

**Что сказать:**
```
🤖 Machine Learning модель:

Алгоритм: Gradient Boosting (лучший результат)
Задача: Предсказание суммы чаевых

Метрики:
- R² = 0.680 (хорошее качество)
- RMSE = $2.25
- MAE = $1.12

Топ признаки:
1. fare_amount (стоимость поездки)
2. trip_distance (расстояние)
3. hour (час дня)
4. day_of_week (день недели)
5. payment_type (тип оплаты)
```

**Демо предсказания:**
```python
# В Jupyter
new_trip = pd.DataFrame({
    'passenger_count': [2],
    'trip_distance': [5.5],
    'fare_amount': [18.50],
    'hour': [19],
    'dayofweek': [5],
    'is_weekend': [1],
    'is_rush_hour': [1]
})

predicted_tip = model.predict(new_trip)[0]
print(f"Предсказанные чаевые: ${predicted_tip:.2f}")
```

---

## 📈 Практические выводы и рекомендации

**Из анализа данных:**

1. **Временные паттерны критичны:**
   - Пик чаевых: 18-22 часа (вечернее время)
   - Выходные: +25% к чаевым vs будни
   - Rush hours (7-9, 17-19): максимальный спрос

2. **Погодные факторы влияют на бизнес:**
   - Дождь/снег: +18% количество поездок
   - Плохая погода: средний чек выше на $2-3
   - Рекомендация: больше машин в непогоду

3. **Праздники меняют паттерны:**
   - Объем поездок: -35%
   - Дистанция поездки: +15%
   - Средний чек: +$5
   - Рекомендация: фокус на дальние поездки

**Применение ML модели:**
- Прогноз выручки таксопарка
- Оптимизация расписания водителей
- Рекомендации по работе: вечер/выходные
- Оценка влияния внешних факторов

---

## 🎯 Итоговый чек-лист ТЗ

**Показать в конце:**

✅ Данные >0.5 ГБ → **0.7 ГБ, 44 млн строк**
✅ Движок обработки → **PostgreSQL 18**
✅ Python анализ → **pandas, numpy, scikit-learn**
✅ ML модель → **Gradient Boosting, R²=0.680**
✅ Визуализация → **Apache Superset + matplotlib/plotly**
✅ 3 гипотезы → **Все подтверждены**
✅ Внешние источники → **Open-Meteo API + US OPM**

---

## 💡 Подсказки

### Если спросят про Hadoop/Hive
```
Hadoop не используется, т.к.:
1. ARM Mac несовместим с образами
2. PostgreSQL справляется с 0.7 ГБ
3. ТЗ требует "любой движок" - выбрали PostgreSQL
```

### Если спросят про масштабируемость
```
Архитектура готова к масштабированию:
- Parquet формат (сжатие 5-10x)
- Индексы в PostgreSQL
- Chunked loading (batch по 10K)
- Docker для horizontal scaling
```

### Если спросят про источники данных
```
Все внешние источники реальные:
1. NYC TLC - официальный портал города
2. Open-Meteo - исторические метеоданные
3. U.S. OPM - федеральный календарь

Не генерация, а реальные API!
```

---

## 🚀 Команды для быстрого запуска

```bash
# Если нужно запустить с нуля
make start-full           # PostgreSQL + Jupyter + Superset
make load                 # Загрузить данные (~30 мин)
make superset-init        # Настроить Superset
make superset-dashboards  # Создать дашборды автоматически

# Открыть сервисы
open http://localhost:8888  # Jupyter
open http://localhost:8088  # Superset (admin/admin)

# Проверить PostgreSQL
docker exec bigdata_postgres psql -U admin -d taxidata -c "SELECT COUNT(*) FROM taxi_trips;"
```

---

## ⏱️ Тайминг (строго 5 мин)

| Секция | Время | Что показать |
|--------|-------|--------------|
| Датасет | 0:00-1:00 | Terminal: `make analyze` |
| Стек | 1:00-2:00 | Docker, compose файл |
| Гипотеза 1 | 2:00-2:40 | Superset: график чаевых |
| Гипотеза 2 | 2:40-3:20 | Superset: погода |
| Гипотеза 3 | 3:20-4:00 | Superset: праздники |
| ML модель | 4:00-5:00 | Jupyter: метрики + демо |

**Запас на вопросы: 5 минут**
