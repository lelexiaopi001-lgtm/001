# Kestrel 语言规范 v0.1.0

> **Kestrel** — 为后端而生的一门现代编程语言。
> 路由是一等公民，数据库是语法的一部分，HTML 模板内置于语言核心。

---

## 1. 设计哲学

Kestrel 是一门**后端优先**的编程语言，核心理念：

- **路由即函数** — HTTP 路由是语言的一等构造，而非框架的注解
- **数据即查询** — 数据库操作融入语法，消除 ORM 的阻抗不匹配
- **模板即字符串** — HTML 模板是语言内置的表达式，类型安全
- **管道即数据流** — 数据变换通过管道操作符自然表达
- **结构即类型** — 采用结构类型系统，关注形状而非名称

### 与其他语言的对比

| 特性 | Kestrel | Go | Rust | Python | TypeScript |
|------|---------|-----|------|--------|------------|
| 路由一等公民 | ✅ | ❌ | ❌ | ❌ | ❌ |
| 内置 DB 查询语法 | ✅ | ❌ | ❌ | ❌ | ❌ |
| 内置 HTML 模板 | ✅ | ❌ | ❌ | ❌ | ❌ |
| 管道操作符 | ✅ | ❌ | ❌ | ❌ | ❌ |
| 模式匹配 | ✅ | ❌ | ✅ | ✅(3.10) | ❌ |
| 结构类型 | ✅ | ✅ | ❌ | ✅(Protocol) | ✅ |

---

## 2. 基础语法

### 2.1 变量

```kestrel
let name = "Kestrel"       // 不可变变量
let mut counter = 0        // 可变变量
let age: Int = 25          // 带类型注解
```

### 2.2 基本类型

| 类型 | 示例 | 说明 |
|------|------|------|
| `Int` | `42` | 64位整数 |
| `Float` | `3.14` | 64位浮点数 |
| `String` | `"hello"` | UTF-8 字符串 |
| `Bool` | `true`, `false` | 布尔值 |
| `Null` | `null` | 空值 |
| `List<T>` | `[1, 2, 3]` | 泛型列表 |
| `Map<K,V>` | `{key: "value"}` | 泛型映射 |
| `T?` | `Int?` | 可选类型 |

### 2.3 字符串

```kestrel
let plain = "Hello, World!"
let interpolated = `Hello, ${name}!`
let multiline = `
  多行字符串
  支持 ${expression}
`
```

### 2.4 运算符

```kestrel
// 算术
a + b   a - b   a * b   a / b   a % b

// 比较
a == b   a != b   a < b   a > b   a <= b   a >= b

// 逻辑
a and b   a or b   not a

// 管道
data |> transform |> output
```

### 2.5 注释

```kestrel
// 单行注释

/*
  多行注释
*/
```

---

## 3. 控制流

### 3.1 If 表达式

```kestrel
let grade = if score >= 90 {
    "A"
} else if score >= 80 {
    "B"
} else {
    "C"
}
```

### 3.2 Match 表达式

```kestrel
let description = match number {
    case 0 => "zero"
    case 1 => "one"
    case n if n > 0 => "positive"
    case _ => "negative"
}
```

模式支持：
- **字面量模式**: `case 42 =>`
- **变量绑定**: `case x =>` (绑定到变量 x)
- **通配符**: `case _ =>` (匹配所有)
- **守卫**: `case x if x > 0 =>` (条件守卫)

### 3.3 循环

```kestrel
// For 循环
for item in collection {
    print(item)
}

// While 循环
let mut i = 0
while i < 10 {
    print(i)
    i = i + 1
}

// break / continue
for item in items {
    if item == target {
        break
    }
    if item < 0 {
        continue
    }
}
```

### 3.4 错误处理

```kestrel
try {
    let result = risky_operation()
    print(result)
} catch (e) {
    print(`Error: ${e}`)
}
```

---

## 4. 函数

### 4.1 函数定义

```kestrel
fn greet(name: String) -> String {
    `Hello, ${name}!`
}

fn add(a: Int, b: Int) -> Int {
    a + b
}
```

### 4.2 匿名函数

```kestrel
let double = fn(x) { x * 2 }
let add = fn(a, b) { a + b }
```

### 4.3 闭包

```kestrel
fn make_counter(initial: Int) -> fn() -> Int {
    let mut count = initial
    fn() {
        count = count + 1
        count
    }
}

let counter = make_counter(0)
counter()  // 1
counter()  // 2
```

