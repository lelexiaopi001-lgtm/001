"""Kestrel 解释器 - 树遍历执行 AST"""

import re
import asyncio
from src.tokens import Token, TokenType
from src.ast_nodes import *
from src.environment import Environment, GlobalEnvironment, KestrelObject
from src.errors import RuntimeError, ReturnSignal, BreakSignal, ContinueSignal


class Interpreter:
    def __init__(self, filename: str = "<stdin>"):
        self.filename = filename
        self.global_env = GlobalEnvironment()
        self.routes: list = []  # 收集的路由定义
        self._route_server = None

    def interpret(self, program: Program):
        """执行程序"""
        result = None
        try:
            for stmt in program.statements:
                result = self._evaluate(stmt, self.global_env)
        except ReturnSignal as e:
            result = e.value

        # 执行完成后，如果有路由定义，启动 HTTP 服务器
        if self.routes:
            self._start_route_server()

        return result

    # ── 核心评估 ──────────────────────────────────────

    def _evaluate(self, node: AstNode, env: Environment):
        """评估 AST 节点"""
        method_name = f'_eval_{type(node).__name__}'
        method = getattr(self, method_name, None)
        if method:
            return method(node, env)
        raise RuntimeError(f"未实现的节点类型: {type(node).__name__}")

    # ── 字面量 ─────────────────────────────────────────

    def _eval_Literal(self, node: Literal, env: Environment):
        return node.value

    def _eval_Identifier(self, node: Identifier, env: Environment):
        return env.get(node.name)

    # ── 运算符 ─────────────────────────────────────────

    def _eval_BinaryOp(self, node: BinaryOp, env: Environment):
        left = self._evaluate(node.left, env)
        right = self._evaluate(node.right, env)

        # 短路求值
        if node.operator == 'and':
            return left and right
        if node.operator == 'or':
            return left or right

        left = self._to_python(left)
        right = self._to_python(right)

        ops = {
            '+': lambda a, b: a + b,
            '-': lambda a, b: a - b,
            '*': lambda a, b: a * b,
            '/': lambda a, b: a / b,
            '%': lambda a, b: a % b,
            '==': lambda a, b: a == b,
            '!=': lambda a, b: a != b,
            '<': lambda a, b: a < b,
            '>': lambda a, b: a > b,
            '<=': lambda a, b: a <= b,
            '>=': lambda a, b: a >= b,
        }

        if node.operator in ops:
            try:
                return ops[node.operator](left, right)
            except TypeError:
                raise RuntimeError(f"类型错误: {type(left).__name__} {node.operator} {type(right).__name__}")

        raise RuntimeError(f"未知运算符: {node.operator}")

    def _eval_UnaryOp(self, node: UnaryOp, env: Environment):
        operand = self._evaluate(node.operand, env)

        if node.operator == '!':
            return not operand
        if node.operator == '-':
            return -self._to_python(operand)

        raise RuntimeError(f"未知一元运算符: {node.operator}")

    # ── 变量和赋值 ────────────────────────────────────

    def _eval_LetStmt(self, node: LetStmt, env: Environment):
        value = self._evaluate(node.value, env)
        env.define(node.name, value, mutable=node.mutable,
                   type_annotation=node.type_annotation)
        return value

    def _eval_AssignExpr(self, node: AssignExpr, env: Environment):
        value = self._evaluate(node.value, env)
        env.assign(node.name, value)
        return value

    # ── 函数 ───────────────────────────────────────────

    def _eval_FnDef(self, node: FnDef, env: Environment):
        fn = KestrelFunction(
            name=node.name,
            params=node.params,
            body=node.body,
            env=env,
            is_async=node.is_async,
            interpreter=self
        )
        env.define(node.name, fn)
        return fn

    def _eval_FnLiteral(self, node: FnLiteral, env: Environment):
        return KestrelFunction(
            name="<anonymous>",
            params=node.params,
            body=node.body,
            env=env,
            is_async=False,
            interpreter=self
        )

    def _eval_FnCall(self, node: FnCall, env: Environment):
        callee = self._evaluate(node.callee, env)
        args = [self._evaluate(arg, env) for arg in node.args]

        # 评估命名参数
        named_args = {}
        if node.named_args:
            for name, arg_node in node.named_args.items():
                named_args[name] = self._evaluate(arg_node, env)

        if isinstance(callee, KestrelFunction):
            return callee.call(args, self)
        elif callable(callee):
            if named_args:
                return callee(*args, **named_args)
            return callee(*args)
        else:
            raise RuntimeError(f"'{callee}' 不是可调用的函数")

    def _eval_MethodCall(self, node: MethodCall, env: Environment):
        obj = self._evaluate(node.object_, env)
        args = [self._evaluate(arg, env) for arg in node.args]

        # 尝试获取方法
        method = getattr(obj, node.method, None)
        if method is None:
            if isinstance(obj, dict):
                method = obj.get(node.method)
            elif isinstance(obj, KestrelObject):
                method = obj._fields.get(node.method)

        if method is None:
            raise RuntimeError(f"对象没有方法 '{node.method}'")

        if callable(method):
            return method(*args)
        if isinstance(method, KestrelFunction):
            return method.call(args, self)
        return method

    def _eval_PropertyAccess(self, node: PropertyAccess, env: Environment):
        obj = self._evaluate(node.object_, env)

        if isinstance(obj, dict):
            if node.property_name in obj:
                return obj[node.property_name]
            raise RuntimeError(f"Map 没有键 '{node.property_name}'")

        if isinstance(obj, KestrelObject):
            if node.property_name in obj._fields:
                return obj._fields[node.property_name]
            raise RuntimeError(f"'{obj.type_name()}' 没有字段 '{node.property_name}'")

        # 属性访问
        if hasattr(obj, node.property_name):
            return getattr(obj, node.property_name)

        raise RuntimeError(f"无法访问 '{node.property_name}'")

    def _eval_IndexAccess(self, node: IndexAccess, env: Environment):
        obj = self._evaluate(node.object_, env)
        index = self._evaluate(node.index, env)

        if isinstance(obj, (list, str, tuple)):
            idx = self._to_python(index)
            if not isinstance(idx, int):
                raise RuntimeError("索引必须是整数")
            return obj[idx]

        if isinstance(obj, dict):
            return obj.get(index, None)

        raise RuntimeError(f"无法对 {type(obj).__name__} 进行索引访问")

    # ── 控制流 ─────────────────────────────────────────

    def _eval_Block(self, node: Block, env: Environment):
        result = None
        for stmt in node.statements:
            try:
                result = self._evaluate(stmt, env)
            except ReturnSignal as e:
                raise e
            except BreakSignal:
                raise
            except ContinueSignal:
                raise
        return result

    def _eval_ReturnStmt(self, node: ReturnStmt, env: Environment):
        value = None
        if node.value:
            value = self._evaluate(node.value, env)
        raise ReturnSignal(value)

    def _eval_IfExpr(self, node: IfExpr, env: Environment):
        condition = self._evaluate(node.condition, env)
        if condition:
            return self._evaluate(node.then_branch, env)

        for elif_cond, elif_block in node.else_ifs:
            if self._evaluate(elif_cond, env):
                return self._evaluate(elif_block, env)

        if node.else_branch:
            return self._evaluate(node.else_branch, env)

        return None

    def _eval_MatchExpr(self, node: MatchExpr, env: Environment):
        value = self._evaluate(node.value, env)

        for pattern, guard, body in node.cases:
            if self._pattern_match(pattern, value, env):
                if guard is None or self._evaluate(guard, env):
                    return self._evaluate(body, env)

        raise RuntimeError(f"match 表达式没有匹配的模式: {value}")

    def _pattern_match(self, pattern: Pattern, value, env: Environment) -> bool:
        if pattern.kind == 'wildcard':
            return True
        if pattern.kind == 'literal':
            return value == pattern.value
        if pattern.kind == 'identifier':
            env.define(pattern.value, value)
            return True
        return False

    def _eval_TryExpr(self, node: TryExpr, env: Environment):
        try:
            return self._evaluate(node.try_block, env)
        except Exception as e:
            if node.catch_block:
                catch_env = Environment(env)
                catch_env.define(node.catch_var, str(e))
                return self._evaluate(node.catch_block, catch_env)
            raise

    # ── 循环 ───────────────────────────────────────────

    def _eval_ForStmt(self, node: ForStmt, env: Environment):
        iterable = self._evaluate(node.iterable, env)
        iterable = self._to_python(iterable)

        if not hasattr(iterable, '__iter__'):
            raise RuntimeError(f"无法迭代 {type(iterable).__name__}")

        result = None
        for item in iterable:
            loop_env = Environment(env)
            loop_env.define(node.var_name, item)
            try:
                result = self._evaluate(node.body, loop_env)
            except BreakSignal:
                break
            except ContinueSignal:
                continue

        return result

    def _eval_WhileStmt(self, node: WhileStmt, env: Environment):
        result = None
        while self._evaluate(node.condition, env):
            try:
                result = self._evaluate(node.body, env)
            except BreakSignal:
                break
            except ContinueSignal:
                continue
        return result

    def _eval_BreakStmt(self, node: BreakStmt, env: Environment):
        raise BreakSignal()

    def _eval_ContinueStmt(self, node: ContinueStmt, env: Environment):
        raise ContinueSignal()

    # ── 数据结构 ───────────────────────────────────────

    def _eval_ListLiteral(self, node: ListLiteral, env: Environment):
        return [self._evaluate(elem, env) for elem in node.elements]

    def _eval_MapLiteral(self, node: MapLiteral, env: Environment):
        result = {}
        for key, value in node.entries:
            result[key] = self._evaluate(value, env)
        return result

    # ── 管道 ───────────────────────────────────────────

    def _eval_PipeExpr(self, node: PipeExpr, env: Environment):
        left = self._evaluate(node.left, env)

        # 将 left 作为第一个参数传递给 right 函数
        fn_call = node.right
        callee = self._evaluate(fn_call.callee, env)
        args = [self._evaluate(arg, env) for arg in fn_call.args]

        # 管道语义: data |> fn(args)  =>  fn(data, args...)
        if isinstance(callee, KestrelFunction):
            return callee.call([left] + args, self)
        elif callable(callee):
            return callee(left, *args)
        else:
            raise RuntimeError(f"管道右侧必须是可调用的函数")

    # ── 类型定义 ───────────────────────────────────────

    def _eval_TypeDef(self, node: TypeDef, env: Environment):
        # 类型定义在解析时已注册到 parser.type_aliases
        # 运行时创建一个构造函数
        def constructor(**kwargs):
            return KestrelObject(node.name, kwargs)

        constructor.__name__ = node.name
        env.define(node.name, constructor)
        return None

    # ── 路由定义 ───────────────────────────────────────

    def _eval_RouteDef(self, node: RouteDef, env: Environment):
        # 注册路由，稍后启动服务器
        self.routes.append(node)
        return None

    def _start_route_server(self):
        """启动 HTTP 路由服务器"""
        from src.stdlib import start_route_server
        start_route_server(self.routes, self)

    # ── HTML 模板 ──────────────────────────────────────

    def _eval_HtmlBlock(self, node: HtmlBlock, env: Environment):
        """评估 HTML 模板块"""
        return self._render_html_template(node.content, env)

    def _render_html_template(self, content: str, env: Environment) -> str:
        """渲染 HTML 模板，处理嵌入的表达式"""
        result = []
        i = 0
        while i < len(content):
            # 查找 { 和 } 标记的表达式
            if content[i] == '{' and i + 1 < len(content) and content[i+1] != '{':
                # 找到匹配的 }
                depth = 1
                j = i + 1
                while j < len(content) and depth > 0:
                    if content[j] == '{':
                        depth += 1
                    elif content[j] == '}':
                        depth -= 1
                    j += 1
                if depth == 0:
                    expr_str = content[i+1:j-1].strip()
                    # 处理特殊语法
                    try:
                        value = self._evaluate_template_expr(expr_str, env)
                        result.append(str(self._to_python(value)))
                    except Exception as e:
                        result.append(f"<!-- Error: {e} -->")
                    i = j
                    continue
            elif content[i:i+2] == '{{':
                result.append('{')
                i += 2
                continue
            elif content[i:i+2] == '}}':
                result.append('}')
                i += 2
                continue

            result.append(content[i])
            i += 1

        return ''.join(result)

    def _evaluate_template_expr(self, expr_str: str, env: Environment):
        """评估 HTML 模板中的表达式"""
        expr_str = expr_str.strip()

        # 处理 for 循环
        for_match = re.match(r'^for\s+(\w+)\s+in\s+(.+)$', expr_str, re.DOTALL)
        if for_match:
            var_name = for_match.group(1)
            iter_expr = for_match.group(2).strip()
            # 解析迭代表达式
            from src.lexer import Lexer
            from src.parser import Parser
            lexer = Lexer(iter_expr)
            tokens = lexer.tokenize()
            parser = Parser(tokens)
            iter_node = parser._parse_expression()
            iterable = self._evaluate(iter_node, env)

            result = []
            for item in self._to_python(iterable):
                loop_env = Environment(env)
                loop_env.define(var_name, item)
                result.append(str(item))
            return ''.join(result)

        # 处理 if 表达式
        if_match = re.match(r'^if\s+(.+)$', expr_str, re.DOTALL)
        if if_match:
            from src.lexer import Lexer
            from src.parser import Parser
            lexer = Lexer(if_match.group(1))
            tokens = lexer.tokenize()
            parser = Parser(tokens)
            cond_node = parser._parse_expression()
            if self._evaluate(cond_node, env):
                return self._to_python(self._evaluate(cond_node, env))
            return ''

        # 普通表达式
        from src.lexer import Lexer
        from src.parser import Parser
        lexer = Lexer(expr_str)
        tokens = lexer.tokenize()
        parser = Parser(tokens)
        expr_node = parser._parse_expression()
        return self._evaluate(expr_node, env)

    # ── 字符串插值 ────────────────────────────────────

    def _eval_StringInterpolation(self, node: StringInterpolation, env: Environment):
        result = []
        for part in node.parts:
            if isinstance(part, str):
                result.append(part)
            else:
                value = self._evaluate(part, env)
                result.append(str(self._to_python(value)))
        return ''.join(result)

    # ── 数据库查询 ────────────────────────────────────

    def _eval_DbQuery(self, node: DbQuery, env: Environment):
        """评估数据库查询表达式"""
        db = env.get('db')
        if db is None:
            raise RuntimeError("数据库模块未初始化")

        table = node.table
        operation = node.operation
        args = [self._evaluate(arg, env) for arg in node.args]

        # 模块级操作 (如 db.connect)
        if table is None:
            if hasattr(db, operation):
                method = getattr(db, operation)
                if callable(method):
                    return method(*args)
            raise RuntimeError(f"数据库模块没有操作 '{operation}'")

        # 执行数据库操作
        result = db.execute(table, operation, args)

        # 链式调用
        for method, method_args in node.chain:
            evaluated_args = [self._evaluate(arg, env) for arg in method_args]
            if hasattr(result, method):
                result = getattr(result, method)(*evaluated_args)
            elif callable(getattr(result, method, None)):
                result = getattr(result, method)(*evaluated_args)
            else:
                raise RuntimeError(f"数据库结果没有方法 '{method}'")

        return result

    # ── Await ──────────────────────────────────────────

    def _eval_AwaitExpr(self, node: AwaitExpr, env: Environment):
        value = self._evaluate(node.value, env)
        if asyncio.iscoroutine(value):
            return asyncio.run(value)
        return value

    # ── Import ─────────────────────────────────────────

    def _eval_ImportStmt(self, node: ImportStmt, env: Environment):
        import os
        import importlib.util

        path = node.path
        if not os.path.isabs(path):
            # 相对于当前文件
            base_dir = os.path.dirname(os.path.abspath(self.filename))
            if self.filename == "<stdin>":
                base_dir = os.getcwd()
            path = os.path.join(base_dir, path)

        name = node.alias or os.path.splitext(os.path.basename(path))[0]

        if path.endswith('.ks'):
            # 导入 Kestrel 模块
            with open(path, 'r') as f:
                source = f.read()
            from src.lexer import Lexer
            from src.parser import Parser
            lexer = Lexer(source, path)
            tokens = lexer.tokenize()
            parser = Parser(tokens, path)
            parser.type_aliases = self.global_env._vars.get('__types__', {})
            program = parser.parse()

            module_env = Environment()
            for stmt in program.statements:
                self._evaluate(stmt, module_env)

            # 创建模块对象
            module = type('KestrelModule', (), {})()
            for k, v in module_env._vars.items():
                setattr(module, k, v)
            env.define(name, module)
        else:
            raise RuntimeError(f"只能导入 .ks 文件: {path}")

        return None

    # ── 辅助方法 ───────────────────────────────────────

    def _to_python(self, value):
        """将 Kestrel 值转换为 Python 原生值"""
        if isinstance(value, KestrelObject):
            return value.unwrap()
        return value

    def _eval_template_in_content(self, content: str, env: Environment) -> str:
        """处理 HTML 内容中的模板表达式 (用于运行时)"""
        return self._render_html_template(content, env)


class KestrelFunction:
    """Kestrel 函数对象"""

    def __init__(self, name: str, params: list, body: Block, env: Environment,
                 is_async: bool = False, interpreter=None):
        self.name = name
        self.params = params
        self.body = body
        self.env = env  # 闭包环境
        self.is_async = is_async
        self.interpreter = interpreter

    def call(self, args: list, interpreter):
        """调用函数"""
        # 创建新的局部环境
        fn_env = Environment(self.env)

        # 绑定参数
        for i, (param_name, param_type) in enumerate(self.params):
            if i < len(args):
                value = args[i]
            else:
                value = None  # 默认值
            fn_env.define(param_name, value)

        # 执行函数体
        try:
            result = interpreter._evaluate(self.body, fn_env)
            return result
        except ReturnSignal as e:
            return e.value

    def __call__(self, *args):
        """允许直接调用（用于 Python 互操作）"""
        if self.interpreter:
            return self.call(list(args), self.interpreter)
        raise RuntimeError("无法调用：缺少解释器引用")

    def __repr__(self):
        params_str = ", ".join(p[0] for p in self.params)
        return f"<fn {self.name}({params_str})>"