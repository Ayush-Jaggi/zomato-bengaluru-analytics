USE zomato_blr;

-- ============================================================
-- 02_kpi_queries.sql — basic descriptive KPIs for the dashboard
-- ============================================================

-- 1. Total restaurants in dataset
SELECT COUNT(*) AS total_restaurants FROM restaurants;

-- 2. Overall average rating and average cost-for-two
SELECT ROUND(AVG(rating), 2)        AS avg_rating,
       ROUND(AVG(cost_for_two), 0)  AS avg_cost_for_two
FROM restaurants;

-- 3. % of restaurants offering online order / table booking
SELECT
  ROUND(AVG(online_order) * 100, 1) AS pct_online_order,
  ROUND(AVG(book_table)   * 100, 1) AS pct_book_table
FROM restaurants;

-- 4. Restaurant count by price segment
SELECT price_segment,
       COUNT(*) AS n_restaurants,
       ROUND(AVG(rating), 2) AS avg_rating
FROM restaurants
GROUP BY price_segment
ORDER BY FIELD(price_segment, 'Budget','Mid-range','Premium','Luxury');

-- 5. Restaurant count by rating segment
SELECT rating_segment, COUNT(*) AS n_restaurants
FROM restaurants
GROUP BY rating_segment
ORDER BY FIELD(rating_segment, 'Poor','Average','Good','Excellent');

-- 6. Top 10 locations by restaurant count
SELECT location, COUNT(*) AS n_restaurants,
       ROUND(AVG(rating), 2) AS avg_rating,
       ROUND(AVG(cost_for_two), 0) AS avg_cost
FROM restaurants
GROUP BY location
ORDER BY n_restaurants DESC
LIMIT 10;

-- 7. Top 10 highest-rated cuisines (min 100 restaurants for fairness)
SELECT primary_cuisine,
       COUNT(*) AS n_restaurants,
       ROUND(AVG(rating), 2) AS avg_rating
FROM restaurants
GROUP BY primary_cuisine
HAVING n_restaurants >= 100
ORDER BY avg_rating DESC
LIMIT 10;

-- 8. Top 15 most expensive neighborhoods (min 50 restaurants)
SELECT location,
       ROUND(AVG(cost_for_two), 0) AS avg_cost,
       COUNT(*) AS n_restaurants
FROM restaurants
GROUP BY location
HAVING n_restaurants >= 50
ORDER BY avg_cost DESC
LIMIT 15;

-- 9. Price segment vs avg rating (does pricier = better?)
SELECT price_segment,
       ROUND(AVG(rating), 2) AS avg_rating,
       COUNT(*) AS n
FROM restaurants
GROUP BY price_segment
ORDER BY FIELD(price_segment, 'Budget','Mid-range','Premium','Luxury');

-- 10. Online order vs avg rating (do online-order places rate higher?)
SELECT online_order,
       ROUND(AVG(rating), 2) AS avg_rating,
       COUNT(*) AS n
FROM restaurants
GROUP BY online_order;