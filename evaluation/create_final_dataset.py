import json
from pathlib import Path
from textwrap import dedent

questions = []

def add(id, category, difficulty, question, columns, sql,
        ordered=False, known=None):

    questions.append({
        "id": id,
        "category": category,
        "difficulty": difficulty,
        "question": question,
        "expected_columns": columns.split(","),
        "ground_truth_sql": dedent(sql).strip(),
        "order_sensitive": ordered,
        "known_answer": known
    })


# ==========================================
# A: AGGREGATION AND FILTERING
# ==========================================

add("FA01", "aggregation", "easy",
    "What is the total quantity recorded across all order items?",
    "total_quantity",
    """
    SELECT SUM(quantity) AS total_quantity
    FROM order_items;
    """)

add("FA02", "aggregation", "easy",
    "What is the average recorded unit price across all order items, rounded to two decimal places?",
    "average_price",
    """
    SELECT ROUND(AVG(price), 2) AS average_price
    FROM order_items;
    """)

add("FA03", "aggregation", "easy",
    "How many registered customers are there in each country?",
    "country,customer_count",
    """
    SELECT country, COUNT(*) AS customer_count
    FROM customers
    GROUP BY country;
    """)

add("FA04", "aggregation", "easy",
    "How many products belong to each product category?",
    "category,product_count",
    """
    SELECT category, COUNT(*) AS product_count
    FROM products
    GROUP BY category;
    """)

add("FA05", "aggregation", "easy",
    "How many orders were placed in each calendar quarter of 2024?",
    "quarter,order_count",
    """
    SELECT QUARTER(order_date) AS quarter,
           COUNT(*) AS order_count
    FROM orders
    WHERE order_date >= '2024-01-01'
      AND order_date < '2025-01-01'
    GROUP BY QUARTER(order_date);
    """)

add("FA06", "aggregation", "easy",
    "How many orders were cancelled during the first six months of 2024?",
    "cancelled_orders",
    """
    SELECT COUNT(*) AS cancelled_orders
    FROM orders
    WHERE status = 'Cancelled'
      AND order_date >= '2024-01-01'
      AND order_date < '2024-07-01';
    """)

add("FA07", "aggregation", "easy",
    "How many order item records have a quantity of at least four?",
    "item_count",
    """
    SELECT COUNT(*) AS item_count
    FROM order_items
    WHERE quantity >= 4;
    """)

add("FA08", "aggregation", "easy",
    "What is the maximum recorded unit price for each quantity value?",
    "quantity,maximum_price",
    """
    SELECT quantity, MAX(price) AS maximum_price
    FROM order_items
    GROUP BY quantity;
    """)

add("FA09", "aggregation", "medium",
    "For each order status, count orders placed during October 2024.",
    "status,order_count",
    """
    SELECT status, COUNT(*) AS order_count
    FROM orders
    WHERE order_date >= '2024-10-01'
      AND order_date < '2024-11-01'
    GROUP BY status;
    """)

add("FA10", "aggregation", "medium",
    "How many distinct calendar days had at least one completed order?",
    "active_days",
    """
    SELECT COUNT(DISTINCT DATE(order_date)) AS active_days
    FROM orders
    WHERE status = 'Completed';
    """)


# ==========================================
# B: MULTI-TABLE JOINS
# ==========================================

add("FB01", "joins", "medium",
    "How many distinct customers placed completed orders in each country?",
    "country,customer_count",
    """
    SELECT c.country,
           COUNT(DISTINCT o.customer_id) AS customer_count
    FROM customers c
    LEFT JOIN orders o
      ON c.customer_id = o.customer_id
     AND o.status = 'Completed'
    GROUP BY c.country;
    """)

add("FB02", "joins", "medium",
    "How many distinct orders of any status contain at least one Skin product?",
    "order_count",
    """
    SELECT COUNT(DISTINCT oi.order_id) AS order_count
    FROM order_items oi
    JOIN products p ON p.product_id = oi.product_id
    WHERE p.category = 'Skin';
    """)

