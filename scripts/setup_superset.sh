#!/bin/bash
# Скрипт настройки Apache Superset с подключением к PostgreSQL

set -e

echo "🚀 Настройка Apache Superset..."

# Инициализация Superset
echo "1️⃣ Создание БД Superset..."
docker exec bigdata_superset superset db upgrade

echo "2️⃣ Создание admin пользователя..."
docker exec bigdata_superset superset fab create-admin \
    --username admin \
    --firstname Admin \
    --lastname User \
    --email admin@admin.com \
    --password admin

echo "3️⃣ Инициализация Superset..."
docker exec bigdata_superset superset init

echo "4️⃣ Добавление PostgreSQL источника..."
docker exec bigdata_superset superset set_database_uri \
    -d taxidata \
    -u "postgresql://admin:admin123@bigdata_postgres:5432/taxidata" || true

echo ""
echo "✅ Superset настроен!"
echo ""
echo "📊 Откройте: http://localhost:8088"
echo "🔑 Логин: admin / admin"
echo ""
echo "📝 Следующие шаги:"
echo "   1. Перейдите в Settings → Database Connections"
echo "   2. Добавьте PostgreSQL:"
echo "      - Host: bigdata_postgres"
echo "      - Port: 5432"
echo "      - Database: taxidata"
echo "      - User: admin"
echo "      - Password: admin123"
echo "   3. Создайте Dataset из таблиц: taxi_trips, weather_data, holidays"
echo "   4. Создайте дашборды с графиками!"
echo ""