### 4.4 管道操作符

管道操作符 `|>` 将左侧表达式的结果作为右侧函数的**第一个参数**：

```kestrel
// 传统写法
let result = square(double(increment(5)))

// 管道写法
let result = 5 |> increment |> double |> square

// 更多示例
let users = db.users.all
    |> filter(fn(u) { u.age > 18 })
    |> map(fn(u) { u.name })
    |> sort
```

---

## 5. 数据结构

### 5.1 列表

```kestrel
let numbers = [1, 2, 3, 4, 5]
let first = numbers[0]
let length = len(numbers)
```

### 5.2 Map

```kestrel
let user = {
    name: "Alice",
    age: 30,
    email: "alice@example.com"
}

let name = user.name        // 点号访问
let name = user["name"]     // 索引访问
```

### 5.3 类型定义

```kestrel
type User {
    id: Int
    name: String
    email: String
    age: Int?
    tags: List<String>
}

type ApiResponse<T> {
    ok: Bool
    data: T?
    error: String?
}
```

创建实例：

```kestrel
let user = User(name="Alice", email="alice@test.com", age=30)
```

### 5.4 泛型

```kestrel
type Pair<A, B> {
    first: A
    second: B
}

let pair = Pair(first="hello", second=42)
```

---

## 6. 路由系统

路由是 Kestrel 最核心的创新特性。路由定义直接映射到 HTTP 端点。

### 6.1 基本路由

```kestrel
route GET "/api/users" -> fn(req) {
    let users = db.users.all
    json_stringify(users)
}

route GET "/api/users/:id" -> fn(req) {
    let id = req.params.id
    let user = db.users.find(id)
    json_stringify(user)
}

route POST "/api/users" -> fn(req) {
    let data = req.body
    let id = db.users.insert(data)
    json_stringify({id: id, status: "created"})
}

route PUT "/api/users/:id" -> fn(req) {
    let id = req.params.id
    db.users.update(req.body, `id = ${id}`)
    json_stringify({status: "updated"})
}

route DELETE "/api/users/:id" -> fn(req) {
    let id = req.params.id
    db.users.delete(id)
    json_stringify({status: "deleted"})
}
```

### 6.2 请求对象

```kestrel
type Request {
    method: String       // GET, POST, PUT, DELETE, PATCH
    path: String         // 请求路径
    query: Map<String, String>  // 查询参数
    params: Map<String, String> // 路径参数 (如 :id)
    headers: Map<String, String> // 请求头
    body: Any            // 请求体（自动解析 JSON）
}
```

### 6.3 支持的 HTTP 方法

`GET`, `POST`, `PUT`, `DELETE`, `PATCH`

### 6.4 路径模式

```kestrel
route GET "/users/:id"           // 路径参数
route GET "/users/:id/posts/:pid"  // 多参数
route GET "/static/*"            // 通配符（计划中）
```

---

## 7. HTML 模板

HTML 模板是语言的一等构造，支持类型安全的表达式嵌入。

### 7.1 基本用法

```kestrel
route GET "/" -> fn(req) {
    let title = "Welcome"
    let users = db.users.all

    html {
        <!DOCTYPE html>
        <html>
        <head>
            <title>{title}</title>
        </head>
        <body>
            <h1>{title}</h1>
            <ul>
            {for user in users {
                <li>{user.name} - {user.email}</li>
            }}
            </ul>
        </body>
        </html>
    }
}
```

### 7.2 表达式嵌入

```kestrel
html {
    <div class="user-card">
        <h2>{user.name}</h2>
        <p>Age: {user.age}</p>
        <p>Status: {if user.active { "Active" } else { "Inactive" }}</p>
    </div>
}
```

### 7.3 安全特性

- 自动 HTML 转义
- 类型检查嵌入表达式
- 支持 CSS 和 JS 内联
- 响应自动设置 `Content-Type: text/html`

---

## 8. 数据库操作

数据库操作通过 `db` 内置对象进行，语法简洁直观。

### 8.1 连接数据库

```kestrel
db.connect("default", "app.db")     // SQLite 文件
db.connect("memory", ":memory:")    // 内存数据库
```

### 8.2 创建表

```kestrel
db.users.create("id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, email TEXT, age INTEGER")
```

### 8.3 CRUD 操作