add("FB03", "joins", "medium",
    "How many distinct products appear in orders placed by customers from Italy, regardless of order status?",
    "product_count",
    """
    SELECT COUNT(DISTINCT oi.product_id) AS product_count
    FROM customers c
    JOIN orders o ON c.customer_id = o.customer_id
    JOIN order_items oi ON o.order_id = oi.order_id
    WHERE c.country = 'Italy';
    """)

add("FB04", "joins", "medium",
    "What is the total recorded quantity in completed orders for each product category?",
    "category,total_quantity",
    """
    SELECT p.category, SUM(oi.quantity) AS total_quantity
    FROM products p
    JOIN order_items oi ON p.product_id = oi.product_id
    JOIN orders o ON oi.order_id = o.order_id
    WHERE o.status = 'Completed'
    GROUP BY p.category;
    """)

add("FB05", "joins", "medium",
    "How many distinct returned orders were placed by customers in each country?",
    "country,returned_orders",
    """
    SELECT c.country,
           COUNT(DISTINCT o.order_id) AS returned_orders
    FROM customers c
    LEFT JOIN orders o
      ON c.customer_id = o.customer_id
     AND o.status = 'Returned'
    GROUP BY c.country;
    """)

add("FB06", "joins", "medium",
    "What is the recorded value of cancelled and returned orders combined for each product category?",
    "category,recorded_value",
    """
    SELECT p.category,
           SUM(oi.quantity * oi.price) AS recorded_value
    FROM products p
    JOIN order_items oi ON p.product_id = oi.product_id
    JOIN orders o ON oi.order_id = o.order_id
    WHERE o.status IN ('Cancelled', 'Returned')
    GROUP BY p.category;
    """)

add("FB07", "joins", "medium",
    "For each product category, how many distinct customers purchased products through completed orders?",
    "category,customer_count",
    """
    SELECT p.category,
           COUNT(DISTINCT o.customer_id) AS customer_count
    FROM products p
    JOIN order_items oi ON p.product_id = oi.product_id
    JOIN orders o ON oi.order_id = o.order_id
    WHERE o.status = 'Completed'
    GROUP BY p.category;
    """)

add("FB08", "joins", "medium",
    "For each country, count distinct orders that contain recorded order items, regardless of status.",
    "country,orders_with_items",
    """
    SELECT c.country,
           COUNT(DISTINCT oi.order_id) AS orders_with_items
    FROM customers c
    LEFT JOIN orders o ON c.customer_id = o.customer_id
    LEFT JOIN order_items oi ON o.order_id = oi.order_id
    GROUP BY c.country;
    """)

add("FB09", "joins", "medium",
    "What is the average recorded unit price of products in each category across all order item records, rounded to two decimals?",
    "category,average_price",
    """
    SELECT p.category,
           ROUND(AVG(oi.price), 2) AS average_price
    FROM products p
    JOIN order_items oi ON p.product_id = oi.product_id
    GROUP BY p.category;
    """)

add("FB10", "joins", "medium",
    "For each country, calculate the total recorded quantity purchased through completed orders.",
    "country,total_quantity",
    """
    SELECT c.country, SUM(oi.quantity) AS total_quantity
    FROM customers c
    JOIN orders o ON c.customer_id = o.customer_id
    JOIN order_items oi ON o.order_id = oi.order_id
    WHERE o.status = 'Completed'
    GROUP BY c.country;
    """)


# ==========================================
# C: SUBQUERIES AND CTES
# ==========================================

add("FC01", "subqueries_cte", "medium",
    "How many products have never appeared in any order item record?",
    "product_count",
    """
    SELECT COUNT(*) AS product_count
    FROM products p
    WHERE NOT EXISTS (
        SELECT 1 FROM order_items oi
        WHERE oi.product_id = p.product_id
    );
    """)

