CREATE DATABASE IF NOT EXISTS zomato_blr;
USE zomato_blr;

DROP TABLE IF EXISTS restaurants;

CREATE TABLE restaurants (
    restaurant_id   INT AUTO_INCREMENT PRIMARY KEY,
    name            VARCHAR(255),
    online_order    BOOLEAN,
    book_table      BOOLEAN,
    rating          DECIMAL(3,2),
    votes           INT,
    location        VARCHAR(255),
    rest_type       VARCHAR(255),
    primary_cuisine VARCHAR(100),
    cuisines        TEXT,
    cost_for_two    INT,
    price_segment   VARCHAR(20),
    rating_segment  VARCHAR(20),
    meal_type       VARCHAR(50),
    city_area       VARCHAR(100)
);