```kestrel
// 创建 (Create)
let id = db.users.insert({name: "Alice", email: "alice@test.com", age: 30})

// 读取 (Read)
let user = db.users.find(1)                    // 按 ID 查找
let users = db.users.all                       // 获取全部
let filtered = db.users.query("SELECT * FROM users WHERE age > ?", 18)

// 更新 (Update)
db.users.update({age: 31}, "id = 1")

// 删除 (Delete)
db.users.delete(1)
```

### 8.4 链式查询

```kestrel
let result = db.users
    .query("SELECT * FROM users WHERE age > ?", 18)
    .filter(fn(u) { u.city == "Beijing" })
    .sort(fn(a, b) { a.name < b.name })
```

### 8.5 原始 SQL

```kestrel
// 执行原始 SQL
db.users.execute("CREATE INDEX IF NOT EXISTS idx_email ON users(email)")

// 参数化查询（防 SQL 注入）
let users = db.users.query("SELECT * FROM users WHERE city = ? AND age > ?", "Beijing", 25)
```

---

## 9. 标准库

### 9.1 内置函数

| 函数 | 签名 | 说明 |
|------|------|------|
| `print` | `(...args)` | 打印到控制台 |
| `len` | `(x)` | 获取长度 |
| `type_of` | `(x)` | 获取类型名称 |
| `range` | `(start, end)` | 生成整数范围 |
| `str` | `(x)` | 转换为字符串 |
| `int` | `(x)` | 转换为整数 |
| `float` | `(x)` | 转换为浮点数 |
| `bool` | `(x)` | 转换为布尔值 |
| `map` | `(fn, list)` | 映射 |
| `filter` | `(fn, list)` | 过滤 |
| `reduce` | `(fn, list, init?)` | 归约 |
| `sort` | `(list, key?)` | 排序 |
| `json_stringify` | `(obj)` | 对象转 JSON |
| `json_parse` | `(str)` | JSON 转对象 |
| `log` | `(...args)` | 带前缀的日志 |
| `now` | `()` | 当前时间 ISO 字符串 |
| `sleep` | `(seconds)` | 暂停执行 |

### 9.2 数学模块

```kestrel
math.abs(-5)       // 5
math.ceil(3.14)    // 4
math.floor(3.14)   // 3
math.sqrt(16)      // 4.0
math.pow(2, 10)    // 1024
math.max(1, 5, 3)  // 5
math.min(1, 5, 3)  // 1
math.random()      // 0.0 - 1.0 随机数
```

### 9.3 常量

```kestrel
PI   // 3.141592653589793
E    // 2.718281828459045
```

---

## 10. 模块系统

### 10.1 导入

```kestrel
import "./utils.ks"
import "./database.ks" as db
```

### 10.2 导出

模块中所有顶层定义的变量、函数、类型自动导出。

---

## 11. 类型系统

### 11.1 结构类型

Kestrel 使用结构类型（Structural Typing），类型兼容性取决于**形状**而非**名称**：

```kestrel
type Person {
    name: String
    age: Int
}

type Employee {
    name: String
    age: Int
    company: String
}

// Employee 可以在期望 Person 的地方使用
// 因为 Employee 包含了 Person 的所有字段
```

### 11.2 可选类型

```kestrel
let maybe_name: String? = null
let age: Int? = 25
```

### 11.3 泛型

```kestrel
type Box<T> {
    value: T
}

type Result<Ok, Err> {
    ok: Ok?
    error: Err?
}
```

---

## 12. 使用方式

### 命令行

```bash
# 运行程序
python -m src.main run examples/hello.ks

# 交互式 REPL
python -m src.main repl

# HTTP 服务模式
python -m src.main serve examples/api.ks
```

### 文件扩展名

Kestrel 源文件使用 `.ks` 扩展名。

---

## 13. 最佳实践

### 13.1 命名规范

- 变量和函数：`snake_case`
- 类型名：`PascalCase`  
- 常量：`UPPER_SNAKE_CASE`

### 13.2 推荐模式

```kestrel
// 使用管道进行数据变换
let result = data
    |> validate
    |> transform
    |> format

// 使用 match 而不是多层 if/else
let status = match code {
    case 200 => "ok"
    case 404 => "not found"
    case 500 => "server error"
    case _ => "unknown"
}

// 使用类型定义组织数据结构
type UserResponse {
    id: Int
    name: String
    email: String
    created_at: String
}
```

