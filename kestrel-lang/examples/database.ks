// database.ks - Kestrel 数据库操作示例
// 演示: 数据库连接、CRUD 操作、查询

print("=== Kestrel 数据库操作示例 ===\n")

// 连接到 SQLite 数据库
db.connect("demo", "demo.db")

// 创建表
db.users.create("id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, email TEXT, age INTEGER, city TEXT")
db.products.create("id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, price REAL, stock INTEGER")

print("数据表已创建\n")

// 插入数据
print("--- 插入数据 ---")
let user1_id = db.users.insert({name: "Alice", email: "alice@test.com", age: 30, city: "Beijing"})
let user2_id = db.users.insert({name: "Bob", email: "bob@test.com", age: 25, city: "Shanghai"})
let user3_id = db.users.insert({name: "Charlie", email: "charlie@test.com", age: 35, city: "Beijing"})
let user4_id = db.users.insert({name: "Diana", email: "diana@test.com", age: 28, city: "Shenzhen"})

print(`Inserted users: ${user1_id}, ${user2_id}, ${user3_id}, ${user4_id}`)

db.products.insert({name: "Laptop", price: 999.99, stock: 50})
db.products.insert({name: "Mouse", price: 29.99, stock: 200})
db.products.insert({name: "Keyboard", price: 79.99, stock: 150})

print("产品数据已插入\n")

// 查询所有用户
print("--- 所有用户 ---")
let all_users = db.users.all
for user in all_users {
    print(`  ${user.id}: ${user.name} (${user.email}, ${user.age}岁, ${user.city})`)
}

// 条件查询
print("\n--- 北京用户 ---")
let beijing_users = db.users.query("SELECT * FROM users WHERE city = ?", "Beijing")
for user in beijing_users {
    print(`  ${user.name} - ${user.city}`)
}

// 按 ID 查找
print("\n--- 查找用户 ID=2 ---")
let user = db.users.find(2)
print(`  找到: ${user.name}, ${user.email}`)

// 更新数据
print("\n--- 更新用户 ---")
db.users.update({age: 31, city: "Hangzhou"}, "id = 1")
let updated = db.users.find(1)
print(`  Alice 更新后: ${updated.age}岁, ${updated.city}`)

// 聚合查询
print("\n--- 统计信息 ---")
let stats = db.users.query("SELECT COUNT(*) as total, AVG(age) as avg_age FROM users")
print(`  用户总数: ${stats[0].total}`)
print(`  平均年龄: ${stats[0].avg_age}`)

// 产品查询
print("\n--- 产品列表 ---")
let all_products = db.products.all
for product in all_products {
    print(`  ${product.name}: ¥${product.price} (库存: ${product.stock})`)
}

// 使用管道处理数据
print("\n--- 使用管道处理 ---")
fn get_names(users) {
    map(users, fn(u) { u.name })
}

fn uppercase(names) {
    map(names, fn(n) { str(n).upper() })
}

let user_names = all_users |> get_names |> uppercase
print(`  用户名: ${user_names}`)

print("\n=== 数据库操作演示完成! ===")