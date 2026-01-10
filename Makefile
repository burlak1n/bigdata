.PHONY: setup start stop load analyze clean superset-init

setup:
	@echo "Установка UV и зависимостей..."
	uv venv
	uv pip install -r requirements.txt
	@echo "✅ Готово! Активируйте: source .venv/bin/activate"

start:
	@echo "Запуск Docker контейнеров..."
	docker-compose up -d
	@echo "✅ PostgreSQL: localhost:5432"
	@echo "✅ Jupyter: http://localhost:8888"
	@echo "✅ Superset: http://localhost:8088 (admin/admin)"
	@echo "✅ Hadoop UI: http://localhost:9870"
	@echo "✅ Hive Server: localhost:10000"

stop:
	@echo "Остановка контейнеров..."
	docker-compose down

load:
	@echo "Загрузка данных в PostgreSQL..."
	python scripts/load_to_postgres.py
	@echo "✅ Данные загружены"

analyze:
	@echo "Анализ Parquet файлов..."
	python scripts/download_data.py

superset-init:
	@echo "Инициализация Superset..."
	docker exec -it bigdata_superset superset fab create-admin --username admin --firstname Admin --lastname User --email admin@admin.com --password admin
	docker exec -it bigdata_superset superset db upgrade
	docker exec -it bigdata_superset superset init
	@echo "✅ Superset готов: http://localhost:8088 (admin/admin)"

clean:
	@echo "Очистка..."
	docker-compose down -v
	rm -rf .venv
	@echo "✅ Очищено"

help:
	@echo "Доступные команды:"
	@echo "  make setup         - Установка UV и зависимостей"
	@echo "  make start         - Запуск Docker контейнеров"
	@echo "  make stop          - Остановка контейнеров"
	@echo "  make load          - Загрузка данных в PostgreSQL"
	@echo "  make analyze       - Анализ Parquet файлов"
	@echo "  make superset-init - Инициализация Superset"
	@echo "  make clean         - Полная очистка"

