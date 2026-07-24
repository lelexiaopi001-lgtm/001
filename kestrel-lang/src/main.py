#!/usr/bin/env python3
"""Kestrel 语言 CLI 入口

用法:
    python -m src.main run <file.ks>    运行 Kestrel 程序
    python -m src.main repl             启动交互式 REPL
    python -m src.main serve <file.ks>  运行 HTTP 服务模式
"""

import sys
import os

# 确保项目根目录在 Python 路径中
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def run_file(filename: str):
    """运行 Kestrel 源文件"""
    if not os.path.exists(filename):
        print(f"错误: 文件不存在: {filename}")
        sys.exit(1)

    with open(filename, 'r', encoding='utf-8') as f:
        source = f.read()

    from src.lexer import Lexer
    from src.parser import Parser
    from src.interpreter import Interpreter
    from src.errors import KestrelError

    try:
        # 词法分析
        lexer = Lexer(source, filename)
        tokens = lexer.tokenize()

        # 语法分析
        parser = Parser(tokens, filename)
        program = parser.parse()

        # 执行
        interpreter = Interpreter(filename)
        result = interpreter.interpret(program)

        if result is not None:
            print(f"=> {result}")

    except KestrelError as e:
        print(f"错误: {e}", file=sys.stderr)
        sys.exit(1)
    except KeyboardInterrupt:
        print("\n中断")
        sys.exit(0)


def run_repl():
    """启动交互式 REPL"""
    from src.lexer import Lexer
    from src.parser import Parser
    from src.interpreter import Interpreter
    from src.errors import KestrelError

    print("Kestrel 语言 REPL v0.1.0")
    print("输入 'exit' 或 'quit' 退出")
    print()

    interpreter = Interpreter("<repl>")
    env = interpreter.global_env

    while True:
        try:
            line = input("ks> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n再见!")
            break

        if line.lower() in ('exit', 'quit'):
            print("再见!")
            break

        if not line:
            continue

        try:
            lexer = Lexer(line, "<repl>")
            tokens = lexer.tokenize()

            parser = Parser(tokens, "<repl>")
            parser.type_aliases = {}

            # 尝试解析为表达式
            try:
                expr = parser._parse_expression()
                if parser._peek().type.value == 'EOF':
                    result = interpreter._evaluate(expr, env)
                    if result is not None:
                        print(f"=> {result}")
                    continue
            except Exception:
                pass

            # 重新解析为语句
            lexer = Lexer(line, "<repl>")
            tokens = lexer.tokenize()
            parser = Parser(tokens, "<repl>")
            program = parser.parse()

            for stmt in program.statements:
                result = interpreter._evaluate(stmt, env)
                if result is not None:
                    print(f"=> {result}")

        except KestrelError as e:
            print(f"错误: {e}")
        except Exception as e:
            print(f"内部错误: {e}")


def show_help():
    print("""Kestrel 编程语言 v0.1.0

用法:
    kestrel run <file.ks>    运行 Kestrel 程序
    kestrel repl             启动交互式 REPL
    kestrel serve <file.ks>  运行 HTTP 服务模式
    kestrel help             显示帮助
""")


def main():
    if len(sys.argv) < 2:
        show_help()
        sys.exit(0)

    command = sys.argv[1]

    if command == 'run':
        if len(sys.argv) < 3:
            print("用法: kestrel run <file.ks>")
            sys.exit(1)
        run_file(sys.argv[2])

    elif command == 'repl':
        run_repl()

    elif command == 'serve':
        if len(sys.argv) < 3:
            print("用法: kestrel serve <file.ks>")
            sys.exit(1)
        run_file(sys.argv[2])

    elif command in ('help', '--help', '-h'):
        show_help()

    else:
        print(f"未知命令: {command}")
        show_help()
        sys.exit(1)


if __name__ == '__main__':
    main()