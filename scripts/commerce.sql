-- Run after orders.sql. A buyer-day is the acquisition unit, a purchase order the sales unit.
create table commercial as
select f.*, year(bought) yr,month(bought) mo, bought::date=first_day first_date
from facts f join firsts using(buyer)
where status='delivered' and year(bought) in (2017,2018) and month(bought)<=6;
create view sales_lines as
select order_id,c.yr,c.mo,i.seller_id,i.product_id,i.order_item_id,
coalesce(t.product_category_name_english,p.product_category_name,'Unclassified') category,
i.price::decimal(16,2) amount
from commercial c join order_items i using(order_id) join products p using(product_id)
left join product_category_name_translation t using(product_category_name);
-- Exactly one row per order before crediting a rating to a category or product.
create view attributable as
select order_id,case when count(distinct category)=1 then min(category) end category,
case when count(distinct product_id)=1 then min(product_id) end sku
from sales_lines group by order_id;
create view rated as select c.*,category,sku from commercial c join attributable using(order_id);
create view cohorts_q1 as
select year(first_day) yr,month(first_day) mo,count(*) buyers,
countif(gap between 1 and 30) d30,countif(gap between 1 and 90) d90,
100*countif(gap between 1 and 90)/count(*) pct
from firsts where year(first_day) in (2017,2018) and month(first_day)<=3
group by grouping sets((yr,mo),(yr));
create view regional as select region,yr,count(*) n,sum(gmv) gmv,avg(gmv) aov,
count(late) dated,sum(late) misses,100*avg(late::int) late_pct,
100*sum(freight)/sum(gmv) freight_pct,count(score) reviews,100*avg(low_score::int) low_pct
from commercial group by region,yr;