add("FC02", "subqueries_cte", "hard",
    "How many customers have placed orders but none of their orders contain any recorded items?",
    "customer_count",
    """
    SELECT COUNT(*) AS customer_count
    FROM customers c
    WHERE EXISTS (
        SELECT 1 FROM orders o
        WHERE o.customer_id = c.customer_id
    )
    AND NOT EXISTS (
        SELECT 1
        FROM orders o
        JOIN order_items oi ON o.order_id = oi.order_id
        WHERE o.customer_id = c.customer_id
    );
    """)

add("FC03", "subqueries_cte", "hard",
    "How many distinct products appear in both completed and returned orders?",
    "product_count",
    """
    SELECT COUNT(*) AS product_count
    FROM (
        SELECT oi.product_id
        FROM order_items oi
        JOIN orders o ON oi.order_id = o.order_id
        WHERE o.status IN ('Completed', 'Returned')
        GROUP BY oi.product_id
        HAVING COUNT(DISTINCT o.status) = 2
    ) t;
    """)

add("FC04", "subqueries_cte", "hard",
    "How many customers have purchased products from every existing product category through completed orders?",
    "customer_count",
    """
    SELECT COUNT(*) AS customer_count
    FROM (
        SELECT o.customer_id
        FROM orders o
        JOIN order_items oi ON o.order_id = oi.order_id
        JOIN products p ON oi.product_id = p.product_id
        WHERE o.status = 'Completed'
        GROUP BY o.customer_id
        HAVING COUNT(DISTINCT p.category) = (
            SELECT COUNT(DISTINCT category)
            FROM products
        )
    ) t;
    """, known=[[92]])

add("FC05", "subqueries_cte", "hard",
    "How many products have appeared in orders from customers belonging to exactly one country, regardless of order status?",
    "product_count",
    """
    SELECT COUNT(*) AS product_count
    FROM (
        SELECT oi.product_id
        FROM order_items oi
        JOIN orders o ON oi.order_id = o.order_id
        JOIN customers c ON o.customer_id = c.customer_id
        GROUP BY oi.product_id
        HAVING COUNT(DISTINCT c.country) = 1
    ) t;
    """)

add("FC06", "subqueries_cte", "medium",
    "How many registered customers have at least three completed orders?",
    "customer_count",
    """
    SELECT COUNT(*) AS customer_count
    FROM (
        SELECT customer_id
        FROM orders
        WHERE status = 'Completed'
        GROUP BY customer_id
        HAVING COUNT(*) >= 3
    ) t;
    """, known=[[140]])

add("FC07", "subqueries_cte", "hard",
    "How many customers have total recorded completed spending of at least 2000?",
    "customer_count",
    """
    SELECT COUNT(*) AS customer_count
    FROM (
        SELECT o.customer_id
        FROM orders o
        JOIN order_items oi ON o.order_id = oi.order_id
        WHERE o.status = 'Completed'
        GROUP BY o.customer_id
        HAVING SUM(oi.quantity * oi.price) >= 2000
    ) t;
    """, known=[[45]])

add("FC08", "subqueries_cte", "hard",
    "How many orders contain products from at least three distinct categories, regardless of order status?",
    "order_count",
    """
    SELECT COUNT(*) AS order_count
    FROM (
        SELECT oi.order_id
        FROM order_items oi
        JOIN products p ON oi.product_id = p.product_id
        GROUP BY oi.order_id
        HAVING COUNT(DISTINCT p.category) >= 3
    ) t;
    """)

add("FC09", "subqueries_cte", "hard",
    "How many registered customers placed at least one completed order and at least one cancelled order?",
    "customer_count",
    """
    SELECT COUNT(*) AS customer_count
    FROM (
        SELECT customer_id
        FROM orders
        WHERE status IN ('Completed', 'Cancelled')
        GROUP BY customer_id
        HAVING COUNT(DISTINCT status) = 2
    ) t;
    """)

add("FC10", "subqueries_cte", "hard",
    "How many orders containing recorded items have a total recorded value greater than the average value of all orders containing items, regardless of status?",
    "order_count",
    """
    WITH order_values AS (
        SELECT order_id,
               SUM(quantity * price) AS order_value
        FROM order_items
        GROUP BY order_id
    )
    SELECT COUNT(*) AS order_count
    FROM order_values
    WHERE order_value > (
        SELECT AVG(order_value)
        FROM order_values
    );
    """)


