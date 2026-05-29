USE zomato_blr;

-- ============================================================
-- 03_advanced_queries.sql — window functions, CTEs, subqueries
-- ============================================================

-- 11. Rank top 3 restaurants in EACH location by rating (window fn)
WITH ranked AS (
  SELECT name, location, rating, votes,
         ROW_NUMBER() OVER (PARTITION BY location
                            ORDER BY rating DESC, votes DESC) AS rn
  FROM restaurants
  WHERE votes >= 100
)
SELECT location, name, rating, votes
FROM ranked
WHERE rn <= 3
ORDER BY location, rn;

-- 12. Premium-priced but low-rated restaurants (opportunity flag)
WITH premium AS (
  SELECT * FROM restaurants
  WHERE price_segment IN ('Premium','Luxury')
)
SELECT location, name, cost_for_two, rating
FROM premium
WHERE rating < 3.5
ORDER BY cost_for_two DESC
LIMIT 20;

-- 13. Vote-weighted average rating by location (heavy-voted places win)
SELECT location,
       ROUND(SUM(rating * votes) / NULLIF(SUM(votes), 0), 2)
         AS vote_weighted_rating,
       SUM(votes) AS total_votes,
       COUNT(*)   AS n_restaurants
FROM restaurants
GROUP BY location
HAVING n_restaurants >= 30
ORDER BY vote_weighted_rating DESC
LIMIT 15;

-- 14. Cuisines that over-index on rating vs city average (window fn)
WITH city AS (SELECT AVG(rating) AS city_avg FROM restaurants),
     cuisine AS (
       SELECT primary_cuisine,
              AVG(rating) AS cuisine_avg,
              COUNT(*)    AS n
       FROM restaurants
       GROUP BY primary_cuisine
       HAVING n >= 50
     )
SELECT c.primary_cuisine, ROUND(c.cuisine_avg, 2) AS cuisine_avg,
       ROUND(city.city_avg, 2)                       AS city_avg,
       ROUND(c.cuisine_avg - city.city_avg, 2)       AS uplift,
       c.n
FROM cuisine c, city
ORDER BY uplift DESC
LIMIT 15;

-- 15. Rank price segments inside each location by avg cost (window fn)
SELECT location, price_segment,
       ROUND(AVG(cost_for_two), 0) AS avg_cost,
       DENSE_RANK() OVER (PARTITION BY location
                          ORDER BY AVG(cost_for_two) DESC) AS price_rank
FROM restaurants
GROUP BY location, price_segment
ORDER BY location, price_rank;

-- 16. Restaurant types (rest_type) — top 10 by avg rating, min 100 places
SELECT rest_type, COUNT(*) AS n,
       ROUND(AVG(rating), 2) AS avg_rating,
       ROUND(AVG(cost_for_two), 0) AS avg_cost
FROM restaurants
GROUP BY rest_type
HAVING n >= 100
ORDER BY avg_rating DESC
LIMIT 10;

-- 17. Meal_type pricing — where does the cost concentrate?
SELECT meal_type,
       COUNT(*) AS n,
       ROUND(AVG(cost_for_two), 0) AS avg_cost,
       ROUND(AVG(rating), 2) AS avg_rating
FROM restaurants
GROUP BY meal_type
ORDER BY avg_cost DESC;

-- 18. Biggest price spread per location (max - min cost_for_two)
SELECT location,
       MIN(cost_for_two) AS min_cost,
       MAX(cost_for_two) AS max_cost,
       MAX(cost_for_two) - MIN(cost_for_two) AS spread,
       COUNT(*) AS n
FROM restaurants
GROUP BY location
HAVING n >= 50
ORDER BY spread DESC
LIMIT 10;

-- 19. Restaurants offering BOTH online order AND table booking — do they rate higher?
SELECT
  CASE WHEN online_order = 1 AND book_table = 1 THEN 'Both'
       WHEN online_order = 1                   THEN 'Online only'
       WHEN book_table   = 1                   THEN 'Booking only'
       ELSE 'Neither' END AS service_mix,
  COUNT(*)                AS n,
  ROUND(AVG(rating), 2)   AS avg_rating,
  ROUND(AVG(cost_for_two),0) AS avg_cost
FROM restaurants
GROUP BY service_mix
ORDER BY avg_rating DESC;

-- 20. Saturation score per location: density × competition
WITH stats AS (
  SELECT location,
         COUNT(*)   AS n_restaurants,
         AVG(rating) AS avg_rating
  FROM restaurants
  GROUP BY location
)
SELECT location, n_restaurants, ROUND(avg_rating, 2) AS avg_rating,
       RANK() OVER (ORDER BY n_restaurants DESC)     AS density_rank,
       RANK() OVER (ORDER BY avg_rating DESC)        AS quality_rank
FROM stats
WHERE n_restaurants >= 30
ORDER BY density_rank
LIMIT 15;