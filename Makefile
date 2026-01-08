.PHONY: setup start stop load analyze clean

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

clean:
	@echo "Очистка..."
	docker-compose down -v
	rm -rf .venv
	@echo "✅ Очищено"

help:
	@echo "Доступные команды:"
	@echo "  make setup   - Установка UV и зависимостей"
	@echo "  make start   - Запуск Docker контейнеров"
	@echo "  make stop    - Остановка контейнеров"
	@echo "  make load    - Загрузка данных в PostgreSQL"
	@echo "  make analyze - Анализ Parquet файлов"
	@echo "  make clean   - Полная очистка"