# ==========================================
# D: WINDOW FUNCTIONS
# ==========================================

add("FD01", "window_functions", "hard",
    "For each month of 2024, return the month as YYYY-MM, recorded completed revenue and cumulative completed revenue from January onward. Include months without revenue as zero.",
    "month,revenue,cumulative_revenue",
    """
    WITH RECURSIVE months AS (
        SELECT CAST('2024-01-01' AS DATE) AS month_start
        UNION ALL
        SELECT DATE_ADD(month_start, INTERVAL 1 MONTH)
        FROM months
        WHERE month_start < '2024-12-01'
    ),
    monthly AS (
        SELECT m.month_start,
               COALESCE(SUM(oi.quantity * oi.price), 0) AS revenue
        FROM months m
        LEFT JOIN orders o
          ON o.order_date >= m.month_start
         AND o.order_date < DATE_ADD(m.month_start, INTERVAL 1 MONTH)
         AND o.status = 'Completed'
        LEFT JOIN order_items oi ON o.order_id = oi.order_id
        GROUP BY m.month_start
    )
    SELECT DATE_FORMAT(month_start, '%Y-%m') AS month,
           revenue,
           SUM(revenue) OVER (ORDER BY month_start)
               AS cumulative_revenue
    FROM monthly
    ORDER BY month_start;
    """, ordered=True)

add("FD02", "window_functions", "hard",
    "For each product category, return the product IDs with the highest recorded completed revenue, including ties, and their revenue. Consider only products with completed item records.",
    "category,product_id,revenue",
    """
    WITH totals AS (
        SELECT p.category, p.product_id,
               SUM(oi.quantity * oi.price) AS revenue
        FROM products p
        JOIN order_items oi ON p.product_id = oi.product_id
        JOIN orders o ON oi.order_id = o.order_id
        WHERE o.status = 'Completed'
        GROUP BY p.category, p.product_id
    ),
    ranked AS (
        SELECT *,
               DENSE_RANK() OVER (
                   PARTITION BY category
                   ORDER BY revenue DESC
               ) AS revenue_rank
        FROM totals
    )
    SELECT category, product_id, revenue
    FROM ranked
    WHERE revenue_rank = 1;
    """)

add("FD03", "window_functions", "hard",
    "How many customers had a cancelled first order? Resolve same-date ties using ascending order ID.",
    "customer_count",
    """
    WITH ranked AS (
        SELECT customer_id, status,
               ROW_NUMBER() OVER (
                   PARTITION BY customer_id
                   ORDER BY order_date, order_id
               ) AS rn
        FROM orders
    )
    SELECT COUNT(*) AS customer_count
    FROM ranked
    WHERE rn = 1 AND status = 'Cancelled';
    """)

add("FD04", "window_functions", "hard",
    "How many customers had a completed second order? Rank all orders by order date and then ascending order ID.",
    "customer_count",
    """
    WITH ranked AS (
        SELECT customer_id, status,
               ROW_NUMBER() OVER (
                   PARTITION BY customer_id
                   ORDER BY order_date, order_id
               ) AS rn
        FROM orders
    )
    SELECT COUNT(*) AS customer_count
    FROM ranked
    WHERE rn = 2 AND status = 'Completed';
    """)

add("FD05", "window_functions", "hard",
    "For customers with at least two orders, return customer ID and calendar days between their first and second orders of any status. Resolve same-date ties by ascending order ID.",
    "customer_id,days_between",
    """
    WITH ranked AS (
        SELECT customer_id, order_date,
               ROW_NUMBER() OVER (
                   PARTITION BY customer_id
                   ORDER BY order_date, order_id
               ) AS rn,
               LAG(order_date) OVER (
                   PARTITION BY customer_id
                   ORDER BY order_date, order_id
               ) AS previous_date
        FROM orders
    )
    SELECT customer_id,
           DATEDIFF(order_date, previous_date) AS days_between
    FROM ranked
    WHERE rn = 2;
    """)

