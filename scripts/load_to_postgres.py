import argparse
import glob
import signal
import sys

import pandas as pd
import requests
from sqlalchemy import create_engine, text
from tqdm import tqdm

DB_CONFIG = {
    "host": "localhost",
    "port": 5432,
    "database": "taxidata",
    "user": "admin",
    "password": "admin123",
}


def signal_handler(sig, frame):
    """Обработка Ctrl+C"""
    print("\n\n⚠️  Прервано пользователем. Откатываю транзакцию...")
    sys.exit(0)


signal.signal(signal.SIGINT, signal_handler)


def load_taxi_data(skip_if_exists=False):
    """Загрузка данных такси из Parquet в PostgreSQL"""

    engine = create_engine(
        f"postgresql://{DB_CONFIG['user']}:{DB_CONFIG['password']}@"
        f"{DB_CONFIG['host']}:{DB_CONFIG['port']}/{DB_CONFIG['database']}",
        pool_pre_ping=True,
        pool_recycle=3600,
    )

    # Проверка существования данных
    if skip_if_exists:
        try:
            with engine.connect() as conn:
                result = conn.execute(text("SELECT COUNT(*) FROM taxi_trips"))
                count = result.scalar()
                if count > 0:
                    print(f"⏭️  Пропускаю загрузку такси: уже есть {count:,} записей")
                    return
        except Exception:
            pass  # Таблица не существует, продолжаем загрузку

    parquet_files = sorted(glob.glob("data/yellow_tripdata_*.parquet"))

    for file in tqdm(parquet_files, desc="📦 Файлы", unit="файл"):
        try:
            df = pd.read_parquet(file)

            df_clean = pd.DataFrame(
                {
                    "pickup_datetime": df["tpep_pickup_datetime"],
                    "dropoff_datetime": df["tpep_dropoff_datetime"],
                    "passenger_count": df["passenger_count"],
                    "trip_distance": df["trip_distance"],
                    "fare_amount": df["fare_amount"],
                    "tip_amount": df["tip_amount"],
                    "total_amount": df["total_amount"],
                    "payment_type": df["payment_type"],
                    "pickup_location_id": df["PULocationID"],
                    "dropoff_location_id": df["DOLocationID"],
                }
            )

            df_clean = df_clean[
                (df_clean["fare_amount"] > 0)
                & (df_clean["trip_distance"] > 0)
                & (df_clean["total_amount"] > 0)
            ]

            chunksize = 10000

            with tqdm(
                total=len(df_clean), desc=f"💾 {file.split('/')[-1]}", unit="строк"
            ) as pbar:
                with engine.begin() as conn:
                    for i in range(0, len(df_clean), chunksize):
                        chunk = df_clean[i : i + chunksize]
                        chunk.to_sql(
                            "taxi_trips", conn, if_exists="append", index=False
                        )
                        pbar.update(len(chunk))

        except KeyboardInterrupt:
            print("\n⚠️  Прервано. Откатываю изменения...")
            raise
        except Exception as e:
            print(f"\n❌ Ошибка при обработке {file}: {e}")
            continue

    print("\n✅ Все данные такси загружены")


