CREATE TABLE IF NOT EXISTS taxi_trips (
    id SERIAL PRIMARY KEY,
    pickup_datetime TIMESTAMP,
    dropoff_datetime TIMESTAMP,
    passenger_count INTEGER,
    trip_distance NUMERIC(10,2),
    fare_amount NUMERIC(10,2),
    tip_amount NUMERIC(10,2),
    total_amount NUMERIC(10,2),
    payment_type INTEGER,
    pickup_location_id INTEGER,
    dropoff_location_id INTEGER
);

CREATE INDEX idx_pickup_datetime ON taxi_trips(pickup_datetime);
CREATE INDEX idx_payment_type ON taxi_trips(payment_type);

CREATE TABLE IF NOT EXISTS weather_data (
    id SERIAL PRIMARY KEY,
    date DATE,
    temperature NUMERIC(5,2),
    precipitation NUMERIC(5,2),
    conditions VARCHAR(50)
);

CREATE TABLE IF NOT EXISTS holidays (
    id SERIAL PRIMARY KEY,
    date DATE,
    name VARCHAR(100)
);