add("FD06", "window_functions", "hard",
    "Return the top three distinct completed revenue ranks of customers within each country, including ties. Return country, customer ID, revenue and dense rank. Include only customers with completed item records.",
    "country,customer_id,revenue,revenue_rank",
    """
    WITH totals AS (
        SELECT c.country, c.customer_id,
               SUM(oi.quantity * oi.price) AS revenue
        FROM customers c
        JOIN orders o ON c.customer_id = o.customer_id
        JOIN order_items oi ON o.order_id = oi.order_id
        WHERE o.status = 'Completed'
        GROUP BY c.country, c.customer_id
    ),
    ranked AS (
        SELECT *,
               DENSE_RANK() OVER (
                   PARTITION BY country
                   ORDER BY revenue DESC
               ) AS revenue_rank
        FROM totals
    )
    SELECT country, customer_id, revenue, revenue_rank
    FROM ranked
    WHERE revenue_rank <= 3;
    """)

add("FD07", "window_functions", "hard",
    "Return the minimum number of customers needed to contribute at least 80 percent of total recorded completed revenue. Rank customers by revenue descending and customer ID ascending.",
    "customer_count",
    """
    WITH totals AS (
        SELECT o.customer_id,
               SUM(oi.quantity * oi.price) AS revenue
        FROM orders o
        JOIN order_items oi ON o.order_id = oi.order_id
        WHERE o.status = 'Completed'
        GROUP BY o.customer_id
    ),
    ranked AS (
        SELECT ROW_NUMBER() OVER (
                   ORDER BY revenue DESC, customer_id
               ) AS rn,
               SUM(revenue) OVER (
                   ORDER BY revenue DESC, customer_id
                   ROWS UNBOUNDED PRECEDING
               ) AS cumulative_revenue,
               SUM(revenue) OVER () AS total_revenue
        FROM totals
    )
    SELECT MIN(rn) AS customer_count
    FROM ranked
    WHERE cumulative_revenue >= 0.8 * total_revenue;
    """)

add("FD08", "window_functions", "hard",
    "For each observed calendar month of 2024, return YYYY-MM, completed order count and its percentage change from the previous observed month, rounded to two decimals. January growth should be NULL.",
    "month,completed_orders,growth_pct",
    """
    WITH monthly AS (
        SELECT DATE_FORMAT(order_date, '%Y-%m') AS month,
               COUNT(*) AS completed_orders
        FROM orders
        WHERE status = 'Completed'
          AND order_date >= '2024-01-01'
          AND order_date < '2025-01-01'
        GROUP BY DATE_FORMAT(order_date, '%Y-%m')
    ),
    previous AS (
        SELECT *,
               LAG(completed_orders) OVER (
                   ORDER BY month
               ) AS previous_count
        FROM monthly
    )
    SELECT month, completed_orders,
           ROUND(
               100.0 * (completed_orders - previous_count)
               / NULLIF(previous_count, 0), 2
           ) AS growth_pct
    FROM previous
    ORDER BY month;
    """, ordered=True)

add("FD09", "window_functions", "hard",
    "Return the five products with the highest total recorded quantity across all statuses. Return product ID, total quantity and sequential rank. Break ties by ascending product ID.",
    "product_id,total_quantity,product_rank",
    """
    WITH totals AS (
        SELECT product_id,
               SUM(quantity) AS total_quantity
        FROM order_items
        GROUP BY product_id
    ),
    ranked AS (
        SELECT *,
               ROW_NUMBER() OVER (
                   ORDER BY total_quantity DESC, product_id
               ) AS product_rank
        FROM totals
    )
    SELECT product_id, total_quantity, product_rank
    FROM ranked
    WHERE product_rank <= 5
    ORDER BY product_rank;
    """, ordered=True)