---

## 14. 路线图

- [ ] 原生编译（LLVM 后端）
- [ ] 真正的异步运行时（协程/事件循环）
- [ ] 更完善的类型推断
- [ ] 包管理器 (`kestrel-pkg`)
- [ ] VS Code 语言服务器
- [ ] WebSocket 支持
- [ ] GraphQL 原生支持
- [ ] 更多数据库驱动（PostgreSQL, MySQL, MongoDB）
- [ ] 并发模型（actor / CSP）
- [ ] 中间件系统
- [ ] 表单验证
- [ ] 文件上传
- [ ] Session/Cookie 管理
- [ ] 测试框架

---

## 附录 A: 完整语法

```
program         = statement*

statement       = let_stmt | fn_def | type_def | route_def | html_block
                | return_stmt | import_stmt | for_stmt | while_stmt
                | break_stmt | continue_stmt | expr_stmt

let_stmt        = "let" ("mut")? IDENT (":" type)? "=" expr (";")?
fn_def          = ("async")? "fn" IDENT "(" params? ")" ("->" type)? block
type_def        = "type" IDENT "{" (IDENT ":" type ","?)* "}"
route_def       = "route" METHOD STRING "->" fn_def
html_block      = "html" "{" HTML_CONTENT "}"
return_stmt     = "return" expr? (";")?
import_stmt     = "import" STRING ("as" IDENT)? (";")?
for_stmt        = "for" IDENT "in" expr block
while_stmt      = "while" expr block
break_stmt      = "break" (";")?
continue_stmt   = "continue" (";")?
expr_stmt       = expr (";")?

block           = "{" statement* "}"

expr            = pipe_expr
pipe_expr       = logic_expr ("|>" IDENT "(" args? ")")*
logic_expr      = comparison (("and"|"or") comparison)*
comparison      = addition (("=="|"!="|"<"|">"|"<="|">=") addition)*
addition        = term (("+"|"-") term)*
term            = unary (("*"|"/"|"%") unary)*
unary           = ("!"|"-") unary | postfix
postfix         = primary ("(" args? ")")? ("." IDENT ("(" args? ")")?)* ("[" expr "]")*
primary         = INT | FLOAT | STRING | BOOL | NULL | IDENT
                | "(" expr ")" | list_lit | map_lit | fn_lit
                | if_expr | match_expr | try_expr | string_interp
                | "await" expr | db_query

list_lit        = "[" (expr ("," expr)*)? "]"
map_lit         = "{" (IDENT ":" expr ("," IDENT ":" expr)*)? "}"
fn_lit          = "fn" "(" params? ")" ("->" type)? block
if_expr         = "if" expr block ("else" "if" expr block)* ("else" block)?
match_expr      = "match" expr "{" ("case" pattern ("if" expr)? "=>" expr)* "}"
try_expr        = "try" block "catch" "(" IDENT ")" block
string_interp   = "`" (TEXT | "${" expr "}")* "`"
db_query        = "db" "." IDENT "." IDENT ("(" args? ")")? ("." IDENT ("(" args? ")")?)*

pattern         = INT | FLOAT | STRING | BOOL | NULL | IDENT | "_"
args            = expr ("," expr)*
params          = IDENT (":" type)? ("," IDENT (":" type)?)*
type            = IDENT ("<" type ("," type)* ">")? | type "?" | type "[]"
```

---

## 附录 B: 与主流框架的对比

一个完整的用户管理 API 在 Kestrel 中：

```kestrel
// 数据库
db.users.create("id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, email TEXT, age INTEGER")

// 路由
route GET "/api/users" -> fn(req) {
    json_stringify(db.users.all)
}

route GET "/api/users/:id" -> fn(req) {
    let user = db.users.find(req.params.id)
    json_stringify(user)
}

route POST "/api/users" -> fn(req) {
    let id = db.users.insert(req.body)
    json_stringify({id: id, status: "created"})
}

route PUT "/api/users/:id" -> fn(req) {
    db.users.update(req.body, `id = ${req.params.id}`)
    json_stringify({status: "updated"})
}

route DELETE "/api/users/:id" -> fn(req) {
    db.users.delete(req.params.id)
    json_stringify({status: "deleted"})
}
```

**仅需 ~25 行代码**，无需任何第三方框架。

---

*Kestrel — 让后端开发回归简单*