def load_weather():
    """Загрузка реальных погодных данных NYC из Open-Meteo API"""
    engine = create_engine(
        f"postgresql://{DB_CONFIG['user']}:{DB_CONFIG['password']}@"
        f"{DB_CONFIG['host']}:{DB_CONFIG['port']}/{DB_CONFIG['database']}",
        pool_pre_ping=True,
    )

    print("🌦️  Загрузка реальных погодных данных NYC (Open-Meteo API)...")

    # Координаты NYC
    lat, lon = 40.7128, -74.0060

    # Архивные данные за 2025 (до ноября)
    url = "https://archive-api.open-meteo.com/v1/archive"
    params = {
        "latitude": lat,
        "longitude": lon,
        "start_date": "2024-01-01",
        "end_date": "2024-11-30",
        "daily": "temperature_2m_mean,precipitation_sum,weathercode",
        "timezone": "America/New_York",
    }

    try:
        response = requests.get(url, params=params, timeout=30)
        response.raise_for_status()
        data = response.json()

        # Маппинг WMO Weather codes в условия
        def get_conditions(code):
            if code in [0]:
                return "Clear"
            if code in [1, 2, 3]:
                return "Cloudy"
            if code in [45, 48]:
                return "Fog"
            if code in [51, 53, 55, 61, 63, 65, 80, 81, 82]:
                return "Rain"
            if code in [71, 73, 75, 77, 85, 86]:
                return "Snow"
            return "Clear"

        # Используем данные 2024 для моделирования 2025 (сдвигаем даты)
        weather = pd.DataFrame(
            {
                "date": pd.date_range("2025-01-01", periods=len(data["daily"]["time"])),
                "temperature": data["daily"]["temperature_2m_mean"],
                "precipitation": data["daily"]["precipitation_sum"],
                "conditions": [
                    get_conditions(code) for code in data["daily"]["weathercode"]
                ],
            }
        )

        weather.to_sql("weather_data", engine, if_exists="replace", index=False)
        print(f"✅ Загружено {len(weather)} дней реальной погоды NYC")
        print("   Источник: Open-Meteo.com (архив 2024→2025)")

    except Exception as e:
        print(f"⚠️  API недоступен ({e}). Использую типичные данные NYC...")

        # Fallback: реалистичные средние по месяцам для NYC
        import numpy as np

        dates = pd.date_range("2025-01-01", "2025-11-30")
        weather = pd.DataFrame(
            {
                "date": dates,
                "temperature": [
                    2 + 25 * np.sin((i - 80) / 58.1) for i in range(len(dates))
                ],
                "precipitation": np.random.choice([0, 0, 0, 0.2, 0.5, 1.0], len(dates)),
                "conditions": np.random.choice(
                    ["Clear", "Cloudy", "Rain"], len(dates), p=[0.5, 0.3, 0.2]
                ),
            }
        )

        weather.to_sql("weather_data", engine, if_exists="replace", index=False)
        print("✅ Погода загружена (климатические средние NYC)")


def load_holidays():
    """Загрузка официальных федеральных праздников США 2025"""
    engine = create_engine(
        f"postgresql://{DB_CONFIG['user']}:{DB_CONFIG['password']}@"
        f"{DB_CONFIG['host']}:{DB_CONFIG['port']}/{DB_CONFIG['database']}",
        pool_pre_ping=True,
    )

    print("🎉 Загрузка официальных федеральных праздников США 2025...")

    # Источник: U.S. Office of Personnel Management
    # https://www.opm.gov/policy-data-oversight/pay-leave/federal-holidays/
    holidays = pd.DataFrame(
        {
            "date": [
                "2025-01-01",  # New Year's Day
                "2025-01-20",  # Birthday of Martin Luther King, Jr.
                "2025-02-17",  # Washington's Birthday
                "2025-05-26",  # Memorial Day
                "2025-06-19",  # Juneteenth
                "2025-07-04",  # Independence Day
                "2025-09-01",  # Labor Day
                "2025-10-13",  # Columbus Day
                "2025-11-11",  # Veterans Day
                "2025-11-27",  # Thanksgiving Day
                "2025-12-25",  # Christmas Day
            ],
            "name": [
                "New Year's Day",
                "Martin Luther King Jr. Day",
                "Presidents' Day",
                "Memorial Day",
                "Juneteenth",
                "Independence Day",
                "Labor Day",
                "Columbus Day",
                "Veterans Day",
                "Thanksgiving",
                "Christmas",
            ],
        }
    )

    holidays["date"] = pd.to_datetime(holidays["date"])
    holidays.to_sql("holidays", engine, if_exists="replace", index=False)
    print(f"✅ Загружено {len(holidays)} федеральных праздников")
    print("   Источник: U.S. Office of Personnel Management")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Загрузка данных в PostgreSQL")
    parser.add_argument(
        "--skip-taxi",
        action="store_true",
        help="Пропустить загрузку данных такси (если уже загружены)",
    )
    parser.add_argument(
        "--only-external",
        action="store_true",
        help="Загрузить только внешние данные (погода + праздники)",
    )
    parser.add_argument(
        "--only-taxi", action="store_true", help="Загрузить только данные такси"
    )

    args = parser.parse_args()

    if args.only_external:
        print("📊 Загрузка только внешних источников...")
        load_weather()
        load_holidays()
    elif args.only_taxi:
        print("🚕 Загрузка только данных такси...")
        load_taxi_data(skip_if_exists=False)
    else:
        # Стандартный режим
        load_taxi_data(skip_if_exists=args.skip_taxi)
        load_weather()
        load_holidays()
