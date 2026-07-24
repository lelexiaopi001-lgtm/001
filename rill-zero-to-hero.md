# Rill 零基础入门教程

> 假设你完全没有编程经验。我会用生活中的例子来解释每一个概念。
>
> 读完这份教程后，你能用 Rill 写出简单但完整的程序。

---

## 目录

1. [编程是什么](#1-编程是什么)
2. [Rill 是什么](#2-rill-是什么)
3. [你的第一个程序](#3-你的第一个程序)
4. [变量：给数据取个名字](#4-变量给数据取个名字)
5. [数据类型：数字、文字、真假](#5-数据类型数字文字真假)
6. [Flow：像流水线一样写程序](#6-flow像流水线一样写程序)
7. [判断：如果…就…](#7-判断如果就)
8. [列表：处理一堆东西](#8-列表处理一堆东西)
9. [轨道：Rill 最核心的概念](#9-轨道rill-最核心的概念)
10. [错误处理：出了问题怎么办](#10-错误处理出了问题怎么办)
11. [实战：做一个待办事项程序](#11-实战做一个待办事项程序)
12. [练习答案](#12-练习答案)
13. [下一步学什么](#13-下一步学什么)

---

## 1. 编程是什么

编程，就是**用计算机能听懂的语言，告诉它一步一步做什么**。

你可以把计算机想象成一个非常听话、但非常死板的仆人：

- 你让它做什么，它就会做什么
- 但它不会猜你的意思
- 你必须把每一步都说清楚

比如你想让它泡一杯咖啡，你不能只说"泡咖啡"。你得说：

1. 拿一个杯子
2. 把咖啡粉倒进去
3. 倒入热水
4. 搅拌均匀

编程语言就是用来描述这些步骤的。

世界上有很多编程语言，比如 Python、JavaScript、Java。Rill 是我为你设计的一门新语言，它的特点是**简单、安全、适合处理有状态的业务逻辑**。

---

## 2. Rill 是什么

Rill 的核心理念是：**数据像水一样流动**。

想象一条小溪：

- 水从源头流出
- 经过石头、水草、弯道
- 最后到达湖泊

在 Rill 中：

- **数据**就是水
- **Flow（流）**就是小溪
- **各种操作**就是石头、水草，它们改变水的状态

比如：

```rill
"hello"
  | print
```

意思是：把 `"hello"` 这个数据，流过 `print` 这个操作，最后打印出来。

符号 `|` 叫**管道符**，你可以把它理解为"传给"。

---

## 3. 你的第一个程序

### 3.1 写一个简单的问候程序

```rill
flow main() {
  "你好，世界！"
    | print
}
```

运行后，屏幕上会显示：

```
你好，世界！
```

### 3.2 拆解这句话

- `flow main()`：这是一个叫 `main` 的流。程序从这里开始执行。
- `{}`：大括号里是要执行的步骤。
- `"你好，世界！"`：这是一个**字符串**，就是一段文字。
- `|`：管道符，意思是"传给下一个操作"。
- `print`：打印到屏幕。

### 3.3 练习

修改上面的程序，让它打印你的名字。比如：

```
你好，张三！
```

---

## 4. 变量：给数据取个名字

### 4.1 什么是变量

变量就是**给一个数据取名字**，方便以后使用。

比如：

```rill
flow main() {
  let name = "小明"

  name
    | print
}
```

运行结果：

```
小明
```

这里 `let name = "小明"` 的意思是：**创建一个名字叫 `name` 的盒子，里面放 `"小明"` 这个数据**。

之后你只要写 `name`，Rill 就会知道你说的是 `"小明"`。

### 4.2 为什么需要变量

看下面两个例子。

**不用变量：**

```rill
flow main() {
  "小明今年 18 岁" | print
  "小明喜欢编程" | print
  "小明正在学习 Rill" | print
}
```

**用变量：**

```rill
flow main() {
  let name = "小明"

  name ++ "今年 18 岁" | print
  name ++ "喜欢编程" | print
  name ++ "正在学习 Rill" | print
}
```

效果一样，但如果我想把"小明"改成"小红"，用变量的话只需要改一个地方。

`++` 叫**连接符**，作用是把两个字符串连起来。

### 4.3 变量可以变吗？

在 Rill 中，默认情况下变量**不能变**。也就是说：

```rill
let name = "小明"
name = "小红"  // 错误！不允许修改
```

这是 Rill 的一个安全设计。如果你确实需要一个可以变的值，后面我们会学到 `mutable`。

### 4.4 练习

写一个程序，用变量存储你的年龄，然后打印：

```
我今年 20 岁
```

（把 20 换成你的年龄）

---

## 5. 数据类型：数字、文字、真假

### 5.1 什么是数据类型

数据类型就是**数据的种类**。不同类型的数据，能做不同的事情。

Rill 中最常用的几种类型：

| 类型 | 说明 | 例子 |
|------|------|------|
| `int` | 整数 | `10`、`-5`、`0` |
| `decimal` | 小数 | `3.14`、`-0.5`、`99.99` |
| `string` | 字符串（文字） | `"hello"`、`"中国"` |
| `bool` | 布尔值（真假） | `true`、`false` |

### 5.2 数字和计算

```rill
flow main() {
  let a = 10
  let b = 3

  a + b | print   // 13
  a - b | print   // 7
  a * b | print   // 30
  a / b | print   // 3（整数除法）
}
```

注意：`10 / 3` 在整数类型中结果是 `3`，不是 `3.333...`。

如果你要精确的小数结果：

```rill
flow main() {
  let a = 10.0
  let b = 3.0

  a / b | print   // 3.333...
}
```

### 5.3 字符串

字符串就是**一串文字**，用双引号包起来。

```rill
flow main() {
  let first = "张"
  let last = "三"

  first ++ last | print   // 张三
}
```

### 5.4 布尔值

布尔值只有两个：`true`（真）和 `false`（假）。

它通常用来回答"是/否"类型的问题：

```rill
flow main() {
  let is_raining = true

  is_raining | print   // true
}
```

比较运算会产生布尔值：

```rill
flow main() {
  10 > 5  | print   // true
  10 < 5  | print   // false
  10 == 10 | print  // true（== 表示"等于"）
  10 != 5 | print   // true（!= 表示"不等于"）
}
```

### 5.5 练习

写一个程序，计算你 5 年后的年龄，并打印：

```
5 年后我 25 岁
```

---

## 6. Flow：像流水线一样写程序

### 6.1 什么是 Flow

Flow 是 Rill 中组织代码的方式。你可以把它理解为**一条流水线**。

想象一个果汁工厂：

1. 放入苹果
2. 清洗
3. 切碎
4. 榨汁
5. 装瓶

在 Rill 中，你可以这样写：

```rill
flow make_juice() {
  "苹果"
    | wash
    | cut
    | squeeze
    | bottle
}
```

每个 `|` 后面的词，都是一个**操作**，它接收上游的数据，处理后再传给下一个。

### 6.2 自己定义 Flow

你可以自己定义新的操作（也就是 Flow）：

```rill
flow add_one(x: int) -> int {
  x + 1
}

flow main() {
  5
    | add_one
    | add_one
    | print
}
```

运行结果：

```
7
```

解释：

- `flow add_one(x: int) -> int`：定义一个叫 `add_one` 的 Flow，它接收一个整数 `x`，返回一个整数。
- `x + 1`：把 x 加 1。
- 在 `main` 中：`5` 传给 `add_one` 变成 `6`，再传给 `add_one` 变成 `7`，最后打印。

### 6.3 Flow 可以有多个参数

```rill
flow add(a: int, b: int) -> int {
  a + b
}

flow main() {
  add(2, 3) | print   // 5
}
```

### 6.4 练习

定义一个 Flow 叫 `double`，它把输入的数字乘以 2。然后用它计算 `double(double(3))` 并打印。

预期结果：

```
12
```

---

## 7. 判断：如果…就…

### 7.1 生活中的判断

我们每天做判断：

- 如果下雨，就带伞
- 如果饿了，就吃饭
- 如果年龄大于 18，就可以考驾照

编程中的判断也是类似的。

### 7.2 if 语句

```rill
flow check_age(age: int) -> string {
  if age >= 18 {
    "成年人"
  } else {
    "未成年人"
  }
}

flow main() {
  check_age(20) | print   // 成年人
  check_age(15) | print   // 未成年人
}
```

解释：

- `if age >= 18`：如果 age 大于或等于 18
- `{ "成年人" }`：就返回 "成年人"
- `else { "未成年人" }`：否则返回 "未成年人"

### 7.3 多个条件

```rill
flow grade(score: int) -> string {
  if score >= 90 {
    "优秀"
  } else if score >= 80 {
    "良好"
  } else if score >= 60 {
    "及格"
  } else {
    "不及格"
  }
}

flow main() {
  grade(95) | print   // 优秀
  grade(85) | print   // 良好
  grade(70) | print   // 及格
  grade(50) | print   // 不及格
}
```

### 7.4 练习

写一个 Flow `is_even`，判断一个整数是奇数还是偶数，返回相应的字符串。

提示：如果一个数除以 2 的余数是 0，就是偶数。余数用 `%` 表示。

---

## 8. 列表：处理一堆东西

### 8.1 什么是列表

列表就是**一组按顺序排列的数据**。

比如：

```rill
let fruits = ["苹果", "香蕉", "橙子"]
```

这是一个包含三个字符串的列表。

### 8.2 常用列表操作

#### 8.2.1 获取长度

```rill
let fruits = ["苹果", "香蕉", "橙子"]
fruits.length | print   // 3
```

#### 8.2.2 遍历每个元素

```rill
flow main() {
  let fruits = ["苹果", "香蕉", "橙子"]

  fruits
    | each (fruit => fruit | print)
}
```

运行结果：

```
苹果
香蕉
橙子
```

`each` 会依次对列表中的每个元素执行一次操作。

`fruit => ...` 是一个**匿名函数**，意思是"对于每个元素，我把它叫做 `fruit`，然后做 ..."。

#### 8.2.3 转换每个元素

```rill
flow main() {
  let numbers = [1, 2, 3, 4, 5]

  numbers
    | map (x => x * 2)
    | print
}
```

运行结果：

```
[2, 4, 6, 8, 10]
```

`map` 会把列表中的每个元素都转换一下，得到一个新列表。

#### 8.2.4 过滤元素

```rill
flow main() {
  let numbers = [1, 2, 3, 4, 5, 6]

  numbers
    | filter (x => x > 3)
    | print
}
```

运行结果：

```
[4, 5, 6]
```

`filter` 会保留符合条件的元素。

### 8.3 练习

给定列表 `[1, 2, 3, 4, 5, 6, 7, 8, 9, 10]`，找出其中的偶数，并把它们乘以 2，最后打印结果。

预期结果：

```
[4, 8, 12, 16, 20]
```

---

## 9. 轨道：Rill 最核心的概念

### 9.1 用生活中的例子理解轨道

想象一个快递包裹：

- 它可能是"待揽收"
- 然后变成"运输中"
- 然后变成"已签收"
- 或者变成"已退回"

每个状态都是合法的，但**状态之间的转换是有规则的**：

- 待揽收 → 运输中 ✓
- 运输中 → 已签收 ✓
- 待揽收 → 已签收 ✗（不能直接跳）
- 已签收 → 待揽收 ✗（不能倒流）

Rill 的 **Track（轨道）** 就是用来描述这种"状态 + 转换规则"的。

### 9.2 定义一个轨道

```rill
track Package {
  state Pending    {}                     // 待揽收
  state InTransit  { location: string }   // 运输中
  state Delivered  { signee: string }     // 已签收
  state Returned   { reason: string }     // 已退回

  transition Pending   -> InTransit
  transition InTransit -> Delivered
  transition InTransit -> Returned
}
```

### 9.3 状态转换

```rill
flow ship(pkg: Package::Pending, location: string) -> Package::InTransit {
  Package::InTransit { location: location }
}

flow deliver(pkg: Package::InTransit, signee: string) -> Package::Delivered {
  Package::Delivered { signee: signee }
}
```

解释：

- `Package::Pending` 表示"处于 Pending 状态的 Package"
- `ship` 这个 Flow 只接受 Pending 状态的包裹，把它变成 InTransit
- 如果你把一个 Delivered 的包裹传给 `ship`，编译器会报错

### 9.4 为什么轨道很有用

轨道能帮你避免很多低级错误：

- 不能对一个已经签收的包裹再次发货
- 不能在没有付款的情况下发货
- 不能让一个门从"上锁"直接变成"开着"

在普通语言中，这些错误可能要到运行时才会发现。在 Rill 中，**编译器会在你运行程序前就告诉你哪里错了**。

### 9.5 练习

定义一个 `TrafficLight`（红绿灯）轨道，包含 `Red`、`Yellow`、`Green` 三个状态，并写出合法的转换规则。

正确的规则是：

- Red → Green
- Green → Yellow
- Yellow → Red

---

## 10. 错误处理：出了问题怎么办

### 10.1 程序会出错

比如你想计算 `10 / 0`，这是不可能的，因为 0 不能当除数。

在很多语言中，这种错误会用"异常"来处理，但异常很容易遗漏。

Rill 的做法是：**让错误成为类型的一部分**，你必须处理它。

### 10.2 定义可能出错的 Flow

```rill
flow divide(a: int, b: int) -> int | DivisionError {
  if b == 0 {
    return DivisionError { message: "不能除以零" }
  }

  a / b
}
```

解释：

- `-> int | DivisionError`：这个 Flow 要么返回一个整数，要么返回一个 `DivisionError`
- `|` 在这里表示"或者"

### 10.3 调用方必须处理错误

```rill
flow safe_divide(a: int, b: int) -> int {
  divide(a, b)
    | on DivisionError _ -> 0
}
```

意思是：调用 `divide`，如果它返回了 `DivisionError`，就用 `0` 代替。

### 10.4 为什么这样更好

假设你忘了处理错误：

```rill
flow bad_divide(a: int, b: int) -> int {
  divide(a, b)   // 编译错误！
}
```

Rill 会告诉你：

```
错误：未处理的错误轨道 DivisionError
```

这样错误在写代码的时候就被发现了，而不是等到程序上线后才出问题。

### 10.5 练习

写一个 Flow `parse_positive_number`，它接收一个字符串，如果是正整数就返回这个整数，否则返回错误。

---

## 11. 实战：做一个待办事项程序

### 11.1 需求

我们要做一个简单的待办事项程序，支持：

1. 添加待办事项
2. 标记待办事项为已完成
3. 查看所有待办事项

### 11.2 完整代码

```rill
module todo

// 定义一个待办事项
track TodoItem {
  id: int,
  text: string,
  done: bool
}

// 定义一个待办列表
track TodoList {
  items: list<TodoItem>,
  next_id: int
}

// 创建一个新的空列表
flow new_list() -> TodoList {
  TodoList {
    items: [],
    next_id: 1
  }
}

// 添加一个待办事项
flow add(list: TodoList, text: string) -> TodoList {
  let new_item = TodoItem {
    id: list.next_id,
    text: text,
    done: false
  }

  TodoList {
    items: list.items ++ [new_item],
    next_id: list.next_id + 1
  }
}

// 标记待办事项为已完成
flow complete(list: TodoList, id: int) -> TodoList {
  let new_items = list.items
    | map (item => {
        if item.id == id {
          TodoItem {
            id: item.id,
            text: item.text,
            done: true
          }
        } else {
          item
        }
      })

  TodoList {
    items: new_items,
    next_id: list.next_id
  }
}

// 显示待办事项
flow show(list: TodoList) -> unit via console {
  list.items
    | each (item => {
        let status = if item.done { "[已完成]" } else { "[未完成]" }
        status ++ " " ++ item.text | print
      })
}

// 主程序
flow main() via console {
  new_list()
    | add("学习 Rill")
    | add("买牛奶")
    | add("锻炼身体")
    | complete(2)
    | show
}
```

### 11.3 运行结果

```
[未完成] 学习 Rill
[已完成] 买牛奶
[未完成] 锻炼身体
```

### 11.4 代码解释

1. `TodoItem`：单个待办事项，有 id、文字内容、是否完成
2. `TodoList`：待办列表，包含所有事项和下一个 id
3. `new_list()`：创建一个空列表
4. `add(list, text)`：在列表末尾添加新事项，返回新列表
5. `complete(list, id)`：找到对应 id 的事项，标记为完成
6. `show(list)`：打印所有事项
7. `main()`：按顺序执行添加和完成操作

注意：因为 Rill 默认变量不可变，所以 `add` 和 `complete` 都是返回一个新列表，而不是修改原来的列表。

---

## 12. 练习答案

### 练习 1：打印你的名字

```rill
flow main() {
  "你好，张三！" | print
}
```

### 练习 2：用变量存储年龄

```rill
flow main() {
  let age = 20
  "我今年 " ++ age | print
}
```

### 练习 3：计算 5 年后的年龄

```rill
flow main() {
  let age = 20
  "5 年后我 " ++ (age + 5) | print
}
```

### 练习 4：double Flow

```rill
flow double(x: int) -> int {
  x * 2
}

flow main() {
  3
    | double
    | double
    | print
}
```

### 练习 5：判断奇偶

```rill
flow is_even(n: int) -> string {
  if n % 2 == 0 {
    "偶数"
  } else {
    "奇数"
  }
}

flow main() {
  is_even(4) | print   // 偶数
  is_even(7) | print   // 奇数
}
```

### 练习 6：列表过滤和映射

```rill
flow main() {
  [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
    | filter (x => x % 2 == 0)
    | map (x => x * 2)
    | print
}
```

### 练习 7：红绿灯轨道

```rill
track TrafficLight {
  state Red    {}
  state Yellow {}
  state Green  {}

  transition Red    -> Green
  transition Green  -> Yellow
  transition Yellow -> Red
}

flow next(light: TrafficLight) -> TrafficLight {
  match light {
    TrafficLight::Red {}    -> TrafficLight::Green {}
    TrafficLight::Green {}  -> TrafficLight::Yellow {}
    TrafficLight::Yellow {} -> TrafficLight::Red {}
  }
}
```

---

## 13. 下一步学什么

读完这份教程后，你已经掌握了 Rill 的基础。接下来可以学习：

1. **更复杂的轨道状态机**：比如订单系统、审批流程
2. **持久化**：让数据在程序重启后依然存在
3. **并发编程**：同时处理多个任务
4. **模块和包管理**：组织大型项目
5. **网络编程**：做一个真正的网站后端

### 推荐学习路径

| 阶段 | 时间 | 目标 |
|------|------|------|
| 基础语法 | 1 周 | 能写简单程序 |
| 轨道与状态机 | 1 周 | 能设计业务状态 |
| 错误与副作用 | 1 周 | 能写健壮的程序 |
| 实战项目 | 2 周 | 完成一个小系统 |

### 最后的话

编程不是背语法，而是**学会把复杂问题拆成小步骤**。

Rill 的设计目的，就是让你更容易地表达"数据如何流动、状态如何变化"。多写、多试、多改，你很快就能做出有用的东西。

祝学习愉快！
