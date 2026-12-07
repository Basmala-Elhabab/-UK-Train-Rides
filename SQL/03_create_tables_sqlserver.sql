CREATE DATABASE uk_rail;
GO
USE uk_rail;
GO

CREATE TABLE dim_station (
  station_name NVARCHAR(150),
  lat DECIMAL(9,6),
  lon DECIMAL(9,6),
  crs_code CHAR(3) PRIMARY KEY,
  iata_code NVARCHAR(10),
  country NVARCHAR(30)
);

CREATE TABLE fact_station_usage (
  station_name NVARCHAR(150),
  full_price DECIMAL(18,2),
  reduced_price DECIMAL(18,2),
  season DECIMAL(18,2),
  all_tickets DECIMAL(18,2),
  interchanges DECIMAL(18,2),
  crs_code CHAR(3),
  region NVARCHAR(60)
);

CREATE TABLE fact_delay_minutes (
  period NVARCHAR(100),
  operator NVARCHAR(150),
  cause NVARCHAR(100),
  delay_minutes DECIMAL(14,2)
);

CREATE TABLE fact_cancellations (
  period NVARCHAR(100),
  operator NVARCHAR(150),
  trains_planned FLOAT,
  cancellations FLOAT
);

CREATE TABLE daily_route_summary (
  service_date DATE,
  route_id NVARCHAR(20),
  route NVARCHAR(150),
  stop_records INT,
  trips INT,
  cancelled_records INT,
  skipped_records INT,
  avg_delay_min DECIMAL(8,2),
  max_delay_min DECIMAL(8,1)
);
GO
