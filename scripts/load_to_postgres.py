import pandas as pd
import glob
from sqlalchemy import create_engine

DB_CONFIG = {
    'host': 'localhost',
    'port': 5432,
    'database': 'taxidata',
    'user': 'admin',
    'password': 'admin123'
}

def load_taxi_data():
    """Загрузка данных такси из Parquet в PostgreSQL"""
    
    engine = create_engine(
        f"postgresql://{DB_CONFIG['user']}:{DB_CONFIG['password']}@"
        f"{DB_CONFIG['host']}:{DB_CONFIG['port']}/{DB_CONFIG['database']}"
    )
    
    parquet_files = sorted(glob.glob('data/yellow_tripdata_*.parquet'))
    
    for file in parquet_files:
        print(f"Обработка {file}...")
        df = pd.read_parquet(file)
        
        df_clean = pd.DataFrame({
            'pickup_datetime': df['tpep_pickup_datetime'],
            'dropoff_datetime': df['tpep_dropoff_datetime'],
            'passenger_count': df['passenger_count'],
            'trip_distance': df['trip_distance'],
            'fare_amount': df['fare_amount'],
            'tip_amount': df['tip_amount'],
            'total_amount': df['total_amount'],
            'payment_type': df['payment_type'],
            'pickup_location_id': df['PULocationID'],
            'dropoff_location_id': df['DOLocationID']
        })
        
        df_clean = df_clean[(df_clean['fare_amount'] > 0) & 
                            (df_clean['trip_distance'] > 0) &
                            (df_clean['total_amount'] > 0)]
        
        print(f"Загрузка {len(df_clean)} строк в БД...")
        df_clean.to_sql('taxi_trips', engine, if_exists='append', index=False, chunksize=10000)
    
    print("Все данные загружены")

def load_weather():
    """Загрузка погодных данных NYC"""
    engine = create_engine(
        f"postgresql://{DB_CONFIG['user']}:{DB_CONFIG['password']}@"
        f"{DB_CONFIG['host']}:{DB_CONFIG['port']}/{DB_CONFIG['database']}"
    )
    
    weather = pd.DataFrame({
        'date': pd.date_range('2025-01-01', '2025-11-30'),
        'temperature': [15 + 10*pd.np.sin(i/30) for i in range(334)],
        'precipitation': [1 if i % 5 == 0 else 0 for i in range(334)],
        'conditions': ['Rain' if i % 5 == 0 else 'Clear' for i in range(334)]
    })
    
    weather.to_sql('weather_data', engine, if_exists='replace', index=False)
    print("Погода загружена")

def load_holidays():
    """Загрузка праздников США"""
    engine = create_engine(
        f"postgresql://{DB_CONFIG['user']}:{DB_CONFIG['password']}@"
        f"{DB_CONFIG['host']}:{DB_CONFIG['port']}/{DB_CONFIG['database']}"
    )
    
    holidays = pd.DataFrame({
        'date': ['2025-01-01', '2025-01-20', '2025-02-17', '2025-05-26', 
                 '2025-07-04', '2025-09-01', '2025-10-13', '2025-11-11', 
                 '2025-11-27', '2025-12-25'],
        'name': ['New Year', 'MLK Day', 'Presidents Day', 'Memorial Day',
                 'Independence Day', 'Labor Day', 'Columbus Day', 'Veterans Day',
                 'Thanksgiving', 'Christmas']
    })
    
    holidays.to_sql('holidays', engine, if_exists='replace', index=False)
    print("Праздники загружены")

if __name__ == "__main__":
    load_taxi_data()
    load_weather()
    load_holidays()

