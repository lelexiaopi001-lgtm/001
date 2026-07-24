"""Kestrel 语言词法 Token 定义"""

from enum import Enum, auto
from dataclasses import dataclass


class TokenType(Enum):
    # 字面量
    INTEGER = auto()
    FLOAT = auto()
    STRING = auto()
    BOOL = auto()
    NULL = auto()

    # 标识符
    IDENTIFIER = auto()

    # 关键字
    LET = auto()
    MUT = auto()
    FN = auto()
    TYPE = auto()
    ROUTE = auto()
    HTML = auto()
    IF = auto()
    ELSE = auto()
    MATCH = auto()
    CASE = auto()
    TRY = auto()
    CATCH = auto()
    ASYNC = auto()
    AWAIT = auto()
    RETURN = auto()
    IMPORT = auto()
    AS = auto()
    DB = auto()
    FOR = auto()
    IN = auto()
    WHILE = auto()
    BREAK = auto()
    CONTINUE = auto()
    AND = auto()
    OR = auto()
    NOT = auto()

    # 运算符
    PLUS = auto()
    MINUS = auto()
    STAR = auto()
    SLASH = auto()
    PERCENT = auto()
    EQ = auto()          # ==
    NEQ = auto()         # !=
    LT = auto()          # <
    GT = auto()          # >
    LTE = auto()         # <=
    GTE = auto()         # >=
    ASSIGN = auto()      # =
    ARROW = auto()       # ->
    PIPE = auto()        # |>
    DOT = auto()         # .
    COLON = auto()       # :
    QUESTION = auto()    # ?
    FAT_ARROW = auto()   # =>
    BANG = auto()        # !

    # 分隔符
    LPAREN = auto()      # (
    RPAREN = auto()      # )
    LBRACE = auto()      # {
    RBRACE = auto()      # }
    LBRACKET = auto()    # [
    RBRACKET = auto()    # ]
    COMMA = auto()       # ,
    SEMICOLON = auto()   # ;
    BACKTICK = auto()    # `

    # 模板字符串内容
    TEMPLATE_TEXT = auto()
    TEMPLATE_EXPR_START = auto()  # ${
    TEMPLATE_EXPR_END = auto()    # }
    TEMPLATE_EXPR = auto()        # 表达式内容（原始字符串）

    # HTML 内容
    HTML_CONTENT = auto()

    # 特殊
    EOF = auto()
    NEWLINE = auto()


KEYWORDS = {
    "let": TokenType.LET,
    "mut": TokenType.MUT,
    "fn": TokenType.FN,
    "type": TokenType.TYPE,
    "route": TokenType.ROUTE,
    "html": TokenType.HTML,
    "if": TokenType.IF,
    "else": TokenType.ELSE,
    "match": TokenType.MATCH,
    "case": TokenType.CASE,
    "try": TokenType.TRY,
    "catch": TokenType.CATCH,
    "async": TokenType.ASYNC,
    "await": TokenType.AWAIT,
    "return": TokenType.RETURN,
    "import": TokenType.IMPORT,
    "as": TokenType.AS,
    "db": TokenType.DB,
    "for": TokenType.FOR,
    "in": TokenType.IN,
    "while": TokenType.WHILE,
    "break": TokenType.BREAK,
    "continue": TokenType.CONTINUE,
    "and": TokenType.AND,
    "or": TokenType.OR,
    "not": TokenType.NOT,
    "true": TokenType.BOOL,
    "false": TokenType.BOOL,
    "null": TokenType.NULL,
}


@dataclass
class Token:
    type: TokenType
    value: object
    line: int
    column: int
    length: int = 0

    def __repr__(self):
        return f"Token({self.type.name}, {self.value!r}, L{self.line}:{self.column})"