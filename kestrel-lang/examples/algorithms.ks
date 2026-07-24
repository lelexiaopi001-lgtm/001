// algorithms.ks - Kestrel 算法与数据处理示例
// 演示: 高阶函数、管道、递归、JSON 处理

print("=== Kestrel 算法与数据处理 ===\n")

// ── 排序算法 ──────────────────────────────────────────
fn quicksort(arr) {
    if len(arr) <= 1 {
        arr
    } else {
        let pivot = arr[0]
        let left = filter(arr, fn(x) { x < pivot })
        let middle = filter(arr, fn(x) { x == pivot })
        let right = filter(arr, fn(x) { x > pivot })
        quicksort(left) + middle + quicksort(right)
    }
}

let unsorted = [5, 2, 9, 1, 7, 6, 3, 8, 4]
let sorted = quicksort(unsorted)
print(`快速排序: ${unsorted} -> ${sorted}`)

// ── 斐波那契 ──────────────────────────────────────────
fn fib(n) {
    if n <= 1 {
        n
    } else {
        fib(n - 1) + fib(n - 2)
    }
}

print("\n斐波那契数列:")
let mut i = 0
while i < 10 {
    print(`  fib(${i}) = ${fib(i)}`)
    i = i + 1
}

// ── 数据处理管道 ──────────────────────────────────────
print("\n--- 数据处理管道 ---")

let data = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]

fn is_even(x) { x % 2 == 0 }
fn triple(x) { x * 3 }
fn to_string(x) { `#${x}` }

let processed = data
    |> filter(is_even)
    |> map(triple)
    |> map(to_string)

print(`原始数据: ${data}`)
print(`处理结果: ${processed}`)

// 链式管道
let result = [1, 2, 3, 4, 5]
    |> filter(fn(x) { x > 2 })
    |> map(fn(x) { x * x })
    |> reduce(fn(a, b) { a + b }, 0)

print(`1-5 过滤>2, 平方, 求和 = ${result}`)

// ── JSON 处理 ─────────────────────────────────────────
print("\n--- JSON 处理 ---")

let json_str = `{"name": "Kestrel", "version": 1.0, "features": ["routes", "html", "db"]}`
let parsed = json_parse(json_str)

print(`解析的 JSON:`)
print(`  name: ${parsed.name}`)
print(`  version: ${parsed.version}`)
print(`  features: ${parsed.features}`)

let data_obj = {
    status: "ok",
    count: 42,
    items: ["a", "b", "c"]
}
let json_output = json_stringify(data_obj)
print(`生成的 JSON: ${json_output}`)

// ── 类型定义与使用 ────────────────────────────────────
print("\n--- 类型定义 ---")

type Person {
    name: String
    age: Int
    city: String
}

let alice = Person(name="Alice", age=30, city="Beijing")
let bob = Person(name="Bob", age=25, city="Shanghai")

print(`Person: ${alice.name}, ${alice.age}岁, ${alice.city}`)
print(`Person: ${bob.name}, ${bob.age}岁, ${bob.city}`)

// ── 闭包 ──────────────────────────────────────────────
print("\n--- 闭包示例 ---")

fn make_counter(initial) {
    let mut count = initial
    fn() {
        count = count + 1
        count
    }
}

let counter1 = make_counter(0)
let counter2 = make_counter(100)

print(`counter1: ${counter1()}, ${counter1()}, ${counter1()}`)
print(`counter2: ${counter2()}, ${counter2()}, ${counter2()}`)

// ── 柯里化 ────────────────────────────────────────────
print("\n--- 柯里化 ---")

fn multiply(a) {
    fn(b) {
        a * b
    }
}

let double = multiply(2)
let triple = multiply(3)

print(`double(5) = ${double(5)}`)
print(`triple(5) = ${triple(5)}`)

// ── 列表推导式 (用 map/filter 模拟) ───────────────────
print("\n--- 列表操作 ---")

let squares = map(range(1, 6), fn(x) { x * x })
let evens = filter(range(1, 11), fn(x) { x % 2 == 0 })
let sum = reduce(range(1, 101), fn(a, b) { a + b }, 0)

print(`1-5 的平方: ${squares}`)
print(`1-10 的偶数: ${evens}`)
print(`1-100 求和: ${sum}`)

print("\n=== 算法演示完成! ===")