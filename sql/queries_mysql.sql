- ============================================================
-- OLIST E-COMMERCE — QUERIES ANALÍTICAS
-- Base de datos : ecommerce_analytics (MySQL)
-- ============================================================
-- Ejecutar en MySQL Workbench conectado a localhost:3306
-- ============================================================
 
USE ecommerce_analytics;

-- Crear tabla nueva con tipos correctos
CREATE TABLE stg_order_items_new (
    order_id            VARCHAR(50),
    order_item_id       BIGINT,
    product_id          VARCHAR(50),
    seller_id           VARCHAR(50),
    shipping_limit_date VARCHAR(50),
    price               DOUBLE,
    freight_value       DOUBLE,
    revenue             DOUBLE
);

-- Copiar datos
INSERT INTO stg_order_items_new 
SELECT * FROM stg_order_items;

-- Eliminar tabla vieja y renombrar
DROP TABLE stg_order_items;
RENAME TABLE stg_order_items_new TO stg_order_items;

-- Verificar
DESCRIBE stg_order_items;
 
ALTER TABLE stg_order_items ADD INDEX idx_seller_id (seller_id);
ALTER TABLE stg_order_items ADD INDEX idx_order_id  (order_id);
ALTER TABLE fact_orders     ADD INDEX idx_order_id  (order_id);
ALTER TABLE fact_orders     ADD INDEX idx_status    (order_status);

-- ─────────────────────────────────────────
-- 1. KPIs GENERALES DEL NEGOCIO
-- ─────────────────────────────────────────
-- ¿Cuál es el estado general del e-commerce?
-- Útil como primera slide de un dashboard ejecutivo.
-- ─────────────────────────────────────────
SELECT
    COUNT(DISTINCT order_id)                                    AS total_orders,
    COUNT(DISTINCT customer_id)                                 AS total_customers,
    ROUND(SUM(total_revenue), 2)                                AS total_revenue,
    ROUND(AVG(total_revenue), 2)                                AS avg_order_value,
    ROUND(AVG(review_score), 2)                                 AS avg_review_score,
    ROUND(
        100.0 * SUM(CASE WHEN delivered_on_time = 1 THEN 1 ELSE 0 END)
        / COUNT(*), 1
    )                                                           AS pct_on_time_delivery
FROM fact_orders
WHERE order_status = 'delivered';
 
 
-- ─────────────────────────────────────────
-- 2. INGRESO MENSUAL (TENDENCIA)
-- ─────────────────────────────────────────
-- ¿Cómo evoluciona el negocio mes a mes?
-- Ideal para gráfico de línea en Power BI.
-- ─────────────────────────────────────────
SELECT
    purchase_year                                               AS year,
    purchase_month                                              AS month,
    COUNT(DISTINCT order_id)                                    AS total_orders,
    ROUND(SUM(total_revenue), 2)                                AS monthly_revenue,
    ROUND(AVG(total_revenue), 2)                                AS avg_order_value
FROM fact_orders
WHERE order_status = 'delivered'
GROUP BY purchase_year, purchase_month
ORDER BY purchase_year, purchase_month;
 
 
-- ─────────────────────────────────────────
-- 3. CRECIMIENTO MES A MES (Window Function: LAG)
-- ─────────────────────────────────────────
-- ¿Cuánto creció o cayó el revenue respecto al mes anterior?
-- LAG() trae el valor del mes anterior para comparar.
-- ─────────────────────────────────────────
WITH monthly AS (
    SELECT
        purchase_year,
        purchase_month,
        ROUND(SUM(total_revenue), 2)                            AS monthly_revenue
    FROM fact_orders
    WHERE order_status = 'delivered'
    GROUP BY purchase_year, purchase_month
)
SELECT
    purchase_year,
    purchase_month,
    monthly_revenue,
    LAG(monthly_revenue) OVER (
        ORDER BY purchase_year, purchase_month
    )                                                           AS prev_month_revenue,
    ROUND(
        100.0 * (monthly_revenue - LAG(monthly_revenue) OVER (
            ORDER BY purchase_year, purchase_month)
        ) / LAG(monthly_revenue) OVER (
            ORDER BY purchase_year, purchase_month),
    1)                                                          AS pct_growth
