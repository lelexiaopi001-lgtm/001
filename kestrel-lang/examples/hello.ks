// hello.ks - Kestrel 语言入门示例
// 演示: 变量、函数、控制流、管道、字符串插值

print("=== Kestrel 语言示例 ===\n")

// ── 变量声明 ──────────────────────────────────────────
let name = "Kestrel"
let version = 1.0
let is_awesome = true
let mut counter = 0

print(`Welcome to ${name} v${version}!`)
print(`Is it awesome? ${is_awesome}`)

// ── 函数定义 ──────────────────────────────────────────
fn greet(person: String) -> String {
    `Hello, ${person}!`
}

fn add(a: Int, b: Int) -> Int {
    a + b
}

print(greet("World"))
print(`3 + 4 = ${add(3, 4)}`)

// ── 管道操作符 ────────────────────────────────────────
fn double(x) { x * 2 }
fn increment(x) { x + 1 }
fn square(x) { x * x }

let result = 5 |> double |> increment |> square
print(`5 |> double |> increment |> square = ${result}`)

// ── 条件表达式 ────────────────────────────────────────
let score = 85
let grade = if score >= 90 {
    "A"
} else if score >= 80 {
    "B"
} else if score >= 70 {
    "C"
} else {
    "D"
}

print(`Score ${score} -> Grade ${grade}`)

// ── 模式匹配 ──────────────────────────────────────────
fn describe(x) {
    match x {
        case 0 => "zero"
        case 1 => "one"
        case n if n > 0 => "positive"
        case _ => "negative"
    }
}

print(`describe(0) = ${describe(0)}`)
print(`describe(42) = ${describe(42)}`)
print(`describe(-5) = ${describe(-5)}`)

// ── 列表和 Map ────────────────────────────────────────
let numbers = [1, 2, 3, 4, 5]
let user = {
    name: "Alice",
    age: 30,
    email: "alice@example.com"
}

print(`numbers: ${numbers}`)
print(`user: ${user}`)
print(`First number: ${numbers[0]}`)
print(`User name: ${user.name}`)

// ── 高阶函数 ──────────────────────────────────────────
let doubled = map(numbers, fn(x) { x * 2 })
let evens = filter(numbers, fn(x) { x % 2 == 0 })
let sum = reduce(numbers, fn(a, b) { a + b }, 0)

print(`doubled: ${doubled}`)
print(`evens: ${evens}`)
print(`sum: ${sum}`)

// ── 循环 ──────────────────────────────────────────────
print("\n--- For Loop ---")
for item in numbers {
    print(`  Item: ${item}`)
}

print("\n--- While Loop ---")
let mut i = 0
while i < 3 {
    print(`  Iteration ${i}`)
    i = i + 1
}

// ── 错误处理 ──────────────────────────────────────────
print("\n--- Try-Catch ---")
try {
    let x = 10
    let y = 0
    // 故意触发错误的情况
    print(`  x = ${x}`)
} catch (e) {
    print(`  错误: ${e}`)
}

print("\n=== Kestrel 演示完成! ===")