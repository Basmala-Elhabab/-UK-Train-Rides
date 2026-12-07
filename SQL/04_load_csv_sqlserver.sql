-- Loads the 5 clean CSV files from C:\Data\clean. Run AFTER 03.
-- If you get "Cannot bulk load" / "Access denied": use the Import Flat File wizard instead (see steps).
USE uk_rail;
GO

BULK INSERT dim_station FROM 'C:\Data\clean\dim_station.csv'
WITH (FORMAT = 'CSV', FIRSTROW = 2, CODEPAGE = '65001', KEEPNULLS);

BULK INSERT fact_station_usage FROM 'C:\Data\clean\fact_station_usage.csv'
WITH (FORMAT = 'CSV', FIRSTROW = 2, CODEPAGE = '65001', KEEPNULLS);

BULK INSERT fact_delay_minutes FROM 'C:\Data\clean\fact_delay_minutes.csv'
WITH (FORMAT = 'CSV', FIRSTROW = 2, CODEPAGE = '65001', KEEPNULLS);

BULK INSERT fact_cancellations FROM 'C:\Data\clean\fact_cancellations.csv'
WITH (FORMAT = 'CSV', FIRSTROW = 2, CODEPAGE = '65001', KEEPNULLS);

BULK INSERT daily_route_summary FROM 'C:\Data\clean\daily_route_summary.csv'
WITH (FORMAT = 'CSV', FIRSTROW = 2, CODEPAGE = '65001', KEEPNULLS);
GO

-- Check: row counts (expected 2610 / 2595 / 34725 / 774 / one row per day x route)
SELECT 'dim_station' AS tbl, COUNT(*) AS n FROM dim_station
UNION ALL SELECT 'fact_station_usage', COUNT(*) FROM fact_station_usage
UNION ALL SELECT 'fact_delay_minutes', COUNT(*) FROM fact_delay_minutes
UNION ALL SELECT 'fact_cancellations', COUNT(*) FROM fact_cancellations
UNION ALL SELECT 'daily_route_summary', COUNT(*) FROM daily_route_summary;
