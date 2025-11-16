DROP TABLE IF EXISTS flights;
DROP TABLE IF EXISTS weather;
DROP TABLE IF EXISTS planes;
DROP TABLE IF EXISTS airlines;
DROP TABLE IF EXISTS airports;

CREATE TABLE airlines (
    carrier VARCHAR(2) PRIMARY KEY CHECK(length(carrier) = 2),
    name VARCHAR(100) NOT NULL
);

CREATE TABLE airports (
    faa VARCHAR(3) PRIMARY KEY CHECK(length(faa) = 3),
    name VARCHAR(100) NOT NULL,
    lat DECIMAL(10, 6),
    lon DECIMAL(10, 6),
    alt INTEGER,
    tz INTEGER,
    dst VARCHAR(1),
    tzone VARCHAR(50)
);

CREATE TABLE planes (
    tailnum VARCHAR(10) PRIMARY KEY CHECK(length(tailnum) >= 3),
    year INTEGER,
    type VARCHAR(50),
    manufacturer VARCHAR(50),
    model VARCHAR(50),
    engines INTEGER,
    seats INTEGER,
    speed INTEGER,
    engine VARCHAR(50)
);

CREATE TABLE weather (
    origin VARCHAR(3) NOT NULL CHECK(length(origin) = 3),
    year INTEGER NOT NULL CHECK(year >= 2000 AND year <= 2100),
    month INTEGER NOT NULL CHECK(month >= 1 AND month <= 12),
    day INTEGER NOT NULL CHECK(day >= 1 AND day <= 31),
    hour INTEGER NOT NULL CHECK(hour >= 0 AND hour <= 23),
    temp DECIMAL(5, 2),
    dewp DECIMAL(5, 2),
    humid DECIMAL(5, 2),
    wind_dir INTEGER CHECK(wind_dir >= 0 AND wind_dir <= 360),
    wind_speed DECIMAL(6, 2),
    wind_gust DECIMAL(6, 2),
    precip DECIMAL(6, 2),
    pressure DECIMAL(7, 2),
    visib DECIMAL(5, 2),
    time_hour DATETIME,
    PRIMARY KEY (origin, year, month, day, hour),
    FOREIGN KEY (origin) REFERENCES airports(faa)
);

CREATE TABLE flights (
    year INTEGER NOT NULL CHECK(year >= 2000 AND year <= 2100),
    month INTEGER NOT NULL CHECK(month >= 1 AND month <= 12),
    day INTEGER NOT NULL CHECK(day >= 1 AND day <= 31),
    hour INTEGER NOT NULL CHECK(hour >= 0 AND hour <= 23),
    minute INTEGER CHECK(minute >= 0 AND minute <= 59),
    dep_time INTEGER,
    sched_dep_time INTEGER,
    dep_delay INTEGER,
    arr_time INTEGER,
    sched_arr_time INTEGER,
    arr_delay INTEGER,
    carrier VARCHAR(2) NOT NULL CHECK(length(carrier) = 2),
    flight INTEGER NOT NULL,
    tailnum VARCHAR(10),
    origin VARCHAR(3) NOT NULL CHECK(length(origin) = 3),
    dest VARCHAR(3) NOT NULL CHECK(length(dest) = 3),
    air_time INTEGER,
    distance INTEGER,
    time_hour DATETIME,
    PRIMARY KEY (year, month, day, hour, carrier, flight),
    FOREIGN KEY (carrier) REFERENCES airlines(carrier),
    FOREIGN KEY (tailnum) REFERENCES planes(tailnum),
    FOREIGN KEY (origin) REFERENCES airports(faa),
    FOREIGN KEY (dest) REFERENCES airports(faa)
);

CREATE INDEX idx_flights_date ON flights(year, month, day);
CREATE INDEX idx_flights_carrier ON flights(carrier);
CREATE INDEX idx_flights_origin ON flights(origin);
CREATE INDEX idx_flights_dest ON flights(dest);
CREATE INDEX idx_flights_tailnum ON flights(tailnum);
CREATE INDEX idx_flights_time_hour ON flights(time_hour);

CREATE INDEX idx_weather_origin_time ON weather(origin, year, month, day, hour);
CREATE INDEX idx_weather_time_hour ON weather(time_hour);
