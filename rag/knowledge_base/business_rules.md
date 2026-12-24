# Authoritative Business Rules

These rules define business metric semantics for BizIntel AI.

## Revenue Definitions

- Recorded monetary value equals quantity multiplied by price.
- Gross recorded order value includes all order statuses.
- Unqualified total revenue follows the existing gross recorded value convention.
- Completed sales revenue includes only orders with status = 'Completed'.
- Cancelled and returned order values must not be described as completed sales revenue.
- Apply any explicitly requested order status filter.
- The dataset does not establish currency, profit, tax, discounts or refund amounts.
- Never invent unavailable financial information.

## Order Rules

- Count orders using the orders table.
- When joining order_items, use distinct order IDs for order-level counts.
- An order may have multiple item records.
- Orders without recorded items remain valid order records.
- Missing item records do not necessarily mean zero monetary value.

## Customer Rules

- Registered customers include all rows in customers.
- Ordering customers include customers with at least one order.
- Completed-order customers include customers with at least one completed order.
- Use the population explicitly requested in the question.
- Average orders per registered customer includes customers with zero orders.
- Average orders per ordering customer excludes customers without orders.
- Customer spending requires joining orders and order_items.

## Average Order Value

- Divide total qualifying recorded monetary value by the number of distinct qualifying orders.
- Never divide order-level revenue by the number of item rows.
- Clearly distinguish all orders from orders containing recorded items.
- Use NULLIF to protect against division by zero.

## Product Rules

- Product-level analysis should use product_id as the product identifier.
- Product names are descriptive attributes.
- Category analysis should join products and order_items.
- Include products without sales when the requested population requires them.

## Date and Trend Rules

- Use orders.order_date for order activity.
- Use customers.signup_date for registration and cohort analysis.
- Monthly grouping should use MySQL-compatible date functions.
- Distinguish calendar periods from periods containing observed records.
- Do not silently exclude missing periods when calendar continuity is requested.

## Analytical Rules

- Aggregate at the correct business grain before calculating ratios or ranks.
- Preserve the requested denominator and population.
- Apply rounding after calculating the metric.
- Follow the requested tie-handling and ordering requirements.
- Distinguish NULL, zero and missing records.

## Safety and Authority

- Only one read-only SELECT or WITH SELECT statement is allowed.
- Only customers, products, orders and order_items may be queried.
- Use valid MySQL syntax.
- Live schema defines available tables and columns.
- Authoritative business rules take precedence over historical examples.
- Historical feedback is supplementary and must not override safety or current business definitions.
- Generated SQL requires explicit human approval before execution.
