USE uk_rail;
GO

-- Q1: top 10 stations by entries and exits
SELECT TOP 10 s.station_name, u.region, u.all_tickets
FROM fact_station_usage u
JOIN dim_station s ON s.crs_code = u.crs_code
ORDER BY u.all_tickets DESC;

-- Q2: number of stations and total usage per country
SELECT s.country, COUNT(*) AS stations, SUM(u.all_tickets) AS total_usage
FROM fact_station_usage u
JOIN dim_station s ON s.crs_code = u.crs_code
GROUP BY s.country
ORDER BY total_usage DESC;

-- Q3: average delay and cancellations per route (all days)
SELECT TOP 10 route,
       SUM(stop_records) AS stop_records,
       SUM(cancelled_records) AS cancelled_records,
       ROUND(AVG(avg_delay_min), 2) AS avg_delay
FROM daily_route_summary
GROUP BY route
ORDER BY avg_delay DESC;

-- Q4: average delay per day
SELECT service_date, ROUND(AVG(avg_delay_min), 2) AS avg_delay
FROM daily_route_summary
GROUP BY service_date
ORDER BY service_date;

-- Q5: total delay minutes by cause
SELECT cause, ROUND(SUM(delay_minutes), 0) AS total_minutes
FROM fact_delay_minutes
GROUP BY cause
ORDER BY total_minutes DESC;

-- Q6: operators with the highest cancellation rate
SELECT TOP 10 operator,
       ROUND(SUM(cancellations) * 100.0 / SUM(trains_planned), 2) AS cancel_pct
FROM fact_cancellations
WHERE operator <> 'Great Britain'
GROUP BY operator
ORDER BY cancel_pct DESC;
