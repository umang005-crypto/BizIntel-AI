# Database Schema Context

BizIntel AI uses MySQL.

## customers

- customer_id: primary key and unique customer identifier
- country: customer country
- signup_date: customer registration date

## products

- product_id: primary key and unique product identifier
- product_name: descriptive product name
- category: product category

## orders

- order_id: primary key and unique order identifier
- customer_id: foreign key referencing customers
- order_date: date of order
- status: order status

Observed order statuses in the profiled dataset:

- Completed
- Cancelled
- Returned

Pending was not observed in the profiled dataset.
Observed values are not necessarily exhaustive schema constraints.

## order_items

- item_id: primary key and unique item record identifier
- order_id: foreign key referencing orders
- product_id: foreign key referencing products
- quantity: recorded item quantity
- price: recorded unit price

## Relationships

- customers.customer_id = orders.customer_id
- orders.order_id = order_items.order_id
- products.product_id = order_items.product_id

## Data Grain

- customers contains one row per registered customer.
- products contains one row per product.
- orders contains one row per order.
- order_items contains one row per recorded item entry.
- Multiple item entries may share the same order_id and product_id.
- Some customers have no orders.
- Some orders have no recorded items.
- Do not assume every parent record has a matching child record.

## Monetary Formula

Recorded item value = quantity * price.

Status filters and business definitions determine which
recorded values belong to a requested metric.

## Schema Authority

- The live MySQL schema is the primary source of truth.
- Retrieved documentation is supplementary.
- Never invent unavailable tables or columns.
- Do not assume historical row counts remain unchanged.
