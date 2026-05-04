// Select database and clean up existing collections
db = db.getSiblingDB('shopnest');
db.products.drop();
db.customers.drop();
db.orders.drop();
db.vendors.drop();

// Define arrays with mock data for randomization
let home_cities = ["Athina", "Kalamata", "Larissa", "Katerini", "Thessaloniki", "Pyrgos", "Patra", "Messolongi", "Agrinio", "Ioannina", "Arta", "Florina", "Preveza", "Irakleio", "Halkida", "Kavala", "Mytilini", "Chania", "Rethymno", "Thyra"];
let first_names = ["Despoina", "Eleni", "Giorgos", "Giannis", "Kostas", "Pavlos", "Maria", "Anna", "Georgia", "Myrto", "Alexandra", "Nikos", "Thanos", "Sokratis", "Clio", "Vangelis", "Iris", "Eirini", "Danae", "Miltos"];
let categories = ["Electronics", "Books", "Clothing", "Home"];
let product_names = ["Wireless Headphones", "Keyboard", "Mouse", "Monitor", "T-Shirt", "Jacket", "Sneakers", "Novel", "Science Book", "Coffee Maker"];
let possible_tags = ["sale", "new-arrival", "featured", "clearance", "bestseller"];
let order_statuses = ["pending", "shipped", "delivered", "cancelled"];

// INSERT VENDORS
let vendorsArray = [
    { _id: new ObjectId(), name: "TechStore" },
    { _id: new ObjectId(), name: "BookHaven" },
    { _id: new ObjectId(), name: "FashionHub" }
];
db.vendors.insertMany(vendorsArray);
print("Εισήχθησαν " + vendorsArray.length + " Vendors.");

// INSERT CUSTOMERS
let customersArray = [];
let countries = ["Greece", "Germany", "UK", "Cyprus"];

for (let i = 0; i < 15; i++) {
    let customer = {
        _id: new ObjectId(),
        email: "user" + i + "@example.com",
        name: first_names[Math.floor(Math.random() * 20)],
        address: {
            city: home_cities[Math.floor(Math.random() * 20)],
            country: countries[Math.floor(Math.random() * countries.length)]
        },
        tier: ["bronze", "silver", "gold"][Math.floor(Math.random() * 3)],
        joined_at: new Date()
    };
    
    // Guarantee that at least one customer matches Query 3.4
    if (i === 0) {
        customer.tier = "gold";
        customer.address.country = "Greece";
    }
    
    customersArray.push(customer);
}
db.customers.insertMany(customersArray);
print("Εισήχθησαν " + customersArray.length + " Customers.");

// --- 3. INSERT PRODUCTS ---
let productsArray = [];
for (let i = 0; i < 25; i++) {
    let random_tags = [
        possible_tags[Math.floor(Math.random() * possible_tags.length)],
        possible_tags[Math.floor(Math.random() * possible_tags.length)]
    ];

    // Guarantee data for Query 3.2
    if (i === 1) random_tags = ["new-arrival", "featured"];
    if (i === 2) random_tags = ["clearance", "sale"];

    let product = {
        _id: new ObjectId(),
        sku: "SNT-" + (1000 + i),
        // Guarantee keyword "Wireless Headphones" for Query 3.3
        name: (i === 0) ? "Wireless Headphones" : product_names[Math.floor(Math.random() * product_names.length)],
        category: categories[Math.floor(Math.random() * categories.length)],
        vendor_id: vendorsArray[Math.floor(Math.random() * vendorsArray.length)]._id,
        price: NumberDecimal((Math.random() * 100 + 10).toFixed(2)),
        stock: NumberInt(Math.floor(Math.random() * 100)),
        ratings: {
            average: parseFloat((Math.random() * 4 + 1).toFixed(1)),
            count: NumberInt(Math.floor(Math.random() * 500))
        },
        tags: [...new Set(random_tags)], // Ensure tags are unique
        created_at: new Date()
    };

    // Guarantee data for Query 3.1
    if (product.category === "Books") {
        product.ratings.average = 4.5;
        product.stock = NumberInt(20);
    }

    productsArray.push(product);
}
db.products.insertMany(productsArray);
print("Εισήχθησαν " + productsArray.length + " Products.");

// INSERT ORDERS
let ordersArray = [];
for (let i = 0; i < 35; i++) {
    let randomCustomer = (i < 6) ? customersArray[0] : customersArray[Math.floor(Math.random() * customersArray.length)];
    let randomProduct = productsArray[Math.floor(Math.random() * productsArray.length)];
    
    let status = (i < 5) ? "cancelled" : order_statuses[Math.floor(Math.random() * order_statuses.length)];
    
    // Guarantee that at least one order has qty > 3 for Query 3.5
    let qty = (i === 10) ? 4 : Math.floor(Math.random() * 3) + 1;
    let price = parseFloat(randomProduct.price.toString());

    let order = {
        _id: new ObjectId(),
        customer_id: randomCustomer._id,
        status: status,
        items: [
            {
                product_id: randomProduct._id,
                sku: randomProduct.sku,
                name: randomProduct.name,
                qty: NumberInt(qty),
                unit_price: NumberDecimal(price.toFixed(2))
            }
        ],
        total: NumberDecimal((price * qty).toFixed(2)),
        created_at: new Date()
    };
    ordersArray.push(order);
}
db.orders.insertMany(ordersArray);
print("Εισήχθησαν " + ordersArray.length + " Orders.");

// CREATE INDEXES
// Unique index on SKU to prevent duplicates
db.products.createIndex({ sku: 1 }, { unique: true });
// Compound index to optimize queries searching by customer and date
db.orders.createIndex({ customer_id: 1, created_at: -1 });
// Index to quickly filter orders by their status
db.orders.createIndex({ status: 1 });
// Text index for full-text search capabilities on product names
db.products.createIndex({ name: "text" });

// CONDITIONAL INSERT & BULK UPDATE
async function insertProductSafe(product) {
    // Uses findOneAndUpdate with upsert to only insert if the SKU doesn't exist
    let result = await db.products.findOneAndUpdate(
        { sku: product.sku },
        { $setOnInsert: product },
        { upsert: true }
    );
    if (result === null) {
        print("Inserted: " + product.sku);
    } else {
        print("Skipped (exists): " + product.sku);
    }
}

let testProduct = { 
    sku: "SNT-9999", name: "Test Widget", category: "Electronics", 
    vendor_id: vendorsArray[0]._id, price: NumberDecimal("19.99"), stock: NumberInt(10) 
};
let testProductDuplicate = { 
    sku: "SNT-9999", name: "Test Widget Duplicate", category: "Electronics",
    vendor_id: vendorsArray[0]._id, price: NumberDecimal("25.99"), stock: NumberInt(5) 
};

// Execute async functions
(async function() {
    print("\n--- Testing insertProductSafe ---");
    await insertProductSafe(testProduct);          // Should insert
    await insertProductSafe(testProductDuplicate); // Should skip due to duplicate SKU
    
    print("\n--- Running Bulk Price Update ---");
    // Apply a 10% discount to all Electronics with stock > 50
    let updateResult = await db.products.updateMany(
        { category: "Electronics", stock: { $gt: 50 } },
        { $mul: { price: 0.90 } }
    );
    print("Matched documents: " + updateResult.matchedCount);
    print("Modified documents: " + updateResult.modifiedCount);
})();