FROM monthly
ORDER BY purchase_year, purchase_month;
 
 
-- ─────────────────────────────────────────
-- 4. TOP 10 CATEGORÍAS POR REVENUE
-- ─────────────────────────────────────────
-- ¿Qué categorías generan más dinero?
-- SUM() OVER() calcula el % sobre el total general.
-- ─────────────────────────────────────────
SELECT
    p.category_en                                               AS category,
    COUNT(DISTINCT oi.order_id)                                 AS total_orders,
    ROUND(SUM(oi.revenue), 2)                                   AS total_revenue,
    ROUND(AVG(oi.price), 2)                                     AS avg_price,
    ROUND(
        100.0 * SUM(oi.revenue) / SUM(SUM(oi.revenue)) OVER (),
    2)                                                          AS pct_of_total
FROM stg_order_items oi
JOIN dim_products p  ON oi.product_id = p.product_id
JOIN fact_orders  f  ON oi.order_id   = f.order_id
WHERE f.order_status = 'delivered'
  AND p.category_en  <> 'unknown'
GROUP BY p.category_en
ORDER BY total_revenue DESC
LIMIT 10;
 
 
-- ─────────────────────────────────────────
-- 5. RANKING DE VENDEDORES (Window Function: RANK)
-- ─────────────────────────────────────────
-- ¿Quiénes son los mejores vendedores?
-- RANK() los ordena por revenue dentro de su estado.
-- ─────────────────────────────────────────
WITH seller_stats AS (
    SELECT
        s.seller_id,
        s.seller_state,
        COUNT(DISTINCT oi.order_id)                             AS total_orders,
        ROUND(SUM(oi.revenue), 2)                               AS total_revenue,
        ROUND(AVG(f.review_score), 2)                           AS avg_review
    FROM stg_order_items oi
    JOIN dim_sellers s   ON oi.seller_id = s.seller_id
    JOIN fact_orders f   ON oi.order_id  = f.order_id
    WHERE f.order_status = 'delivered'
    GROUP BY s.seller_id, s.seller_state
    HAVING total_orders >= 10
)
SELECT
    seller_id,
    seller_state,
    total_orders,
    total_revenue,
    avg_review,
    RANK() OVER (
        PARTITION BY seller_state
        ORDER BY total_revenue DESC
    )                                                           AS rank_in_state
FROM seller_stats
ORDER BY seller_state, rank_in_state
LIMIT 30;
 
 -- TOP 10 VENDEDORES GLOBAL
 
SELECT
    s.seller_id,
    s.seller_city,
    s.seller_state,
    COUNT(DISTINCT oi.order_id)        AS total_orders,
    ROUND(SUM(oi.revenue), 2)          AS total_revenue,
    ROUND(AVG(f.review_score), 2)      AS avg_review
FROM stg_order_items oi
JOIN dim_sellers s  ON oi.seller_id = s.seller_id
JOIN fact_orders f  ON oi.order_id  = f.order_id
WHERE f.order_status = 'delivered'
GROUP BY s.seller_id, s.seller_city, s.seller_state
HAVING total_orders >= 10
ORDER BY total_revenue DESC
LIMIT 10;

-- ─────────────────────────────────────────
-- 6. ANÁLISIS DE MÉTODOS DE PAGO
-- ─────────────────────────────────────────
-- ¿Cómo pagan los clientes? ¿En cuántas cuotas?
-- ─────────────────────────────────────────
SELECT
    payment_type,
    COUNT(*)                                                    AS total_orders,
    ROUND(SUM(total_payment), 2)                                AS total_revenue,
    ROUND(AVG(total_payment), 2)                                AS avg_payment,
    ROUND(AVG(payment_installments), 1)                         AS avg_installments
FROM fact_orders
WHERE order_status = 'delivered'
GROUP BY payment_type
ORDER BY total_orders DESC;
 
 
-- ─────────────────────────────────────────
-- 7. ENTREGA POR ESTADO (GEOGRAFÍA)
-- ─────────────────────────────────────────
-- ¿En qué estados se entrega más rápido?
-- ¿Dónde hay más problemas de entrega tardía?
-- ─────────────────────────────────────────
SELECT
    c.customer_state                                            AS state,
    COUNT(DISTINCT f.order_id)                                  AS total_orders,
    ROUND(AVG(f.delivery_days_actual), 1)                       AS avg_delivery_days,
    ROUND(AVG(f.delivery_days_estimated), 1)                    AS avg_estimated_days,
    ROUND(
        100.0 * SUM(CASE WHEN f.delivered_on_time = 1 THEN 1 ELSE 0 END)
        / COUNT(*), 1
    )                                                           AS pct_on_time
FROM fact_orders f
JOIN dim_customers c ON f.customer_id = c.customer_id
WHERE f.order_status  = 'delivered'
  AND f.delivery_days_actual IS NOT NULL
