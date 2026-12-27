-- Raw views loaded by commerce.py. Aggregate each many-side BEFORE joining.
CREATE VIEW basket AS SELECT order_id, sum(price::decimal(16,2)) gmv, sum(freight_value) freight,
 count(*) items, count(distinct seller_id) sellers, CASE WHEN count(distinct seller_id)=1 THEN min(seller_id) END seller
 FROM order_items GROUP BY order_id;
CREATE VIEW paid AS SELECT order_id, sum(payment_value::decimal(16,2)) payments, count(*) tenders FROM order_payments GROUP BY order_id;
CREATE VIEW scores AS SELECT order_id, avg(review_score) score, max(review_answer_timestamp) last_answer FROM order_reviews GROUP BY order_id;
CREATE TABLE facts AS
 SELECT o.order_id, customer_unique_id buyer, customer_state region, order_status status,
 order_purchase_timestamp bought, order_delivered_customer_date arrived, order_estimated_delivery_date promised,
 order_delivered_customer_date::DATE-order_estimated_delivery_date::DATE days_over,
 floor(epoch(order_delivered_customer_date-order_purchase_timestamp)/86400) transit,
 order_delivered_customer_date::DATE>order_estimated_delivery_date::DATE late,
 score,score<=2 low_score,last_answer,gmv,freight,payments,items,tenders,sellers,seller
 FROM orders o JOIN customers USING(customer_id) LEFT JOIN basket USING(order_id)
 LEFT JOIN paid USING(order_id) LEFT JOIN scores USING(order_id);
CREATE VIEW shipped AS SELECT * FROM facts WHERE status='delivered' AND arrived IS NOT NULL AND promised IS NOT NULL;
CREATE VIEW vendors AS SELECT seller, count(*) orders, sum(late) misses, round(avg(late::int)*100,2) late_pct,
 round(sum(gmv) FILTER(WHERE late),2) exposed_brl, count(score) reviewed,round(avg(low_score::int)*100,2) low_pct
 FROM shipped WHERE sellers=1 GROUP BY seller;
-- First two distinct purchase dates for eventually delivered orders; same-day splits do not count.
CREATE TABLE firsts AS WITH dates AS (
 SELECT DISTINCT buyer,bought::DATE dt FROM facts WHERE status='delivered' AND bought<'2018-09-01'
), numbered AS (SELECT *,row_number() OVER(PARTITION BY buyer ORDER BY dt) rn FROM dates)
SELECT buyer,min(dt) first_day, max(dt) FILTER(WHERE rn=2)-min(dt) gap FROM numbered GROUP BY buyer;
