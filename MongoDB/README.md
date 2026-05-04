<style>
  .mermaid svg {
    max-height: 600px;
    width: auto;
    margin: 0 auto; 
    display: block;
  }
</style>
# **Project #2 - MongoDB / Document Stores**
## **Big Data Management Systems**
> **Ανθίππη Φατσέα** 3190209<br/>

---

## **1. Introduction and Setup**

This project involves designing a MongoDB database for an e-commerce platform named ShopNest. The database consists of four collections: `customers`, `products`, `orders`, and `vendors`. Ι executed various operations including data generation, schema validation, indexing, complex querying, and advanced aggregation pipelines.

```mermaid
erDiagram
    CUSTOMERS ||--o{ ORDERS : "has (customer_id)"
    VENDORS ||--o{ PRODUCTS : "supplies (vendor_id)"
    PRODUCTS ||--o{ ORDERS : "include in items (product_id)"

    CUSTOMERS {
        ObjectId _id
        String email "unique"
        String name
        Object address "city, country"
        String tier "bronze/silver/gold"
        Date joined_at
    }

    VENDORS {
        ObjectId _id
        String name
        String email
    }

    PRODUCTS {
        ObjectId _id
        String sku "unique"
        String name
        String category
        ObjectId vendor_id "Ref: vendors._id"
        NumberDecimal price
        NumberInt stock
        Object ratings "average, count"
        Array tags
        Date created_at
    }

    ORDERS {
        ObjectId _id
        ObjectId customer_id "Ref: customers._id"
        String status "pending/shipped/delivered/cancelled"
        Array items "Embedded (product_id, sku, name, qty, unit_price)"
        NumberDecimal total
        Date created_at
    }
```

### Environment
- **Database:** MongoDB Community Server 8.2.7 (Running via Docker)
- **Shell:** MongoDB Shell (mongosh) 2.8.2
- **IDE:** Visual Studio Code

---

## **2. Database Architecture and Operations**
### Justification for embedding order items

Embedding order line items within the `orders` document is the optimal design choice due to the high **read-to-write ratio** of order retrievals. When a user or application views an order, they almost always need to see the purchased items simultaneously. Embedding allows the database to fetch the entire order payload in a single read operation, significantly improving performance compared to joining a separate `order_items` collection. Regarding the **maximum document size concern**, MongoDB's 16MB limit is practically impossible to exceed in this e-commerce context, as even an exceptionally large order with hundreds of items would only consume a few kilobytes. However, **referencing** would be preferable in a scenario where order items needed to be frequently and independently updated (e.g., tracking complex individual shipping routes or statuses for each item separately), or if an order could theoretically contain tens of thousands of items, which would risk hitting the 16MB limit.

Before querying, i populated the database using a custom JavaScript file to generate randomized seed data, established appropriate indexes and performed bulk operations.

### Architecture diagram
Below is the visual representation of the database architecture, highlighting the relationship between collections and indexes.

```mermaid
graph LR
    subgraph Operations
        Op1[1. Insert Seed Data]
        Op2[2. Create Indexes]
        Op3[3. Conditional Insert]
        Op4[4. Bulk Price Update]
    end

    subgraph Database_Architecture
        direction TB
        Prod[(products)]
        Ord[(orders)]
        
        idx_sku([Unique Index: sku])
        idx_text([Text Index: name])
        idx_status([Index: status])
        idx_comp([Compound Index: customer_id, date])

        Prod --- idx_sku
        Prod --- idx_text
        Ord --- idx_status
        Ord --- idx_comp
    end

    Op1 -->|Populates| Prod
    Op1 -->|Populates| Ord
    
    Op2 -.->|Creates| idx_sku
    Op2 -.->|Creates| idx_comp
    Op2 -.->|Creates| idx_status
    Op2 -.->|Creates| idx_text
    
    Op3 -->|Checks via| idx_sku
    Op3 -->|Inserts| Prod
    
    Op4 -->|Updates| Prod

    classDef collection fill:#f9f,stroke:#333,stroke-width:2px;
    classDef index fill:#bbf,stroke:#333,stroke-width:1px,stroke-dasharray: 5 5;
    class Prod,Ord collection;
    class idx_sku,idx_text,idx_status,idx_comp index;
```
## **3. Queries**
### 3.1 Simple field filter + projection
This query retrieves the name, price, average rating, and tags of available books that have an average rating of 4.0 or higher, sorted from the lowest price to the highest.
```js
db.products.find(
    { category: "Books", "ratings.average": { $gte: 4.0 }, stock: { $gt: 0 } },
    { _id: 0, name: 1, price: 1, "ratings.average": 1, tags: 1 }
).sort({ price: 1 }).limit(3).pretty()
```
Output:
```json
[
  {
    name: 'Keyboard',
    price: Decimal128('28.02'),
    ratings: { average: 4.5 },
    tags: [ 'new-arrival', 'featured' ]
  },
  {
    name: 'Keyboard',
    price: Decimal128('39.25'),
    ratings: { average: 4.5 },
    tags: [ 'bestseller', 'clearance' ]
  },
  {
    name: 'Sneakers',
    price: Decimal128('58.94'),
    ratings: { average: 4.5 },
    tags: [ 'sale', 'bestseller' ]
  }
]
```
### 3.2 Array query operators
#### Finds all products that contain both the *"new-arrival" **and** "featured"* tags simultaneously.
---
```js
db.products.find(
    { tags: { $all: ["new-arrival", "featured"] } },
    { _id: 0, name: 1, tags: 1 }
).limit(3).pretty()
```
Output:
```json
[ { name: 'Keyboard', tags: [ 'new-arrival', 'featured' ] } ]
```
#### Finds products that have at least one of the tags *"clearance" **or** "sale"*.
---
```JavaScript
db.products.find(
    { tags: { $in: ["clearance", "sale"] } },
    { _id: 0, name: 1, tags: 1 }
).limit(3).pretty()
```
Output:

```JSON
[
  { name: 'Jacket', tags: [ 'clearance', 'sale' ] },
  { name: 'Novel', tags: [ 'sale' ] },
  { name: 'Monitor', tags: [ 'clearance' ] }
]
```
### 3.3 Full-text search
Performs a keyword search for "wireless headphones" using the text index, returning results ranked by their relevance score.

```JavaScript
db.products.find(
    { $text: { $search: "wireless headphones" } },
    { _id: 0, name: 1, price: 1, score: { $meta: "textScore" } }
).sort({ score: { $meta: "textScore" } }).limit(3).pretty()
```
Output:
```JSON
[
  {
    name: 'Wireless Headphones',
    price: Decimal128('106.51'),
    score: 1.5
  },
  {
    name: 'Wireless Headphones',
    price: Decimal128('108.56'),
    score: 1.5
  }
]
```
### 3.4 Nested document query
Returns the contact and address details of gold-tier customers residing specifically in Greece or Germany.

```JavaScript
db.customers.find(
    { "address.country": { $in: ["Greece", "Germany"] }, tier: "gold" },
    { _id: 0, name: 1, email: 1, address: 1 }
).limit(3).pretty()
```
Output:
```json
[
  {
    email: 'user0@example.com',
    name: 'Eirini',
    address: { city: 'Pyrgos', country: 'Greece' }
  },
  {
    email: 'user1@example.com',
    name: 'Thanos',
    address: { city: 'Florina', country: 'Germany' }
  },
  {
    email: 'user4@example.com',
    name: 'Danae',
    address: { city: 'Florina', country: 'Germany' }
  }
]
```
### 3.5 Query on embedded arrays
Locates orders containing at least one specific item whose quantity exceeds three units.

```JavaScript
db.orders.find(
    { items: { $elemMatch: { qty: { $gt: 3 } } } }
).limit(3).pretty()
```
Output:

```JSON
[
  {
    _id: ObjectId('69f725ee8a506ed8ec44babe'),
    customer_id: ObjectId('69f725ee8a506ed8ec44ba93'),
    status: 'shipped',
    items: [
      {
        product_id: ObjectId('69f725ee8a506ed8ec44baac'),
        sku: 'SNT-1017',
        name: 'Science Book',
        qty: 4,
        unit_price: Decimal128('33.38')
      }
    ],
    total: Decimal128('133.52'),
    created_at: ISODate('2026-05-03T10:39:42.478Z')
  }
]
```
### 3.6 Date range query
Filters for delivered orders placed within the last 30 days, sorted from the most recent to the oldest.

```JavaScript
let thirtyDaysAgo = new Date();
thirtyDaysAgo.setDate(thirtyDaysAgo.getDate() - 30);

db.orders.find({
    created_at: { $gte: thirtyDaysAgo },
    status: "delivered"
}).sort({ created_at: -1 }).limit(3).pretty()
```
Output:

```JSON
[
  {
    _id: ObjectId('69f725ee8a506ed8ec44bad6'),
    customer_id: ObjectId('69f725ee8a506ed8ec44ba95'),
    status: 'delivered',
    items: [
      {
        product_id: ObjectId('69f725ee8a506ed8ec44baa4'),
        sku: 'SNT-1009',
        name: 'Jacket',
        qty: 1,
        unit_price: Decimal128('40.04')
      }
    ],
    total: Decimal128('40.04'),
    created_at: ISODate('2026-05-03T10:39:42.486Z')
  },
  {
    _id: ObjectId('69f725ee8a506ed8ec44bace'),
    customer_id: ObjectId('69f725ee8a506ed8ec44ba98'),
    status: 'delivered',
    items: [
      {
        product_id: ObjectId('69f725ee8a506ed8ec44ba9c'),
        sku: 'SNT-1001',
        name: 'Keyboard',
        qty: 1,
        unit_price: Decimal128('28.02')
      }
    ],
    total: Decimal128('28.02'),
    created_at: ISODate('2026-05-03T10:39:42.482Z')
  },
  {
    _id: ObjectId('69f725ee8a506ed8ec44bacc'),
    customer_id: ObjectId('69f725ee8a506ed8ec44ba95'),
    status: 'delivered',
    items: [
      {
        product_id: ObjectId('69f725ee8a506ed8ec44ba9e'),
        sku: 'SNT-1003',
        name: 'Novel',
        qty: 1,
        unit_price: Decimal128('23.10')
      }
    ],
    total: Decimal128('23.10'),
    created_at: ISODate('2026-05-03T10:39:42.481Z')
  }
]
```
## **4. Aggregation**
### 4.1 Revenue by category
Calculates the total revenue and the number of unique products sold for each category, based on delivered orders.

```JavaScript
db.orders.aggregate([
  { $match: { status: "delivered" } },
  { $unwind: "$items" },
  { $lookup: {
      from: "products",
      localField: "items.product_id",
      foreignField: "_id",
      as: "product_details"
  }},
  { $unwind: "$product_details" },
  { $group: {
      _id: "$product_details.category",
      total_revenue: { $sum: { $multiply: ["$items.unit_price", "$items.qty"] } },
      products_sold: { $addToSet: "$items.product_id" }
  }},
  { $project: {
      _id: 0,
      category: "$_id",
      total_revenue: 1,
      products_sold: { $size: "$products_sold" }
  }},
  { $sort: { total_revenue: -1 } }
]).pretty()
```
Output:

```JSON
[
  {
    total_revenue: Decimal128('263.78'),
    category: 'Books',
    products_sold: 2
  },
  {
    total_revenue: Decimal128('240.68'),
    category: 'Home',
    products_sold: 2
  },
  {
    total_revenue: Decimal128('92.85'),
    category: 'Electronics',
    products_sold: 1
  },
  {
    total_revenue: Decimal128('40.04'),
    category: 'Clothing',
    products_sold: 1
  }
]
```
### 4.2 Customer lifetime value
Generates a top-10 customer list based on total spending, including their order frequency and average order value.

``` JavaScript
db.orders.aggregate([
  { $group: {
      _id: "$customer_id",
      total_orders: { $sum: 1 },
      total_spent: { $sum: { $cond: [{ $eq: ["$status", "delivered"] }, "$total", 0] } },
      avg_order_value: { $avg: "$total" }
  }},
  { $lookup: {
      from: "customers",
      localField: "_id",
      foreignField: "_id",
      as: "customer_info"
  }},
  { $unwind: "$customer_info" },
  { $project: {
      _id: 0,
      customer_name: "$customer_info.name",
      total_orders: 1,
      total_spent: 1,
      avg_order_value: { $round: ["$avg_order_value", 2] }
  }},
  { $sort: { total_spent: -1 } },
  { $limit: 10 }
]).pretty()
```
Output:

```JSON
[
  {
    total_orders: 5,
    total_spent: Decimal128('332.81'),
    customer_name: 'Myrto',
    avg_order_value: Decimal128('93.02')
  },
  {
    total_orders: 7,
    total_spent: Decimal128('217.58'),
    customer_name: 'Eirini',
    avg_order_value: Decimal128('130.05')
  },
  {
    total_orders: 2,
    total_spent: Decimal128('58.94'),
    customer_name: 'Giorgos',
    avg_order_value: Decimal128('60.78')
  },
  {
    total_orders: 1,
    total_spent: Decimal128('28.02'),
    customer_name: 'Maria',
    avg_order_value: Decimal128('28.02')
  },
  {
    total_orders: 4,
    total_spent: 0,
    customer_name: 'Thanos',
    avg_order_value: Decimal128('85.13')
  },
  {
    total_orders: 2,
    total_spent: 0,
    customer_name: 'Giorgos',
    avg_order_value: Decimal128('252.75')
  },
  {
    total_orders: 3,
    total_spent: 0,
    customer_name: 'Clio',
    avg_order_value: Decimal128('87.10')
  },
  {
    total_orders: 3,
    total_spent: 0,
    customer_name: 'Maria',
    avg_order_value: Decimal128('100.80')
  },
  {
    total_orders: 2,
    total_spent: 0,
    customer_name: 'Vangelis',
    avg_order_value: Decimal128('56.71')
  },
  {
    total_orders: 4,
    total_spent: 0,
    customer_name: 'Iris',
    avg_order_value: Decimal128('149.66')
  }
]
```
### 4.3 Monthly sales trend
Groups order data by month to analyze revenue trends, order counts, and average purchase values over time.

```JavaScript
db.orders.aggregate([
  { $group: {
      _id: { $dateToString: { format: "%Y-%m", date: "$created_at" } },
      total_revenue: { $sum: "$total" },
      number_of_orders: { $sum: 1 },
      avg_order_value: { $avg: "$total" }
  }},
  { $sort: { "_id": 1 } },
  { $project: {
      _id: 0,
      month: "$_id",
      total_revenue: 1,
      number_of_orders: 1,
      avg_order_value: { $round: ["$avg_order_value", 2] }
  }}
]).pretty()
```
Output:

```JSON
[
  {
    total_revenue: Decimal128('3940.85'),
    number_of_orders: 35,
    month: '2026-05',
    avg_order_value: Decimal128('112.60')
  }
]
```

```mermaid
xychart-beta
    title "monthly sales trend"
    x-axis ["2026-05"]
    y-axis "Revenue" 0 --> 4500
    bar [3941]
```
> *Note: The random seed script generated order dates that all fell within the same 30-day period. Therefore, the trend chart currently displays a single data point reflecting the entirety of the dataset.*

### 4.4 Vendor performance report
A comprehensive report joining vendors, products, and orders to analyze sales volume and revenue generated per vendor.

```JavaScript
db.orders.aggregate([
  { $match: { status: "delivered" } },
  { $unwind: "$items" },
  { $lookup: {
      from: "products",
      localField: "items.product_id",
      foreignField: "_id",
      as: "product_info"
  }},
  { $unwind: "$product_info" },
  { $lookup: {
      from: "vendors",
      localField: "product_info.vendor_id",
      foreignField: "_id",
      as: "vendor_info"
  }},
  { $unwind: "$vendor_info" },
  { $group: {
      _id: "$vendor_info._id",
      vendor_name: { $first: "$vendor_info.name" },
      vendor_email: { $first: "$vendor_info.email" },
      total_units_sold: { $sum: "$items.qty" },
      gross_revenue: { $sum: { $multiply: ["$items.unit_price", "$items.qty"] } },
      top_product_name: { $first: "$items.name" }
  }},
  { $lookup: {
      from: "products",
      localField: "_id",
      foreignField: "vendor_id",
      as: "all_listed"
  }},
  { $project: {
      _id: 0,
      vendor_name: 1,
      vendor_email: 1,
      total_products_listed: { $size: "$all_listed" },
      total_units_sold: 1,
      gross_revenue: 1,
      top_product: "$top_product_name"
  }},
  { $sort: { gross_revenue: -1 } }
]).pretty()
```
Output:

```JSON
[
  {
    vendor_name: 'FashionHub',
    vendor_email: null,
    total_units_sold: 7,
    gross_revenue: Decimal128('328.61'),
    total_products_listed: 7,
    top_product: 'Sneakers'
  },
  {
    vendor_name: 'TechStore',
    vendor_email: null,
    total_units_sold: 3,
    gross_revenue: Decimal128('240.68'),
    total_products_listed: 10,
    top_product: 'T-Shirt'
  },
  {
    vendor_name: 'BookHaven',
    vendor_email: null,
    total_units_sold: 2,
    gross_revenue: Decimal128('68.06'),
    total_products_listed: 9,
    top_product: 'Keyboard'
  }
]
```

## **5. Conclusion & Notes**
All project tasks have been successfully completed. The database schema was structured and populated efficiently using a custom Javascript script, followed by the execution of single queries and complex aggregation pipelines.

>Note:
The seed data was generated using a randomized script, meaning numeric results, names, and exact output counts depend on the specific random seed generated during execution.