GROUP BY c.customer_state
ORDER BY total_orders DESC;
 
 
-- ─────────────────────────────────────────
-- 8. RINGRESO ACUMULADO EN EL AÑO (Window Function: SUM OVER)
-- ─────────────────────────────────────────
-- ¿Cómo va el acumulado de ventas mes a mes?
-- Útil para gráfico de área en Power BI.
-- ─────────────────────────────────────────
WITH monthly AS (
    SELECT
        purchase_year,
        purchase_month,
        ROUND(SUM(total_revenue), 2)                            AS monthly_revenue
    FROM fact_orders
    WHERE order_status = 'delivered'
    GROUP BY purchase_year, purchase_month
)
SELECT
    purchase_year,
    purchase_month,
    monthly_revenue,
    SUM(monthly_revenue) OVER (
        PARTITION BY purchase_year
        ORDER BY purchase_month
        ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
    )                                                           AS cumulative_revenue
FROM monthly
ORDER BY purchase_year, purchase_month;
 
 
-- ─────────────────────────────────────────
-- 9. SEGMENTACIÓN DE CLIENTES POR LTV
--    (Window Function: NTILE)
-- ─────────────────────────────────────────
-- Divide los clientes en 4 segmentos según su valor total.
-- Segmento 4 = clientes VIP (top 25% de gasto)
-- ─────────────────────────────────────────
WITH customer_value AS (
    SELECT
        f.customer_id,
        c.customer_state,
        c.customer_city,
        COUNT(DISTINCT f.order_id)                              AS total_orders,
        ROUND(SUM(f.total_revenue), 2)                          AS lifetime_value,
        ROUND(AVG(f.total_revenue), 2)                          AS avg_order_value
    FROM fact_orders f
    JOIN dim_customers c ON f.customer_id = c.customer_id
    WHERE f.order_status = 'delivered'
    GROUP BY f.customer_id, c.customer_state, c.customer_city
)
SELECT
    customer_id,
    customer_state,
    customer_city,
    total_orders,
    lifetime_value,
    avg_order_value,
    NTILE(4) OVER (ORDER BY lifetime_value)                     AS ltv_segment
FROM customer_value
ORDER BY lifetime_value DESC
LIMIT 50;
 
 
-- ─────────────────────────────────────────
-- 10. ANÁLISIS DE COHORTES
-- ─────────────────────────────────────────
-- Agrupa clientes por su mes de primera compra.
-- Mide cuántos volvieron a comprar (retención).
-- ─────────────────────────────────────────
WITH first_purchase AS (
    SELECT
        customer_id,
        DATE_FORMAT(
            MIN(order_purchase_timestamp), '%Y-%m'
        )                                                       AS cohort_month
    FROM fact_orders
    WHERE order_status = 'delivered'
    GROUP BY customer_id
),
orders_with_cohort AS (
    SELECT
        f.customer_id,
        fp.cohort_month,
        DATE_FORMAT(f.order_purchase_timestamp, '%Y-%m')        AS order_month
    FROM fact_orders f
    JOIN first_purchase fp ON f.customer_id = fp.customer_id
    WHERE f.order_status = 'delivered'
)
SELECT
    cohort_month,
    COUNT(DISTINCT customer_id)                                 AS cohort_size,
    COUNT(DISTINCT CASE
        WHEN order_month = cohort_month THEN customer_id
    END)                                                        AS first_purchase,
    COUNT(DISTINCT CASE
        WHEN order_month > cohort_month THEN customer_id
    END)                                                        AS returning_customers,
    ROUND(
        100.0 * COUNT(DISTINCT CASE
            WHEN order_month > cohort_month THEN customer_id
        END) / COUNT(DISTINCT customer_id),
    1)                                                          AS retention_pct
FROM orders_with_cohort
GROUP BY cohort_month
ORDER BY cohort_month;


-- ─────────────────────────────────────────
-- 11. REVIEW PROMEDIO POR CATEGORÍA
-- ─────────────────────────────────────────
-- ¿Qué categorías tienen clientes más satisfechos?
-- ─────────────────────────────────────────
SELECT
    p.category_en                           AS category,
    COUNT(DISTINCT oi.order_id)             AS total_orders,
    ROUND(AVG(f.review_score), 2)           AS avg_review,
    ROUND(SUM(oi.revenue), 2)               AS total_revenue
FROM stg_order_items oi
JOIN dim_products p  ON oi.product_id = p.product_id
JOIN fact_orders  f  ON oi.order_id   = f.order_id
WHERE f.order_status = 'delivered'
  AND p.category_en  <> 'unknown'
  AND f.review_score IS NOT NULL
GROUP BY p.category_en
HAVING total_orders >= 100
ORDER BY avg_review DESC
LIMIT 10;
