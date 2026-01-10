.PHONY: setup start start-full stop load load-full load-external analyze clean superset-init reset-db

setup:
	@echo "Установка UV и зависимостей..."
	@if ! command -v uv > /dev/null; then \
		echo "❌ UV не установлен. Устанавливаю..."; \
		curl -LsSf https://astral.sh/uv/install.sh | sh; \
	fi
	uv sync
	@echo "✅ Готово! Можете использовать make load/analyze"

start:
	@echo "🚀 Запуск PostgreSQL + Jupyter..."
	docker compose up -d postgres jupyter
	@echo "✅ PostgreSQL: localhost:5432"
	@echo "✅ Jupyter: http://localhost:8888"
	@echo ""
	@echo "💡 Для визуализации запустите: make start-full"

start-full:
	@echo "🚀 Запуск с Apache Superset..."
	docker compose --profile superset up -d
	@echo "✅ PostgreSQL: localhost:5432"
	@echo "✅ Jupyter: http://localhost:8888"
	@echo "✅ Superset: http://localhost:8088 (admin/admin)"
	@echo ""
	@echo "⚙️  Инициализируйте Superset: make superset-init"

stop:
	@echo "Остановка контейнеров..."
	docker compose down --remove-orphans

load:
	@echo "Загрузка данных в PostgreSQL..."
	@if [ ! -f .venv/bin/python ]; then \
		echo "❌ Виртуальное окружение не найдено. Запустите: make setup"; \
		exit 1; \
	fi
	.venv/bin/python scripts/load_to_postgres.py --skip-taxi
	@echo "✅ Данные загружены"

load-full:
	@echo "Полная загрузка всех данных (включая такси)..."
	@if [ ! -f .venv/bin/python ]; then \
		echo "❌ Виртуальное окружение не найдено. Запустите: make setup"; \
		exit 1; \
	fi
	.venv/bin/python scripts/load_to_postgres.py
	@echo "✅ Данные загружены"

load-external:
	@echo "Загрузка только внешних данных (погода + праздники)..."
	@if [ ! -f .venv/bin/python ]; then \
		echo "❌ Виртуальное окружение не найдено. Запустите: make setup"; \
		exit 1; \
	fi
	.venv/bin/python scripts/load_to_postgres.py --only-external
	@echo "✅ Внешние данные загружены"

analyze:
	@echo "Анализ Parquet файлов..."
	@if [ ! -f .venv/bin/python ]; then \
		echo "❌ Виртуальное окружение не найдено. Запустите: make setup"; \
		exit 1; \
	fi
	.venv/bin/python scripts/download_data.py

superset-init:
	@echo "⚙️  Инициализация Apache Superset..."
	chmod +x scripts/setup_superset.sh
	./scripts/setup_superset.sh
	@echo ""
	@echo "📖 Подробное руководство: SUPERSET_GUIDE.md"

superset-dashboards:
	@echo "🎨 Создание дашбордов в Superset..."
	@if [ ! -f .venv/bin/python ]; then \
		echo "❌ Виртуальное окружение не найдено. Запустите: make setup"; \
		exit 1; \
	fi
	.venv/bin/python scripts/create_dashboards.py
	@echo "✅ Дашборды созданы"

reset-db:
	@echo "🔄 Очистка таблиц БД..."
	docker exec bigdata_postgres psql -U admin -d taxidata -c "DROP TABLE IF EXISTS taxi_trips, weather_data, holidays CASCADE;"
	@echo "✅ Таблицы удалены. Можно запустить: make load"

clean:
	@echo "Очистка..."
	docker compose down -v --remove-orphans
	rm -rf .venv
	@echo "✅ Очищено"

help:
	@echo "Доступные команды:"
	@echo "  make setup          - Установка UV и зависимостей"
	@echo "  make start          - Быстрый старт (Postgres + Jupyter)"
	@echo "  make start-full     - С Apache Superset (для презентации)"
	@echo "  make stop           - Остановка контейнеров"
	@echo "  make load           - Загрузка данных (пропускает такси если есть)"
	@echo "  make load-full      - Полная загрузка всех данных"
	@echo "  make load-external  - Только внешние данные (погода + праздники)"
	@echo "  make analyze        - Анализ Parquet файлов"
	@echo "  make superset-init       - Инициализация Superset (первый раз)"
	@echo "  make superset-dashboards - Автоматическое создание дашбордов"
	@echo "  make reset-db            - Очистка таблиц БД"
	@echo "  make clean               - Полная очистка (контейнеры + venv)"

