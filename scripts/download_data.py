import pandas as pd
import glob

def analyze_parquet_files():
    """Анализ загруженных Parquet файлов"""
    
    parquet_files = sorted(glob.glob('data/yellow_tripdata_*.parquet'))
    
    print(f"Найдено файлов: {len(parquet_files)}")
    
    total_rows = 0
    total_size = 0
    
    for file in parquet_files:
        df = pd.read_parquet(file)
        size = len(df)
        total_rows += size
        
        import os
        file_size = os.path.getsize(file) / (1024**3)
        total_size += file_size
        
        print(f"{file}: {size:,} строк, {file_size:.2f} ГБ")
    
    print(f"\nВСЕГО: {total_rows:,} строк, {total_size:.2f} ГБ")
    
    print("\nПример данных:")
    df = pd.read_parquet(parquet_files[0])
    print(df.head())
    print("\nКолонки:", df.columns.tolist())
    print("\nИнфо:")
    print(df.info())

if __name__ == "__main__":
    analyze_parquet_files()

