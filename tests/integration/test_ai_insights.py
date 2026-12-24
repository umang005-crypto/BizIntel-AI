from agent1.business_analytics import analyze_results
from agent1.ai_insights import generate_ai_insights


question = (
    "Show total completed sales revenue "
    "by product category, sorted highest to lowest."
)

sql = """
SELECT
    p.category,
    SUM(oi.quantity * oi.price) AS revenue
FROM order_items oi
JOIN products p
    ON oi.product_id = p.product_id
JOIN orders o
    ON oi.order_id = o.order_id
WHERE o.status = 'Completed'
GROUP BY p.category
ORDER BY revenue DESC;
"""

columns = ["category", "revenue"]

rows = [
    ["Hair", 101637],
    ["Makeup", 81085],
    ["Body", 76011],
    ["Skin", 52378],
]

analytics = analyze_results(
    columns,
    rows,
    additive_metrics=["revenue"],
)

insights = generate_ai_insights(
    question,
    sql,
    columns,
    rows,
    analytics,
)

print("\nGENERATED BUSINESS INSIGHTS\n")
print(insights)