add("FD10", "window_functions", "hard",
    "For each country, return the customer with the highest number of completed orders, including ties. Return country, customer ID and completed order count.",
    "country,customer_id,completed_orders",
    """
    WITH totals AS (
        SELECT c.country, c.customer_id,
               COUNT(*) AS completed_orders
        FROM customers c
        JOIN orders o ON c.customer_id = o.customer_id
        WHERE o.status = 'Completed'
        GROUP BY c.country, c.customer_id
    ),
    ranked AS (
        SELECT *,
               DENSE_RANK() OVER (
                   PARTITION BY country
                   ORDER BY completed_orders DESC
               ) AS rn
        FROM totals
    )
    SELECT country, customer_id, completed_orders
    FROM ranked
    WHERE rn = 1;
    """)


# ==========================================
# E: ADVANCED BUSINESS KPIS
# ==========================================

add("FE01", "business_kpi", "hard",
    "Calculate the percentage of customers with at least two orders of any status among customers who have placed at least one order. Round to two decimals.",
    "repeat_customer_rate",
    """
    WITH counts AS (
        SELECT customer_id, COUNT(*) AS order_count
        FROM orders
        GROUP BY customer_id
    )
    SELECT ROUND(
        100.0 * SUM(order_count >= 2)
        / NULLIF(COUNT(*), 0), 2
    ) AS repeat_customer_rate
    FROM counts;
    """)

add("FE02", "business_kpi", "medium",
    "For each country, calculate the percentage of registered customers who have placed at least one order of any status. Round to two decimals.",
    "country,customer_rate",
    """
    SELECT c.country,
           ROUND(
               100.0 * COUNT(DISTINCT o.customer_id)
               / NULLIF(COUNT(DISTINCT c.customer_id), 0), 2
           ) AS customer_rate
    FROM customers c
    LEFT JOIN orders o ON c.customer_id = o.customer_id
    GROUP BY c.country;
    """)

add("FE03", "business_kpi", "medium",
    "For each country, calculate returned orders as a percentage of all orders placed by customers in that country. Round to two decimals.",
    "country,return_rate",
    """
    SELECT c.country,
           ROUND(
               100.0 * SUM(o.status = 'Returned')
               / NULLIF(COUNT(o.order_id), 0), 2
           ) AS return_rate
    FROM customers c
    LEFT JOIN orders o ON c.customer_id = o.customer_id
    GROUP BY c.country;
    """)

add("FE04", "business_kpi", "hard",
    "For each observed month, return YYYY-MM and the percentage of completed orders containing recorded items among all completed orders. Round to two decimals.",
    "month,completeness_rate",
    """
    SELECT DATE_FORMAT(o.order_date, '%Y-%m') AS month,
           ROUND(
               100.0 * COUNT(DISTINCT oi.order_id)
               / NULLIF(COUNT(DISTINCT o.order_id), 0), 2
           ) AS completeness_rate
    FROM orders o
    LEFT JOIN order_items oi ON o.order_id = oi.order_id
    WHERE o.status = 'Completed'
    GROUP BY DATE_FORMAT(o.order_date, '%Y-%m');
    """)

add("FE05", "business_kpi", "hard",
    "For each country, calculate total recorded completed revenue per registered customer, including customers without orders. Round to two decimals.",
    "country,revenue_per_customer",
    """
    SELECT c.country,
           ROUND(
               COALESCE(SUM(oi.quantity * oi.price), 0)
               / NULLIF(COUNT(DISTINCT c.customer_id), 0), 2
           ) AS revenue_per_customer
    FROM customers c
    LEFT JOIN orders o
      ON c.customer_id = o.customer_id
     AND o.status = 'Completed'
    LEFT JOIN order_items oi ON o.order_id = oi.order_id
    GROUP BY c.country;
    """)

add("FE06", "business_kpi", "hard",
    "What percentage of total recorded completed revenue comes from the top ten customers by completed revenue? Break ties by ascending customer ID and round to two decimals.",
    "revenue_share",
    """
    WITH totals AS (
        SELECT o.customer_id,
               SUM(oi.quantity * oi.price) AS revenue
        FROM orders o
        JOIN order_items oi ON o.order_id = oi.order_id
        WHERE o.status = 'Completed'
        GROUP BY o.customer_id
    ),
    ranked AS (
        SELECT *,
               ROW_NUMBER() OVER (
                   ORDER BY revenue DESC, customer_id
               ) AS rn
        FROM totals
    )
    SELECT ROUND(
        100.0 * SUM(CASE WHEN rn <= 10 THEN revenue ELSE 0 END)
        / NULLIF(SUM(revenue), 0), 2
    ) AS revenue_share
    FROM ranked;
    """)

