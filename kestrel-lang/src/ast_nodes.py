"""Kestrel 语言 AST (抽象语法树) 节点定义"""

from dataclasses import dataclass, field
from typing import Optional, Any


# ─── 类型 ───────────────────────────────────────────

class KestrelType:
    """Kestrel 类型基类"""
    def __repr__(self):
        return self.__class__.__name__


class PrimitiveType(KestrelType):
    def __init__(self, name: str):
        self.name = name

    def __repr__(self):
        return self.name


class OptionalType(KestrelType):
    def __init__(self, inner: KestrelType):
        self.inner = inner

    def __repr__(self):
        return f"{self.inner}?"


class ListType(KestrelType):
    def __init__(self, inner: KestrelType):
        self.inner = inner

    def __repr__(self):
        return f"List<{self.inner}>"


class MapType(KestrelType):
    def __init__(self, key_type: KestrelType, value_type: KestrelType):
        self.key_type = key_type
        self.value_type = value_type

    def __repr__(self):
        return f"Map<{self.key_type}, {self.value_type}>"


class StructType(KestrelType):
    def __init__(self, name: str, fields: dict):
        self.name = name
        self.fields = fields

    def __repr__(self):
        return f"type {self.name}"


class FunctionType(KestrelType):
    def __init__(self, params: list, return_type: Optional[KestrelType]):
        self.params = params
        self.return_type = return_type

    def __repr__(self):
        return f"fn({', '.join(map(str, self.params))}) -> {self.return_type or 'void'}"


# ─── AST 节点 ────────────────────────────────────────

class AstNode:
    """AST 节点基类"""
    pass


# 字面量
@dataclass
class Literal(AstNode):
    value: Any
    line: int = 0


# 标识符
@dataclass
class Identifier(AstNode):
    name: str
    line: int = 0


# 二元运算
@dataclass
class BinaryOp(AstNode):
    left: AstNode
    operator: str
    right: AstNode
    line: int = 0


# 一元运算
@dataclass
class UnaryOp(AstNode):
    operator: str
    operand: AstNode
    line: int = 0


# 变量声明
@dataclass
class LetStmt(AstNode):
    name: str
    value: AstNode
    mutable: bool = False
    type_annotation: Optional[KestrelType] = None
    line: int = 0


# 赋值
@dataclass
class AssignExpr(AstNode):
    name: str
    value: AstNode
    line: int = 0


# 块
@dataclass
class Block(AstNode):
    statements: list = field(default_factory=list)
    line: int = 0


# 函数定义
@dataclass
class FnDef(AstNode):
    name: str
    params: list  # list of (name, type_annotation)
    body: Block
    return_type: Optional[KestrelType] = None
    is_async: bool = False
    line: int = 0


# 函数字面量（匿名函数）
@dataclass
class FnLiteral(AstNode):
    params: list
    body: Block
    return_type: Optional[KestrelType] = None
    line: int = 0


# 函数调用
@dataclass
class FnCall(AstNode):
    callee: AstNode
    args: list = field(default_factory=list)
    named_args: dict = field(default_factory=dict)  # 命名参数
    line: int = 0


# 方法调用 (obj.method(args))
@dataclass
class MethodCall(AstNode):
    object_: AstNode
    method: str
    args: list = field(default_factory=list)
    line: int = 0


# 属性访问
@dataclass
class PropertyAccess(AstNode):
    object_: AstNode
    property_name: str
    line: int = 0


# 索引访问
@dataclass
class IndexAccess(AstNode):
    object_: AstNode
    index: AstNode
    line: int = 0


# 返回语句
@dataclass
class ReturnStmt(AstNode):
    value: Optional[AstNode] = None
    line: int = 0


# If 表达式
@dataclass
class IfExpr(AstNode):
    condition: AstNode
    then_branch: Block
    else_ifs: list = field(default_factory=list)  # list of (condition, block)
    else_branch: Optional[Block] = None
    line: int = 0


# Match 表达式
@dataclass
class MatchExpr(AstNode):
    value: AstNode
    cases: list = field(default_factory=list)  # list of (pattern, guard, body)
    line: int = 0


# Match 模式
@dataclass
class Pattern(AstNode):
    kind: str  # 'literal', 'identifier', 'wildcard'
    value: Any = None
    line: int = 0


# Try-Catch 表达式
@dataclass
class TryExpr(AstNode):
    try_block: Block
    catch_var: Optional[str] = None
    catch_block: Optional[Block] = None
    line: int = 0


# 列表字面量
@dataclass
class ListLiteral(AstNode):
    elements: list = field(default_factory=list)
    line: int = 0


# Map 字面量
@dataclass
class MapLiteral(AstNode):
    entries: list = field(default_factory=list)  # list of (key, value)
    line: int = 0


# 管道表达式
@dataclass
class PipeExpr(AstNode):
    left: AstNode
    right: FnCall  # 管道右侧必须是函数调用
    line: int = 0


# 类型定义
@dataclass
class TypeDef(AstNode):
    name: str
    fields: list  # list of (name, type_annotation)
    line: int = 0


# 路由定义
@dataclass
class RouteDef(AstNode):
    method: str        # GET, POST, PUT, DELETE, PATCH
    path: str          # 路径模式，如 "/users/:id"
    handler: FnDef     # 处理函数
    line: int = 0


# HTML 模板块
@dataclass
class HtmlBlock(AstNode):
    content: str       # 原始 HTML 内容（含模板表达式标记）
    line: int = 0


# 字符串插值
@dataclass
class StringInterpolation(AstNode):
    parts: list = field(default_factory=list)  # list of (str | AstNode)
    line: int = 0


# 数据库查询表达式
@dataclass
class DbQuery(AstNode):
    table: Optional[str] = None
    operation: Optional[str] = None  # find, insert, update, delete, query, execute
    args: list = field(default_factory=list)
    chain: list = field(default_factory=list)  # list of (method, args)
    line: int = 0


# Await 表达式
@dataclass
class AwaitExpr(AstNode):
    value: AstNode
    line: int = 0


# For 循环
@dataclass
class ForStmt(AstNode):
    var_name: str
    iterable: AstNode
    body: Block
    line: int = 0


# While 循环
@dataclass
class WhileStmt(AstNode):
    condition: AstNode
    body: Block
    line: int = 0


# Break / Continue
@dataclass
class BreakStmt(AstNode):
    line: int = 0


@dataclass
class ContinueStmt(AstNode):
    line: int = 0


# Import 语句
@dataclass
class ImportStmt(AstNode):
    path: str
    alias: Optional[str] = None
    line: int = 0


# 程序根节点
@dataclass
class Program(AstNode):
    statements: list = field(default_factory=list)