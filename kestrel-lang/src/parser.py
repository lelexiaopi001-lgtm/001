"""Kestrel 语法解析器 (Parser) - 将 Token 流转换为 AST"""

from src.tokens import Token, TokenType
from src.ast_nodes import *
from src.errors import ParseError


class Parser:
    def __init__(self, tokens: list, filename: str = "<stdin>"):
        self.tokens = tokens
        self.filename = filename
        self.pos = 0
        # 类型别名表
        self.type_aliases: dict = {}

    # ── 顶层 ──────────────────────────────────────────

    def parse(self) -> Program:
        """解析整个程序"""
        statements = []
        while not self._is_at_end():
            stmt = self._parse_statement()
            if stmt:
                statements.append(stmt)
        return Program(statements)

    def _parse_statement(self):
        """解析一条语句"""
        token = self._peek()

        if token.type == TokenType.LET:
            return self._parse_let_stmt()
        if token.type == TokenType.FN:
            # 检查是函数定义(fn name)还是匿名函数(fn ())
            if self.pos + 1 < len(self.tokens) and self.tokens[self.pos + 1].type == TokenType.IDENTIFIER:
                return self._parse_fn_def()
            else:
                # 匿名函数作为表达式语句
                expr = self._parse_expression()
                self._consume_optional(TokenType.SEMICOLON)
                return expr
        if token.type == TokenType.TYPE:
            return self._parse_type_def()
        if token.type == TokenType.ROUTE:
            return self._parse_route_def()
        if token.type == TokenType.HTML:
            return self._parse_html_block()
        if token.type == TokenType.RETURN:
            return self._parse_return_stmt()
        if token.type == TokenType.IMPORT:
            return self._parse_import_stmt()
        if token.type == TokenType.FOR:
            return self._parse_for_stmt()
        if token.type == TokenType.WHILE:
            return self._parse_while_stmt()
        if token.type == TokenType.BREAK:
            self._advance()
            return BreakStmt(line=token.line)
        if token.type == TokenType.CONTINUE:
            self._advance()
            return ContinueStmt(line=token.line)

        # 赋值语句 (identifier = expr)
        if token.type == TokenType.IDENTIFIER:
            # 检查下一个 token 是否为 =
            if self.pos + 1 < len(self.tokens) and self.tokens[self.pos + 1].type == TokenType.ASSIGN:
                name = self._advance().value
                self._advance()  # skip =
                value = self._parse_expression()
                self._consume_optional(TokenType.SEMICOLON)
                return AssignExpr(name=name, value=value, line=token.line)

        # 表达式语句
        expr = self._parse_expression()
        self._consume_optional(TokenType.SEMICOLON)
        return expr

    # ── 语句解析 ──────────────────────────────────────

    def _parse_let_stmt(self):
        """解析 let 声明"""
        line = self._advance().line  # let

        mutable = False
        if self._match(TokenType.MUT):
            mutable = True

        name = self._consume(TokenType.IDENTIFIER, "期望变量名").value

        type_annotation = None
        if self._match(TokenType.COLON):
            type_annotation = self._parse_type()

        self._consume(TokenType.ASSIGN, "期望 '='")

        value = self._parse_expression()
        self._consume_optional(TokenType.SEMICOLON)

        return LetStmt(
            name=name,
            value=value,
            mutable=mutable,
            type_annotation=type_annotation,
            line=line
        )

    def _parse_fn_def(self):
        """解析函数定义"""
        line = self._advance().line  # fn

        is_async = False
        if self._match(TokenType.ASYNC):
            is_async = True

        name = self._consume(TokenType.IDENTIFIER, "期望函数名").value

        self._consume(TokenType.LPAREN, "期望 '('")
        params = self._parse_params()
        self._consume(TokenType.RPAREN, "期望 ')'")

        return_type = None
        if self._match(TokenType.ARROW):
            return_type = self._parse_type()

        body = self._parse_block()

        return FnDef(
            name=name,
            params=params,
            body=body,
            return_type=return_type,
            is_async=is_async,
            line=line
        )

    def _parse_params(self):
        """解析函数参数列表"""
        params = []
        if self._peek().type != TokenType.RPAREN:
            while True:
                name = self._consume(TokenType.IDENTIFIER, "期望参数名").value
                type_annotation = None
                if self._match(TokenType.COLON):
                    type_annotation = self._parse_type()
                params.append((name, type_annotation))
                if not self._match(TokenType.COMMA):
                    break
        return params

    def _parse_type_def(self):
        """解析类型定义"""
        line = self._advance().line  # type
        name = self._consume(TokenType.IDENTIFIER, "期望类型名").value
        self._consume(TokenType.LBRACE, "期望 '{'")

        fields = []
        while self._peek().type != TokenType.RBRACE:
            field_name = self._consume(TokenType.IDENTIFIER, "期望字段名").value
            self._consume(TokenType.COLON, "期望 ':'")
            field_type = self._parse_type()
            fields.append((field_name, field_type))
            self._consume_optional(TokenType.COMMA)

        self._consume(TokenType.RBRACE, "期望 '}'")

        # 注册类型别名
        self.type_aliases[name] = StructType(name, dict(fields))
        return TypeDef(name=name, fields=fields, line=line)

    def _parse_route_def(self):
        """解析路由定义"""
        line = self._advance().line  # route

        method = self._consume(TokenType.IDENTIFIER, "期望 HTTP 方法 (GET/POST/PUT/DELETE/PATCH)").value
        method = method.upper()

        path = self._consume(TokenType.STRING, "期望路径字符串").value

        self._consume(TokenType.ARROW, "期望 '->'")

        handler = self._parse_fn_def()

        return RouteDef(method=method, path=path, handler=handler, line=line)

    def _parse_html_block(self):
        """解析 HTML 块"""
        line = self._advance().line  # html
        self._consume(TokenType.LBRACE, "期望 '{'")
        content = self._consume(TokenType.HTML_CONTENT, "期望 HTML 内容").value
        self._consume(TokenType.RBRACE, "期望 '}'")
        return HtmlBlock(content=content, line=line)

    def _parse_return_stmt(self):
        """解析 return 语句"""
        line = self._advance().line  # return
        value = None
        if self._peek().type not in (TokenType.RBRACE, TokenType.SEMICOLON, TokenType.EOF):
            value = self._parse_expression()
        self._consume_optional(TokenType.SEMICOLON)
        return ReturnStmt(value=value, line=line)

    def _parse_import_stmt(self):
        """解析 import 语句"""
        line = self._advance().line  # import
        path = self._consume(TokenType.STRING, "期望导入路径").value
        alias = None
        if self._match(TokenType.AS):
            alias = self._consume(TokenType.IDENTIFIER, "期望别名").value
        self._consume_optional(TokenType.SEMICOLON)
        return ImportStmt(path=path, alias=alias, line=line)

    def _parse_for_stmt(self):
        """解析 for 循环"""
        line = self._advance().line  # for
        var_name = self._consume(TokenType.IDENTIFIER, "期望循环变量").value
        self._consume(TokenType.IN, "期望 'in'")
        iterable = self._parse_expression()
        body = self._parse_block()
        return ForStmt(var_name=var_name, iterable=iterable, body=body, line=line)

    def _parse_while_stmt(self):
        """解析 while 循环"""
        line = self._advance().line  # while
        condition = self._parse_expression()
        body = self._parse_block()
        return WhileStmt(condition=condition, body=body, line=line)

    def _parse_block(self):
        """解析代码块 { ... }"""
        line = self._peek().line
        self._consume(TokenType.LBRACE, "期望 '{'")
        statements = []
        while self._peek().type != TokenType.RBRACE and not self._is_at_end():
            stmt = self._parse_statement()
            if stmt:
                statements.append(stmt)
        self._consume(TokenType.RBRACE, "期望 '}'")
        return Block(statements=statements, line=line)

    # ── 表达式解析 (Pratt Parser) ────────────────────

    def _parse_expression(self):
        """解析表达式"""
        return self._parse_pipe()

    def _parse_pipe(self):
        """解析管道表达式"""
        expr = self._parse_logic()

        while self._match(TokenType.PIPE):
            # 管道右侧: 函数名 + 可选参数
            fn_name = self._consume(TokenType.IDENTIFIER, "期望管道函数名").value
            args = []
            named_args = {}
            if self._match(TokenType.LPAREN):
                args, named_args = self._parse_args()
                self._consume(TokenType.RPAREN, "期望 ')'")

            expr = PipeExpr(
                left=expr,
                right=FnCall(callee=Identifier(fn_name), args=args, named_args=named_args),
                line=expr.line
            )

        return expr

    def _parse_logic(self):
        """解析逻辑运算 (and, or)"""
        expr = self._parse_comparison()

        while self._peek().type in (TokenType.AND, TokenType.OR):
            op = self._advance().value
            right = self._parse_comparison()
            expr = BinaryOp(left=expr, operator=op, right=right, line=expr.line)

        return expr

    def _parse_comparison(self):
        """解析比较运算"""
        expr = self._parse_addition()

        while self._peek().type in (TokenType.EQ, TokenType.NEQ, TokenType.LT,
                                      TokenType.GT, TokenType.LTE, TokenType.GTE):
            op = self._advance().value
            right = self._parse_addition()
            expr = BinaryOp(left=expr, operator=op, right=right, line=expr.line)

        return expr

    def _parse_addition(self):
        """解析加减运算"""
        expr = self._parse_term()

        while self._peek().type in (TokenType.PLUS, TokenType.MINUS):
            op = self._advance().value
            right = self._parse_term()
            expr = BinaryOp(left=expr, operator=op, right=right, line=expr.line)

        return expr

    def _parse_term(self):
        """解析乘除运算"""
        expr = self._parse_unary()

        while self._peek().type in (TokenType.STAR, TokenType.SLASH, TokenType.PERCENT):
            op = self._advance().value
            right = self._parse_unary()
            expr = BinaryOp(left=expr, operator=op, right=right, line=expr.line)

        return expr

    def _parse_unary(self):
        """解析一元运算"""
        if self._peek().type in (TokenType.BANG, TokenType.MINUS):
            op = self._advance().value
            operand = self._parse_unary()
            return UnaryOp(operator=op, operand=operand, line=operand.line)

        return self._parse_postfix()

    def _parse_postfix(self):
        """解析后缀表达式（函数调用、属性访问、索引访问）"""
        expr = self._parse_primary()

        while True:
            token = self._peek()

            # 函数调用
            if token.type == TokenType.LPAREN:
                self._advance()
                args, named_args = self._parse_args()
                self._consume(TokenType.RPAREN, "期望 ')'")
                expr = FnCall(callee=expr, args=args, named_args=named_args, line=expr.line)
                continue

            # 方法调用 .method(args)
            if token.type == TokenType.DOT:
                self._advance()
                method = self._consume(TokenType.IDENTIFIER, "期望方法名").value
                if self._peek().type == TokenType.LPAREN:
                    self._advance()
                    args, named_args = self._parse_args()
                    self._consume(TokenType.RPAREN, "期望 ')'")
                    expr = MethodCall(object_=expr, method=method, args=args, line=expr.line)
                else:
                    expr = PropertyAccess(object_=expr, property_name=method, line=expr.line)
                continue

            # 索引访问 [index]
            if token.type == TokenType.LBRACKET:
                self._advance()
                index = self._parse_expression()
                self._consume(TokenType.RBRACKET, "期望 ']'")
                expr = IndexAccess(object_=expr, index=index, line=expr.line)
                continue

            break

        return expr

    def _parse_primary(self):
        """解析基本表达式"""
        token = self._peek()

        # 字面量
        if token.type == TokenType.INTEGER:
            return Literal(value=self._advance().value, line=token.line)
        if token.type == TokenType.FLOAT:
            return Literal(value=self._advance().value, line=token.line)
        if token.type == TokenType.STRING:
            return Literal(value=self._advance().value, line=token.line)
        if token.type == TokenType.BOOL:
            return Literal(value=self._advance().value, line=token.line)
        if token.type == TokenType.NULL:
            return Literal(value=self._advance().value, line=token.line)

        # 标识符
        if token.type == TokenType.IDENTIFIER:
            return Identifier(name=self._advance().value, line=token.line)

        # 分组表达式
        if token.type == TokenType.LPAREN:
            line = self._advance().line
            expr = self._parse_expression()
            self._consume(TokenType.RPAREN, "期望 ')'")
            return expr

        # 列表字面量
        if token.type == TokenType.LBRACKET:
            return self._parse_list_literal()

        # Map 字面量
        if token.type == TokenType.LBRACE:
            return self._parse_map_or_block()

        # 模板字符串
        if token.type == TokenType.BACKTICK:
            return self._parse_string_interpolation()

        # 函数字面量
        if token.type == TokenType.FN:
            return self._parse_fn_literal()

        # 控制流
        if token.type == TokenType.IF:
            return self._parse_if_expr()
        if token.type == TokenType.MATCH:
            return self._parse_match_expr()
        if token.type == TokenType.TRY:
            return self._parse_try_expr()

        # Await
        if token.type == TokenType.AWAIT:
            return self._parse_await_expr()

        # 数据库查询
        if token.type == TokenType.DB:
            return self._parse_db_query()

        raise ParseError(f"意外的 token: {token}", token.line, token.column)

    def _parse_list_literal(self):
        """解析列表字面量 [a, b, c]"""
        line = self._advance().line  # [
        elements = []
        if self._peek().type != TokenType.RBRACKET:
            while True:
                elements.append(self._parse_expression())
                if not self._match(TokenType.COMMA):
                    break
        self._consume(TokenType.RBRACKET, "期望 ']'")
        return ListLiteral(elements=elements, line=line)

    def _parse_map_or_block(self):
        """解析 Map 字面量（表达式上下文中 { 总是 Map 字面量）"""
        return self._parse_map_literal()

    def _parse_map_literal(self):
        """解析 Map 字面量 { key: value, ... }"""
        line = self._advance().line  # {
        entries = []
        if self._peek().type != TokenType.RBRACE:
            while True:
                key = self._consume(TokenType.IDENTIFIER, "期望键名").value
                self._consume(TokenType.COLON, "期望 ':'")
                value = self._parse_expression()
                entries.append((key, value))
                if not self._match(TokenType.COMMA):
                    break
        self._consume(TokenType.RBRACE, "期望 '}'")
        return MapLiteral(entries=entries, line=line)

    def _parse_string_interpolation(self):
        """解析模板字符串 `...${expr}...` """
        line = self._advance().line  # `
        parts = []

        while self._peek().type == TokenType.TEMPLATE_TEXT:
            text = self._advance().value
            parts.append(text)

            if self._match(TokenType.TEMPLATE_EXPR_START):
                # 读取表达式原始内容
                expr_token = self._consume(TokenType.TEMPLATE_EXPR, "期望模板表达式内容")
                expr_str = expr_token.value

                # 用子词法分析器解析表达式
                from src.lexer import Lexer
                sub_lexer = Lexer(expr_str)
                sub_tokens = sub_lexer.tokenize()
                sub_parser = Parser(sub_tokens)
                sub_parser.type_aliases = self.type_aliases
                expr = sub_parser._parse_expression()
                parts.append(expr)

                self._consume(TokenType.TEMPLATE_EXPR_END, "期望 '}'")

        self._consume(TokenType.BACKTICK, "期望 '`'")
        return StringInterpolation(parts=parts, line=line)

    def _parse_fn_literal(self):
        """解析匿名函数 fn(params) { ... }"""
        line = self._advance().line  # fn
        self._consume(TokenType.LPAREN, "期望 '('")
        params = self._parse_params()
        self._consume(TokenType.RPAREN, "期望 ')'")

        return_type = None
        if self._match(TokenType.ARROW):
            return_type = self._parse_type()

        body = self._parse_block()
        return FnLiteral(params=params, body=body, return_type=return_type, line=line)

    def _parse_if_expr(self):
        """解析 if 表达式"""
        line = self._advance().line  # if
        condition = self._parse_expression()
        then_branch = self._parse_block()

        else_ifs = []
        while self._match(TokenType.ELSE):
            if self._match(TokenType.IF):
                elif_cond = self._parse_expression()
                elif_block = self._parse_block()
                else_ifs.append((elif_cond, elif_block))
            else:
                else_block = self._parse_block()
                return IfExpr(
                    condition=condition,
                    then_branch=then_branch,
                    else_ifs=else_ifs,
                    else_branch=else_block,
                    line=line
                )

        return IfExpr(
            condition=condition,
            then_branch=then_branch,
            else_ifs=else_ifs,
            line=line
        )

    def _parse_match_expr(self):
        """解析 match 表达式"""
        line = self._advance().line  # match
        value = self._parse_expression()
        self._consume(TokenType.LBRACE, "期望 '{'")

        cases = []
        while self._peek().type == TokenType.CASE:
            case_line = self._advance().line  # case
            pattern = self._parse_pattern()
            guard = None
            if self._match(TokenType.IF):
                guard = self._parse_expression()
            self._consume(TokenType.FAT_ARROW, "期望 '=>'")
            body = self._parse_expression()
            cases.append((pattern, guard, body))

        self._consume(TokenType.RBRACE, "期望 '}'")
        return MatchExpr(value=value, cases=cases, line=line)

    def _parse_pattern(self):
        """解析 match 模式"""
        token = self._peek()
        line = token.line

        if token.type == TokenType.IDENTIFIER:
            name = self._advance().value
            if name == '_':
                return Pattern(kind='wildcard', line=line)
            return Pattern(kind='identifier', value=name, line=line)

        if token.type in (TokenType.INTEGER, TokenType.FLOAT, TokenType.STRING, TokenType.BOOL, TokenType.NULL):
            return Pattern(kind='literal', value=self._advance().value, line=line)

        raise ParseError(f"无效的模式匹配: {token}", token.line, token.column)

    def _parse_try_expr(self):
        """解析 try-catch 表达式"""
        line = self._advance().line  # try
        try_block = self._parse_block()

        catch_var = None
        catch_block = None
        if self._match(TokenType.CATCH):
            self._consume(TokenType.LPAREN, "期望 '('")
            catch_var = self._consume(TokenType.IDENTIFIER, "期望异常变量名").value
            self._consume(TokenType.RPAREN, "期望 ')'")
            catch_block = self._parse_block()

        return TryExpr(
            try_block=try_block,
            catch_var=catch_var,
            catch_block=catch_block,
            line=line
        )

    def _parse_await_expr(self):
        """解析 await 表达式"""
        line = self._advance().line  # await
        value = self._parse_expression()
        return AwaitExpr(value=value, line=line)

    def _parse_db_query(self):
        """解析数据库查询表达式"""
        line = self._advance().line  # db
        self._consume(TokenType.DOT, "期望 '.'")

        first = self._consume(TokenType.IDENTIFIER, "期望表名或操作名").value

        # 检查是 db.OPERATION(...) 还是 db.TABLE.OPERATION(...)
        if self._peek().type == TokenType.DOT:
            # db.TABLE.OPERATION 形式
            table = first
            self._advance()  # skip .
            operation = self._consume(TokenType.IDENTIFIER, "期望操作名").value

            args = []
            if self._match(TokenType.LPAREN):
                args, _ = self._parse_args()
                self._consume(TokenType.RPAREN, "期望 ')'")

            chain = []
            while self._match(TokenType.DOT):
                method = self._consume(TokenType.IDENTIFIER, "期望方法名").value
                method_args = []
                if self._match(TokenType.LPAREN):
                    method_args, _ = self._parse_args()
                    self._consume(TokenType.RPAREN, "期望 ')'")
                chain.append((method, method_args))

            return DbQuery(
                table=table,
                operation=operation,
                args=args,
                chain=chain,
                line=line
            )
        elif self._peek().type == TokenType.LPAREN:
            # db.OPERATION(args) 形式（模块级操作，如 connect）
            args, _ = self._parse_args_with_parens()
            return DbQuery(
                table=None,
                operation=first,
                args=args,
                line=line
            )
        else:
            raise ParseError(f"db 查询语法错误: 期望 '.' 或 '('", self._peek().line, self._peek().column)

    def _parse_args(self):
        """解析函数参数列表，支持命名参数 key=value"""
        args = []
        named_args = {}
        if self._peek().type != TokenType.RPAREN:
            while True:
                # 检查是否是命名参数: IDENTIFIER = expr
                if self._peek().type == TokenType.IDENTIFIER:
                    # 向前看两个 token
                    saved = self.pos
                    name_token = self._advance()
                    if self._peek().type == TokenType.ASSIGN:
                        self._advance()  # skip =
                        value = self._parse_expression()
                        named_args[name_token.value] = value
                    else:
                        # 不是命名参数，回退
                        self.pos = saved
                        args.append(self._parse_expression())
                else:
                    args.append(self._parse_expression())

                if not self._match(TokenType.COMMA):
                    break
        return args, named_args

    def _parse_args_with_parens(self):
        """解析带括号的参数列表"""
        self._consume(TokenType.LPAREN, "期望 '('")
        args, named_args = self._parse_args()
        self._consume(TokenType.RPAREN, "期望 ')'")
        return args, named_args

    def _parse_type(self):
        """解析类型注解"""
        base = self._consume(TokenType.IDENTIFIER, "期望类型名").value

        # 泛型 List<T>, Map<K,V>
        if self._match(TokenType.LT):
            if base == 'Map':
                kt = self._parse_type()
                self._consume(TokenType.COMMA, "期望 ','")
                vt = self._parse_type()
                self._consume(TokenType.GT, "期望 '>'")
                t = MapType(kt, vt)
            else:
                inner = self._parse_type()
                self._consume(TokenType.GT, "期望 '>'")
                t = ListType(inner)
        else:
            # 检查类型别名
            if base in self.type_aliases:
                t = self.type_aliases[base]
            else:
                t = PrimitiveType(base)

        # 可选类型
        if self._match(TokenType.QUESTION):
            t = OptionalType(t)

        return t

    # ── 辅助方法 ──────────────────────────────────────

    def _peek(self):
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return Token(TokenType.EOF, None, 0, 0)

    def _advance(self):
        token = self._peek()
        self.pos += 1
        return token

    def _match(self, token_type):
        if self._peek().type == token_type:
            self._advance()
            return True
        return False

    def _consume(self, token_type, error_msg):
        if self._peek().type == token_type:
            return self._advance()
        token = self._peek()
        raise ParseError(f"{error_msg}，实际得到 '{token.value}'", token.line, token.column)

    def _consume_optional(self, token_type):
        self._match(token_type)

    def _is_at_end(self):
        return self._peek().type == TokenType.EOF