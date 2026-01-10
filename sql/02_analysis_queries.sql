-- SQL Анализ данных NYC Yellow Taxi
-- Можно выполнять напрямую в PostgreSQL или использовать в Superset

-- ============================================
-- ГИПОТЕЗА 1: Чаевые зависят от времени суток и дня недели
-- ============================================

-- Средний % чаевых по часам
SELECT 
    EXTRACT(HOUR FROM pickup_datetime) AS hour,
    AVG(tip_amount / NULLIF(fare_amount, 0) * 100) AS avg_tip_percent,
    COUNT(*) AS trips_count
FROM taxi_trips
WHERE fare_amount > 0 AND tip_amount >= 0
GROUP BY hour
ORDER BY hour;

-- Средний % чаевых по дням недели (0=Воскресенье)
SELECT 
    EXTRACT(DOW FROM pickup_datetime) AS day_of_week,
    TO_CHAR(pickup_datetime, 'Day') AS day_name,
    AVG(tip_amount / NULLIF(fare_amount, 0) * 100) AS avg_tip_percent,
    AVG(tip_amount) AS avg_tip_amount,
    COUNT(*) AS trips_count
FROM taxi_trips
WHERE fare_amount > 0 AND tip_amount >= 0
GROUP BY day_of_week, day_name
ORDER BY day_of_week;

-- Тепловая карта: час × день недели
SELECT 
    EXTRACT(HOUR FROM pickup_datetime) AS hour,
    EXTRACT(DOW FROM pickup_datetime) AS day_of_week,
    AVG(tip_amount / NULLIF(fare_amount, 0) * 100) AS avg_tip_percent
FROM taxi_trips
WHERE fare_amount > 0 AND tip_amount >= 0
GROUP BY hour, day_of_week
ORDER BY hour, day_of_week;


-- ============================================
-- ГИПОТЕЗА 2: Погода влияет на поездки
-- ============================================

-- Количество поездок и средняя стоимость по погоде
SELECT 
    w.conditions,
    COUNT(t.id) AS trips_count,
    AVG(t.total_amount) AS avg_total,
    AVG(t.fare_amount) AS avg_fare,
    AVG(t.tip_amount) AS avg_tip
FROM taxi_trips t
JOIN weather_data w ON DATE(t.pickup_datetime) = w.date
GROUP BY w.conditions
ORDER BY trips_count DESC;

-- Детальный анализ по температуре
SELECT 
    CASE 
        WHEN w.temperature < 0 THEN 'Freezing (<0°C)'
        WHEN w.temperature < 10 THEN 'Cold (0-10°C)'
        WHEN w.temperature < 20 THEN 'Mild (10-20°C)'
        WHEN w.temperature < 30 THEN 'Warm (20-30°C)'
        ELSE 'Hot (>30°C)'
    END AS temp_range,
    COUNT(t.id) AS trips_count,
    AVG(t.total_amount) AS avg_total
FROM taxi_trips t
JOIN weather_data w ON DATE(t.pickup_datetime) = w.date
GROUP BY temp_range
ORDER BY MIN(w.temperature);


-- ============================================
-- ГИПОТЕЗА 3: Праздники меняют паттерны
-- ============================================

-- Сравнение праздников и обычных дней
SELECT 
    CASE 
        WHEN h.id IS NOT NULL THEN 'Holiday'
        ELSE 'Regular Day'
    END AS day_type,
    COUNT(t.id) AS trips_count,
    AVG(t.total_amount) AS avg_total,
    AVG(t.tip_amount / NULLIF(t.fare_amount, 0) * 100) AS avg_tip_percent,
    AVG(EXTRACT(EPOCH FROM (t.dropoff_datetime - t.pickup_datetime))/60) AS avg_duration_min
FROM taxi_trips t
LEFT JOIN holidays h ON DATE(t.pickup_datetime) = h.date
WHERE t.fare_amount > 0
GROUP BY day_type;

-- Детальная статистика по каждому празднику
SELECT 
    h.name,
    h.date,
    COUNT(t.id) AS trips_count,
    AVG(t.total_amount) AS avg_total,
    AVG(t.trip_distance) AS avg_distance,
    AVG(t.tip_amount) AS avg_tip
FROM holidays h
LEFT JOIN taxi_trips t ON DATE(t.pickup_datetime) = h.date
GROUP BY h.name, h.date
ORDER BY h.date;


-- ============================================
-- ОБЩАЯ СТАТИСТИКА
-- ============================================

-- Основные метрики датасета
SELECT 
    COUNT(*) AS total_trips,
    MIN(pickup_datetime) AS first_trip,
    MAX(pickup_datetime) AS last_trip,
    AVG(fare_amount) AS avg_fare,
    AVG(tip_amount) AS avg_tip,
    AVG(trip_distance) AS avg_distance,
    SUM(total_amount) AS total_revenue
FROM taxi_trips;

-- Топ-10 маршрутов (pickup → dropoff)
SELECT 
    pickup_location_id,
    dropoff_location_id,
    COUNT(*) AS trips_count,
    AVG(fare_amount) AS avg_fare,
    AVG(trip_distance) AS avg_distance
FROM taxi_trips
GROUP BY pickup_location_id, dropoff_location_id
ORDER BY trips_count DESC
LIMIT 10;

-- Распределение по типам оплаты
SELECT 
    payment_type,
    CASE payment_type
        WHEN 1 THEN 'Credit Card'
        WHEN 2 THEN 'Cash'
        WHEN 3 THEN 'No Charge'
        WHEN 4 THEN 'Dispute'
        ELSE 'Unknown'
    END AS payment_method,
    COUNT(*) AS trips_count,
    AVG(tip_amount) AS avg_tip
FROM taxi_trips
GROUP BY payment_type
ORDER BY trips_count DESC;
