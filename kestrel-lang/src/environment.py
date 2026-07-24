"""Kestrel 运行时环境 - 变量作用域管理"""

from src.errors import RuntimeError


class Environment:
    """嵌套作用域环境，支持闭包"""

    def __init__(self, parent=None):
        self._vars: dict = {}
        self._types: dict = {}    # 变量类型标注
        self._mutable: set = set()  # 可变变量集合
        self.parent = parent

    def define(self, name: str, value, mutable: bool = False, type_annotation=None):
        """定义新变量"""
        self._vars[name] = value
        if type_annotation:
            self._types[name] = type_annotation
        if mutable:
            self._mutable.add(name)

    def assign(self, name: str, value):
        """赋值给已存在变量"""
        if name in self._vars:
            if name in self._mutable or name not in self._mutable:
                # 检查是否在父作用域中定义为不可变
                env = self._find_env(name)
                if env:
                    if name in env._mutable or name not in env._mutable:
                        self._vars[name] = value
                        return
            raise RuntimeError(f"变量 '{name}' 不可变，无法重新赋值")
        if self.parent:
            self.parent.assign(name, value)
            return
        raise RuntimeError(f"未定义的变量 '{name}'")

    def get(self, name: str):
        """获取变量值"""
        if name in self._vars:
            return self._vars[name]
        if self.parent:
            return self.parent.get(name)
        raise RuntimeError(f"未定义的变量 '{name}'")

    def _find_env(self, name: str):
        """查找定义变量的环境"""
        if name in self._vars:
            return self
        if self.parent:
            return self.parent._find_env(name)
        return None

    def has(self, name: str) -> bool:
        try:
            self.get(name)
            return True
        except RuntimeError:
            return False

    def clone(self):
        """克隆环境（用于闭包）"""
        env = Environment(self.parent)
        env._vars = dict(self._vars)
        env._types = dict(self._types)
        env._mutable = set(self._mutable)
        return env


class GlobalEnvironment(Environment):
    """全局环境，包含内置函数和类型"""

    def __init__(self):
        super().__init__()
        self._register_builtins()

    def _register_builtins(self):
        """注册内置函数和值"""
        import builtins as py_builtins

        # 内置函数
        self.define("print", lambda *args: print(*(_to_python(a) for a in args)))
        self.define("len", lambda x: len(_to_python(x)))
        self.define("type_of", lambda x: _type_name(x))
        self.define("range", lambda *args: list(range(*args)))
        self.define("str", lambda x: str(_to_python(x)))
        self.define("int", lambda x: int(_to_python(x)))
        self.define("float", lambda x: float(_to_python(x)))
        self.define("bool", lambda x: bool(_to_python(x)))
        self.define("list", lambda *args: list(args))
        self.define("map", lambda xs, f: [f(x) for x in xs])
        self.define("filter", lambda xs, f: [x for x in xs if f(x)])
        self.define("reduce", lambda xs, f, init=None: _reduce(f, xs, init))
        self.define("sort", lambda xs, key=None: sorted(xs, key=key))
        self.define("json_stringify", _json_stringify)
        self.define("json_parse", _json_parse)
        self.define("sleep", _sleep)
        self.define("now", _now)
        self.define("log", lambda *args: print("[Kestrel]", *(_to_python(a) for a in args)))

        # 模块占位
        self.define("http", _create_http_module())
        self.define("db", _create_db_module())
        self.define("math", _create_math_module())

        # 常量
        self.define("PI", 3.141592653589793)
        self.define("E", 2.718281828459045)


def _to_python(value):
    """将 Kestrel 值转换为 Python 值"""
    if isinstance(value, KestrelObject):
        return value.unwrap()
    return value


def _type_name(value):
    """获取值的类型名称"""
    if isinstance(value, bool):
        return "Bool"
    if isinstance(value, int):
        return "Int"
    if isinstance(value, float):
        return "Float"
    if isinstance(value, str):
        return "String"
    if isinstance(value, list):
        return "List"
    if isinstance(value, dict):
        return "Map"
    if value is None:
        return "Null"
    if callable(value):
        return "Fn"
    if isinstance(value, KestrelObject):
        return value.type_name()
    return "Unknown"


def _reduce(f, xs, init=None):
    from functools import reduce
    return reduce(f, xs, init) if init is not None else reduce(f, xs)


def _json_stringify(obj):
    import json
    return json.dumps(_to_python(obj), ensure_ascii=False, default=str)


def _json_parse(s):
    import json
    return json.loads(s)


def _sleep(seconds):
    import time
    time.sleep(seconds)


def _now():
    import datetime
    return datetime.datetime.now().isoformat()


def _create_http_module():
    """创建 HTTP 模块"""
    from src.stdlib import KestrelHttpServer
    server = KestrelHttpServer()
    return server


def _create_db_module():
    """创建数据库模块"""
    from src.stdlib import KestrelDatabase
    return KestrelDatabase()


def _create_math_module():
    """创建数学模块"""
    import math as py_math
    return type('MathModule', (), {
        'abs': lambda x: abs(x),
        'ceil': lambda x: py_math.ceil(x),
        'floor': lambda x: py_math.floor(x),
        'round': lambda x: round(x),
        'sqrt': lambda x: py_math.sqrt(x),
        'pow': lambda x, y: x ** y,
        'max': lambda *args: max(args),
        'min': lambda *args: min(args),
        'random': lambda: __import__('random').random(),
    })()


class KestrelObject:
    """Kestrel 用户定义类型实例"""
    def __init__(self, type_name: str, fields: dict):
        self._type_name = type_name
        self._fields = fields

    def __getattr__(self, name):
        if name.startswith('_'):
            raise AttributeError(name)
        if name in self._fields:
            return self._fields[name]
        raise AttributeError(f"'{self._type_name}' 没有字段 '{name}'")

    def __setattr__(self, name, value):
        if name.startswith('_'):
            super().__setattr__(name, value)
        elif name in self._fields:
            self._fields[name] = value
        else:
            super().__setattr__(name, value)

    def type_name(self):
        return self._type_name

    def unwrap(self):
        return {k: _to_python(v) for k, v in self._fields.items()}

    def __repr__(self):
        fields = ", ".join(f"{k}: {v!r}" for k, v in self._fields.items())
        return f"{self._type_name}{{{fields}}}"

    def __eq__(self, other):
        if isinstance(other, KestrelObject):
            return self._type_name == other._type_name and self._fields == other._fields
        return False