add("FE07", "business_kpi", "hard",
    "What percentage of recorded completed revenue comes from customers with at least two completed orders, including completed orders without recorded items when determining eligibility? Round to two decimals.",
    "repeat_revenue_share",
    """
    WITH eligible AS (
        SELECT customer_id
        FROM orders
        WHERE status = 'Completed'
        GROUP BY customer_id
        HAVING COUNT(*) >= 2
    )
    SELECT ROUND(
        100.0 * SUM(
            CASE WHEN e.customer_id IS NOT NULL
                 THEN oi.quantity * oi.price ELSE 0 END
        ) / NULLIF(SUM(oi.quantity * oi.price), 0), 2
    ) AS repeat_revenue_share
    FROM orders o
    JOIN order_items oi ON o.order_id = oi.order_id
    LEFT JOIN eligible e ON o.customer_id = e.customer_id
    WHERE o.status = 'Completed';
    """)

add("FE08", "business_kpi", "hard",
    "For each country, calculate the average calendar days between customer registration and their first completed order on or after registration. Exclude customers without such orders and round to two decimals.",
    "country,average_activation_days",
    """
    WITH first_completed AS (
        SELECT c.customer_id, c.country, c.signup_date,
               MIN(o.order_date) AS first_completed_date
        FROM customers c
        JOIN orders o ON c.customer_id = o.customer_id
        WHERE o.status = 'Completed'
          AND o.order_date >= c.signup_date
        GROUP BY c.customer_id, c.country, c.signup_date
    )
    SELECT country,
           ROUND(AVG(DATEDIFF(
               first_completed_date, signup_date
           )), 2) AS average_activation_days
    FROM first_completed
    GROUP BY country;
    """)

add("FE09", "business_kpi", "medium",
    "How many calendar days in the leap year 2024 had no orders of any status?",
    "inactive_days",
    """
    SELECT 366 - COUNT(DISTINCT DATE(order_date))
           AS inactive_days
    FROM orders
    WHERE order_date >= '2024-01-01'
      AND order_date < '2025-01-01';
    """, known=[[23]])

add("FE10", "business_kpi", "hard",
    "Calculate the percentage of customers with at least one completed order who purchased from at least three distinct product categories through completed orders. Include customers whose completed orders have no items in the denominator. Round to two decimals.",
    "engagement_rate",
    """
    WITH engagement AS (
        SELECT o.customer_id,
               COUNT(DISTINCT p.category) AS categories
        FROM orders o
        LEFT JOIN order_items oi ON o.order_id = oi.order_id
        LEFT JOIN products p ON oi.product_id = p.product_id
        WHERE o.status = 'Completed'
        GROUP BY o.customer_id
    )
    SELECT ROUND(
        100.0 * SUM(categories >= 3)
        / NULLIF(COUNT(*), 0), 2
    ) AS engagement_rate
    FROM engagement;
    """)


# ==========================================
# SAVE DATASET
# ==========================================

from collections import Counter

assert len(questions) == 50
assert len({q["id"] for q in questions}) == 50
assert all(
    count == 10
    for count in Counter(
        q["category"] for q in questions
    ).values()
)

path = Path("evaluation/datasets/final_questions.json")

path.write_text(
    json.dumps(questions, indent=2, ensure_ascii=False)
)

print("FINAL DATASET CREATED")
print("Total questions:", len(questions))

print("\nCategory distribution:")
for category, count in Counter(
    q["category"] for q in questions
).items():
    print(category, count)

print("\nDifficulty distribution:")
for difficulty, count in Counter(
    q["difficulty"] for q in questions
).items():
    print(difficulty, count)

print("\nSaved:", path)
