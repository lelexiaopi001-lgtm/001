"""Kestrel 词法分析器 (Lexer) - 将源代码转换为 Token 流"""

from src.tokens import Token, TokenType, KEYWORDS
from src.errors import LexerError


class Lexer:
    def __init__(self, source: str, filename: str = "<stdin>"):
        self.source = source
        self.filename = filename
        self.pos = 0
        self.line = 1
        self.column = 1
        self.tokens: list = []
        self._start = 0

    def tokenize(self) -> list:
        """将源代码词法分析为 Token 列表"""
        while self.pos < len(self.source):
            self._start = self.pos
            char = self._current()

            # 空白字符
            if char in ' \t\r':
                self._advance()
                continue

            # 换行
            if char == '\n':
                self._advance()
                self.line += 1
                self.column = 1
                continue

            # 注释
            if char == '/' and self._peek() == '/':
                self._skip_line_comment()
                continue
            if char == '/' and self._peek() == '*':
                self._skip_block_comment()
                continue

            # 字符串
            if char == '"':
                self._tokenize_string()
                continue

            # 模板字符串
            if char == '`':
                self._tokenize_template_string()
                continue

            # HTML 块
            if char == 'h' and self._match_keyword('html'):
                self._tokenize_html_block()
                continue

            # 数字
            if char.isdigit() or (char == '.' and self._peek() and self._peek().isdigit()):
                self._tokenize_number()
                continue

            # 标识符和关键字
            if char.isalpha() or char == '_':
                self._tokenize_identifier()
                continue

            # 运算符和分隔符
            self._tokenize_operator()

        self.tokens.append(Token(TokenType.EOF, None, self.line, self.column))
        return self.tokens

    def _current(self):
        if self.pos < len(self.source):
            return self.source[self.pos]
        return '\0'

    def _peek(self, offset=1):
        idx = self.pos + offset
        if idx < len(self.source):
            return self.source[idx]
        return ''

    def _advance(self, n=1):
        self.pos += n
        self.column += n

    def _add_token(self, token_type, value=None):
        length = self.pos - self._start
        self.tokens.append(Token(token_type, value, self.line, self._start, length))

    def _skip_line_comment(self):
        while self.pos < len(self.source) and self._current() != '\n':
            self._advance()

    def _skip_block_comment(self):
        self._advance(2)  # skip /*
        while self.pos < len(self.source):
            if self._current() == '*' and self._peek() == '/':
                self._advance(2)
                return
            if self._current() == '\n':
                self.line += 1
                self.column = 1
            self._advance()
        raise LexerError("未闭合的块注释", self.line, self.column)

    def _tokenize_string(self):
        """词法分析字符串字面量"""
        self._advance()  # skip opening "
        start_col = self.column
        value = ""
        while self.pos < len(self.source):
            ch = self._current()
            if ch == '"':
                self._add_token(TokenType.STRING, value)
                self._advance()
                return
            if ch == '\\':
                self._advance()
                escaped = self._current()
                escape_map = {'n': '\n', 't': '\t', 'r': '\r', '\\': '\\', '"': '"', '0': '\0'}
                value += escape_map.get(escaped, escaped)
                self._advance()
                continue
            if ch == '\n':
                raise LexerError("字符串中不能包含未转义的换行", self.line, self.column)
            value += ch
            self._advance()
        raise LexerError("未闭合的字符串", self.line, start_col)

    def _tokenize_template_string(self):
        """词法分析模板字符串 `...` """
        self._add_token(TokenType.BACKTICK, '`')  # opening backtick
        self._advance()  # skip opening `
        self._start = self.pos  # reset start to after the opening backtick
        while self.pos < len(self.source):
            ch = self._current()

            if ch == '`':
                self._add_token(TokenType.TEMPLATE_TEXT, self.source[self._start:self.pos])
                self._add_token(TokenType.BACKTICK, '`')
                self._advance()
                return

            if ch == '$' and self._peek() == '{':
                self._add_token(TokenType.TEMPLATE_TEXT, self.source[self._start:self.pos])
                self._advance(2)  # skip ${
                self._add_token(TokenType.TEMPLATE_EXPR_START, '${')
                expr_start = self.pos
                # 递归找到匹配的 }
                brace_depth = 1
                while self.pos < len(self.source) and brace_depth > 0:
                    if self._current() == '{':
                        brace_depth += 1
                    elif self._current() == '}':
                        brace_depth -= 1
                    if brace_depth > 0:
                        self._advance()
                if brace_depth > 0:
                    raise LexerError("未闭合的模板表达式", self.line, self.column)
                # 提取表达式内容
                expr_content = self.source[expr_start:self.pos]
                self._add_token(TokenType.TEMPLATE_EXPR, expr_content)
                self._add_token(TokenType.TEMPLATE_EXPR_END, '}')
                self._advance()  # skip }
                self._start = self.pos
                continue

            if ch == '\n':
                self.line += 1
                self.column = 1
            self._advance()

        raise LexerError("未闭合的模板字符串", self.line, self.column)

    def _tokenize_html_block(self):
        """词法分析 HTML 块"""
        # 跳过 'html' 关键字和可能的空白
        self._advance(4)  # skip 'html'
        while self._current() in ' \t\n':
            if self._current() == '\n':
                self.line += 1
                self.column = 1
            self._advance()

        if self._current() != '{':
            raise LexerError("html 块需要以 '{' 开始", self.line, self.column)

        self._advance()  # skip {
        brace_depth = 1
        start = self.pos

        while self.pos < len(self.source) and brace_depth > 0:
            ch = self._current()
            if ch == '{':
                brace_depth += 1
            elif ch == '}':
                brace_depth -= 1
            if ch == '\n':
                self.line += 1
                self.column = 1
            else:
                self.column += 1
            if brace_depth > 0:
                self.pos += 1

        if brace_depth > 0:
            raise LexerError("未闭合的 HTML 块", self.line, self.column)

        content = self.source[start:self.pos]
        self._add_token(TokenType.HTML_CONTENT, content)
        self._advance()  # skip closing }

    def _tokenize_number(self):
        """词法分析数字字面量"""
        is_float = False
        while self.pos < len(self.source) and (self._current().isdigit() or self._current() == '.'):
            if self._current() == '.':
                if is_float:
                    break
                is_float = True
            self._advance()

        num_str = self.source[self._start:self.pos]
        if is_float:
            self._add_token(TokenType.FLOAT, float(num_str))
        else:
            self._add_token(TokenType.INTEGER, int(num_str))

    def _tokenize_identifier(self):
        """词法分析标识符和关键字"""
        while self.pos < len(self.source) and (self._current().isalnum() or self._current() == '_'):
            self._advance()

        word = self.source[self._start:self.pos]
        token_type = KEYWORDS.get(word, TokenType.IDENTIFIER)
        value = word
        if token_type == TokenType.BOOL:
            value = word == 'true'
        elif token_type == TokenType.NULL:
            value = None
        self._add_token(token_type, value)

    def _match_keyword(self, keyword):
        """检查当前位置是否匹配关键字"""
        end = self.pos + len(keyword)
        if end > len(self.source):
            return False
        if self.source[self.pos:end] != keyword:
            return False
        # 关键字后面必须是非标识符字符
        if end < len(self.source) and (self.source[end].isalnum() or self.source[end] == '_'):
            return False
        return True

    def _tokenize_operator(self):
        """词法分析运算符和分隔符"""
        ch = self._current()

        # 双字符运算符
        if ch == '=' and self._peek() == '=':
            self._advance(2)
            self._add_token(TokenType.EQ, '==')
            return
        if ch == '!' and self._peek() == '=':
            self._advance(2)
            self._add_token(TokenType.NEQ, '!=')
            return
        if ch == '<' and self._peek() == '=':
            self._advance(2)
            self._add_token(TokenType.LTE, '<=')
            return
        if ch == '>' and self._peek() == '=':
            self._advance(2)
            self._add_token(TokenType.GTE, '>=')
            return
        if ch == '-' and self._peek() == '>':
            self._advance(2)
            self._add_token(TokenType.ARROW, '->')
            return
        if ch == '|' and self._peek() == '>':
            self._advance(2)
            self._add_token(TokenType.PIPE, '|>')
            return
        if ch == '=' and self._peek() == '>':
            self._advance(2)
            self._add_token(TokenType.FAT_ARROW, '=>')
            return

        # 单字符运算符
        op_map = {
            '+': TokenType.PLUS,
            '-': TokenType.MINUS,
            '*': TokenType.STAR,
            '/': TokenType.SLASH,
            '%': TokenType.PERCENT,
            '<': TokenType.LT,
            '>': TokenType.GT,
            '=': TokenType.ASSIGN,
            '!': TokenType.BANG,
            '.': TokenType.DOT,
            ':': TokenType.COLON,
            '?': TokenType.QUESTION,
            '(': TokenType.LPAREN,
            ')': TokenType.RPAREN,
            '{': TokenType.LBRACE,
            '}': TokenType.RBRACE,
            '[': TokenType.LBRACKET,
            ']': TokenType.RBRACKET,
            ',': TokenType.COMMA,
            ';': TokenType.SEMICOLON,
        }

        if ch in op_map:
            self._advance()
            self._add_token(op_map[ch], ch)
            return

        raise LexerError(f"意外的字符 '{ch}'", self.line, self.column)