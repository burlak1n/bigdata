#!/usr/bin/env python3
import requests
import json
import time

BASE_URL = "http://localhost:8088"
USERNAME = "admin"
PASSWORD = "admin"

def get_session():
    """Получение сессии с токенами"""
    session = requests.Session()
    
    # Получаем JWT токен
    response = session.post(
        f"{BASE_URL}/api/v1/security/login",
        json={"username": USERNAME, "password": PASSWORD, "provider": "db", "refresh": True}
    )
    response.raise_for_status()
    access_token = response.json()["access_token"]
    
    # Получаем CSRF токен
    csrf_response = session.get(
        f"{BASE_URL}/api/v1/security/csrf_token/",
        headers={"Authorization": f"Bearer {access_token}"}
    )
    csrf_response.raise_for_status()
    csrf_token = csrf_response.json()["result"]
    
    # Настраиваем заголовки сессии
    session.headers.update({
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json",
        "X-CSRFToken": csrf_token,
        "Referer": BASE_URL
    })
    
    return session

def create_database(session):
    """Создание подключения к PostgreSQL"""
    print("📊 Создание подключения к БД...")
    
    # Проверяем существующие БД
    dbs = session.get(f"{BASE_URL}/api/v1/database/").json()
    for db in dbs.get("result", []):
        db_name = db.get("database_name", "")
        if db_name.lower() == "taxidata" or "taxidata" in db.get("sqlalchemy_uri", "").lower():
            print(f"   БД уже существует (ID: {db['id']}, Название: {db_name})")
            return db["id"]
    
    # Создаем новую БД
    data = {
        "database_name": "TaxiData",
        "sqlalchemy_uri": "postgresql://admin:admin123@bigdata_postgres:5432/taxidata",
        "expose_in_sqllab": True,
        "allow_run_async": True,
        "allow_dml": False
    }
    response = session.post(f"{BASE_URL}/api/v1/database/", json=data)
    
    if response.status_code in [200, 201]:
        return response.json()["id"]
    elif response.status_code == 422 and "already exists" in response.text:
        # Если БД уже существует, ищем ее снова
        dbs = session.get(f"{BASE_URL}/api/v1/database/").json()
        for db in dbs.get("result", []):
            if "TaxiData" in db.get("database_name", ""):
                print(f"   БД найдена после конфликта (ID: {db['id']})")
                return db["id"]
    
    print(f"   Ошибка: {response.status_code} - {response.text}")
    raise Exception(f"Не удалось создать БД: {response.text}")

def create_dataset(session, db_id, table_name):
    """Создание dataset из таблицы"""
    print(f"📋 Создание dataset: {table_name}")
    
    # Проверяем существующие datasets
    datasets = session.get(f"{BASE_URL}/api/v1/dataset/").json()
    for ds in datasets.get("result", []):
        if ds.get("table_name") == table_name:
            print(f"   Dataset уже существует (ID: {ds['id']})")
            return ds["id"]
    
    # Создаем новый dataset
    data = {
        "database": db_id,
        "schema": "public",
        "table_name": table_name
    }
    response = session.post(f"{BASE_URL}/api/v1/dataset/", json=data)
    
    if response.status_code in [200, 201]:
        return response.json()["id"]
    else:
        print(f"   Ошибка: {response.status_code} - {response.text}")
        raise Exception(f"Не удалось создать dataset: {response.text}")

def create_chart(session, dataset_id, chart_config):
    """Создание графика"""
    print(f"📈 Создание графика: {chart_config['slice_name']}")
    response = session.post(f"{BASE_URL}/api/v1/chart/", json=chart_config)
    
    if response.status_code in [200, 201]:
        return response.json()["id"]
    else:
        print(f"   Ошибка: {response.status_code} - {response.text}")
        raise Exception(f"Не удалось создать график: {response.text}")

def create_dashboard(session, title, chart_ids):
    """Создание дашборда"""
    print(f"🎨 Создание дашборда: {title}")
    
    # Создаем структуру position_json с ROOT_ID
    position_json = {
        "DASHBOARD_VERSION_KEY": "v2",
        "ROOT_ID": {
            "type": "ROOT",
            "id": "ROOT_ID",
            "children": []
        }
    }
    
    # Добавляем графики в сетку 2 колонки
    y_pos = 0
    for i, chart_id in enumerate(chart_ids):
        col = i % 2  # 0 или 1
        if col == 0 and i > 0:
            y_pos += 50
        
        x_pos = col * 6
        
        chart_key = f"CHART-{chart_id}"
        position_json[chart_key] = {
            "type": "CHART",
            "id": chart_key,
            "children": [],
            "meta": {
                "chartId": chart_id,
                "width": 6,
                "height": 50,
                "x": x_pos,
                "y": y_pos
            }
        }
        
        # Добавляем в ROOT
        position_json["ROOT_ID"]["children"].append(chart_key)
    
    data = {
        "dashboard_title": title,
        "position_json": json.dumps(position_json),
        "published": True
    }
    response = session.post(f"{BASE_URL}/api/v1/dashboard/", json=data)
    response.raise_for_status()
    return response.json()["id"]

def main():
    print("🚀 Создание дашбордов в Superset...\n")
    
    session = get_session()
    db_id = create_database(session)
    
    # Datasets
    taxi_ds = create_dataset(session, db_id, "taxi_trips")
    weather_ds = create_dataset(session, db_id, "weather_data")
    
    # Графики с простыми параметрами (таблицы)
    charts = []
    
    # 1. Таблица поездок
    charts.append(create_chart(session, taxi_ds, {
        "slice_name": "Последние поездки",
        "viz_type": "table",
        "datasource_id": taxi_ds,
        "datasource_type": "table",
        "params": json.dumps({
            "datasource": f"{taxi_ds}__table",
            "viz_type": "table",
            "all_columns": ["pickup_datetime", "fare_amount", "tip_amount", "total_amount"],
            "row_limit": 100,
            "order_desc": True
        })
    }))
    
    # 2. Средняя стоимость (таблица)
    charts.append(create_chart(session, taxi_ds, {
        "slice_name": "Статистика поездок",
        "viz_type": "table",
        "datasource_id": taxi_ds,
        "datasource_type": "table",
        "params": json.dumps({
            "datasource": f"{taxi_ds}__table",
            "viz_type": "table",
            "groupby": ["payment_type"],
            "metrics": ["count"],
            "row_limit": 10
        })
    }))
    
    # 3. Таблица по дням
    charts.append(create_chart(session, taxi_ds, {
        "slice_name": "Поездки по датам",
        "viz_type": "table",
        "datasource_id": taxi_ds,
        "datasource_type": "table",
        "params": json.dumps({
            "datasource": f"{taxi_ds}__table",
            "viz_type": "table",
            "all_columns": ["pickup_datetime", "passenger_count", "trip_distance"],
            "row_limit": 50
        })
    }))
    
    # 4. Погода (таблица)
    charts.append(create_chart(session, weather_ds, {
        "slice_name": "Погода",
        "viz_type": "table",
        "datasource_id": weather_ds,
        "datasource_type": "table",
        "params": json.dumps({
            "datasource": f"{weather_ds}__table",
            "viz_type": "table",
            "all_columns": ["date", "temperature", "conditions"],
            "row_limit": 50
        })
    }))
    
    # Создание дашборда
    dashboard_id = create_dashboard(session, "NYC Taxi Analytics", charts)
    
    print(f"\n✅ Дашборд создан!")
    print(f"🔗 {BASE_URL}/superset/dashboard/{dashboard_id}/")

if __name__ == "__main__":
    main()
