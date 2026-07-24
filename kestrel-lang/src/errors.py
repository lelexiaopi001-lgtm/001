"""Kestrel 语言错误类型"""


class KestrelError(Exception):
    """基础 Kestrel 错误"""
    def __init__(self, message, line=None, column=None):
        self.message = message
        self.line = line
        self.column = column
        loc = f" at line {line}:{column}" if line else ""
        super().__init__(f"{message}{loc}")


class LexerError(KestrelError):
    """词法分析错误"""
    pass


class ParseError(KestrelError):
    """语法解析错误"""
    pass


class RuntimeError(KestrelError):
    """运行时错误"""
    pass


class TypeError(KestrelError):
    """类型错误"""
    pass


class ReturnSignal(Exception):
    """函数返回信号"""
    def __init__(self, value=None):
        self.value = value


class BreakSignal(Exception):
    """Break 信号"""
    pass


class ContinueSignal(Exception):
    """Continue 信号"""
    pass