"""Kestrel 标准库 - HTTP 服务器、数据库、HTML 模板引擎"""

import json
import sqlite3
import threading
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
from src.environment import Environment


# ═══════════════════════════════════════════════════════
# HTTP 路由服务器
# ═══════════════════════════════════════════════════════

class KestrelHttpServer:
    """Kestrel HTTP 服务器模块"""

    def __init__(self):
        self._server = None

    def serve(self, port: int = 8080, host: str = '0.0.0.0'):
        """启动 HTTP 服务器"""
        class KestrelHandler(BaseHTTPRequestHandler):
            routes = []
            interpreter = None

            def do_GET(self):
                self._handle_request('GET')

            def do_POST(self):
                self._handle_request('POST')

            def do_PUT(self):
                self._handle_request('PUT')

            def do_DELETE(self):
                self._handle_request('DELETE')

            def do_PATCH(self):
                self._handle_request('PATCH')

            def _handle_request(self, method):
                parsed = urlparse(self.path)
                path = parsed.path
                query = parse_qs(parsed.query)

                # 读取请求体
                content_length = int(self.headers.get('Content-Length', 0))
                body = self.rfile.read(content_length) if content_length > 0 else b''

                # 尝试解析 JSON 请求体
                try:
                    body_data = json.loads(body) if body else {}
                except json.JSONDecodeError:
                    body_data = body.decode('utf-8', errors='replace') if body else ''

                # 构建请求对象
                req = {
                    'method': method,
                    'path': path,
                    'query': {k: v[0] if len(v) == 1 else v for k, v in query.items()},
                    'headers': dict(self.headers),
                    'body': body_data,
                    'params': {},
                }

                # 匹配路由
                handler_fn = None
                for route in self.routes:
                    if route.method != method:
                        continue
                    params = self._match_path(route.path, path)
                    if params is not None:
                        req['params'] = params
                        handler_fn = route.handler
                        break

                if handler_fn is None:
                    if method == 'GET':
                        self._send_html_response(200, '<h1>Kestrel Server Running</h1>')
                    else:
                        self._send_json_response(404, {'error': '路由未找到'})
                    return

                # 执行处理函数
                try:
                    result = handler_fn.call([req], self.interpreter)
                    if result is None:
                        self._send_json_response(200, {'status': 'ok'})
                    elif isinstance(result, str):
                        if result.strip().startswith('<!') or result.strip().startswith('<'):
                            self._send_html_response(200, result)
                        else:
                            self._send_json_response(200, {'result': result})
                    elif isinstance(result, dict):
                        self._send_json_response(200, result)
                    elif isinstance(result, list):
                        self._send_json_response(200, result)
                    else:
                        self._send_json_response(200, {'result': str(result)})
                except Exception as e:
                    self._send_json_response(500, {'error': str(e)})

            @staticmethod
            def _match_path(route_pattern: str, actual_path: str):
                """匹配路由模式，提取路径参数"""
                route_parts = route_pattern.strip('/').split('/')
                actual_parts = actual_path.strip('/').split('/')

                if len(route_parts) != len(actual_parts):
                    return None

                params = {}
                for rp, ap in zip(route_parts, actual_parts):
                    if rp.startswith(':'):
                        params[rp[1:]] = ap
                    elif rp != ap:
                        return None

                return params

            def _send_json_response(self, status_code, data):
                self.send_response(status_code)
                self.send_header('Content-Type', 'application/json; charset=utf-8')
                self.send_header('Access-Control-Allow-Origin', '*')
                self.end_headers()
                self.wfile.write(json.dumps(data, ensure_ascii=False).encode('utf-8'))

            def _send_html_response(self, status_code, html):
                self.send_response(status_code)
                self.send_header('Content-Type', 'text/html; charset=utf-8')
                self.end_headers()
                self.wfile.write(html.encode('utf-8'))

            def log_message(self, format, *args):
                print(f"[Kestrel HTTP] {args[0]}")

        KestrelHandler.routes = []
        KestrelHandler.interpreter = None

        self._server = HTTPServer((host, port), KestrelHandler)
        print(f"[Kestrel] HTTP 服务器已启动: http://{host}:{port}")
        self._server.serve_forever()

    def stop(self):
        if self._server:
            self._server.shutdown()


def start_route_server(routes: list, interpreter):
    """启动路由服务器（在独立线程中）"""
    handler_class = type('KestrelHandler', (BaseHTTPRequestHandler,), {})
    handler_class.routes = routes
    handler_class.interpreter = interpreter

    def do_GET(self):
        self._handle('GET')

    def do_POST(self):
        self._handle('POST')

    def do_PUT(self):
        self._handle('PUT')

    def do_DELETE(self):
        self._handle('DELETE')

    def do_PATCH(self):
        self._handle('PATCH')

    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, PUT, DELETE, PATCH, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type, Authorization')
        self.end_headers()

    def _handle(self, method):
        parsed = urlparse(self.path)
        path = parsed.path
        query = parse_qs(parsed.query)

        content_length = int(self.headers.get('Content-Length', 0))
        body = self.rfile.read(content_length) if content_length > 0 else b''

        try:
            body_data = json.loads(body) if body else {}
        except json.JSONDecodeError:
            body_data = body.decode('utf-8', errors='replace') if body else ''

        req = {
            'method': method,
            'path': path,
            'query': {k: v[0] if len(v) == 1 else v for k, v in query.items()},
            'headers': dict(self.headers),
            'body': body_data,
            'params': {},
        }

        handler_fn = None
        for route in self.routes:
            if route.method != method:
                continue
            params = _match_route_path(route.path, path)
            if params is not None:
                req['params'] = params
                handler_fn = route.handler
                break

        if handler_fn is None:
            self._send_json(404, {'error': '路由未找到'})
            return

        try:
            result = handler_fn.call([req], self.interpreter)
            if result is None:
                self._send_json(200, {'status': 'ok'})
            elif isinstance(result, str):
                if result.strip().startswith('<!') or result.strip().startswith('<'):
                    self._send_html(200, result)
                else:
                    self._send_json(200, {'result': result})
            elif isinstance(result, (dict, list)):
                self._send_json(200, result)
            else:
                self._send_json(200, {'result': str(result)})
        except Exception as e:
            self._send_json(500, {'error': str(e)})

    def _send_json(self, code, data):
        self.send_response(code)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        self.wfile.write(json.dumps(data, ensure_ascii=False).encode('utf-8'))

    def _send_html(self, code, html):
        self.send_response(code)
        self.send_header('Content-Type', 'text/html; charset=utf-8')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        self.wfile.write(html.encode('utf-8'))

    def log_message(self, format, *args):
        print(f"[Kestrel] {args[0] if args else ''}")

    handler_class.do_GET = do_GET
    handler_class.do_POST = do_POST
    handler_class.do_PUT = do_PUT
    handler_class.do_DELETE = do_DELETE
    handler_class.do_PATCH = do_PATCH
    handler_class.do_OPTIONS = do_OPTIONS
    handler_class._handle = _handle
    handler_class._send_json = _send_json
    handler_class._send_html = _send_html
    handler_class.log_message = log_message
    handler_class.routes = routes
    handler_class.interpreter = interpreter

    port = 8080
    server = HTTPServer(('0.0.0.0', port), handler_class)
    print(f"\n[Kestrel] HTTP 服务器已启动: http://0.0.0.0:{port}")
    print(f"[Kestrel] 已注册 {len(routes)} 条路由:")
    for r in routes:
        print(f"  {r.method:6} {r.path}")
    print(f"[Kestrel] 按 Ctrl+C 停止服务器\n")

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n[Kestrel] 服务器已停止")
        server.shutdown()


def _match_route_path(route_pattern: str, actual_path: str):
    """匹配路由模式，提取路径参数"""
    route_parts = route_pattern.strip('/').split('/')
    actual_parts = actual_path.strip('/').split('/')

    if len(route_parts) != len(actual_parts):
        return None

    params = {}
    for rp, ap in zip(route_parts, actual_parts):
        if rp.startswith(':'):
            params[rp[1:]] = ap
        elif rp != ap:
            return None

    return params


# ═══════════════════════════════════════════════════════
# 数据库模块
# ═══════════════════════════════════════════════════════

class KestrelDatabase:
    """Kestrel 数据库模块 - 基于 SQLite"""

    def __init__(self):
        self._connections: dict = {}
        self._default_db = ':memory:'

    def connect(self, name: str = 'default', path: str = ':memory:'):
        """连接到数据库"""
        conn = sqlite3.connect(path, check_same_thread=False)
        conn.row_factory = sqlite3.Row
        self._connections[name] = conn
        if name == 'default':
            self._default_db = path
        return conn

    def _get_conn(self, name='default'):
        if name not in self._connections:
            self.connect(name)
        return self._connections[name]

    def execute(self, table: str, operation: str, args: list):
        """执行数据库操作"""
        conn = self._get_conn()
        cursor = conn.cursor()

        if operation == 'find':
            return self._do_find(cursor, table, args)
        elif operation == 'insert':
            return self._do_insert(cursor, conn, table, args)
        elif operation == 'update':
            return self._do_update(cursor, conn, table, args)
        elif operation == 'delete':
            return self._do_delete(cursor, conn, table, args)
        elif operation == 'query':
            return self._do_query(cursor, args)
        elif operation == 'execute':
            return self._do_execute(cursor, conn, args)
        elif operation == 'all':
            return self._do_all(cursor, table)
        elif operation == 'create':
            return self._do_create_table(cursor, conn, table, args)
        else:
            raise RuntimeError(f"未知数据库操作: {operation}")

    def _do_find(self, cursor, table, args):
        if len(args) == 1 and isinstance(args[0], str):
            # SQL 查询
            cursor.execute(args[0])
        elif len(args) >= 1:
            # 按 ID 查找
            cursor.execute(f"SELECT * FROM {table} WHERE id = ?", (args[0],))
        else:
            cursor.execute(f"SELECT * FROM {table}")

        rows = cursor.fetchall()
        if not rows:
            return None
        if len(args) == 1 and isinstance(args[0], (int, str)):
            row = rows[0]
            return dict(row) if rows else None
        return [dict(row) for row in rows]

    def _do_insert(self, cursor, conn, table, args):
        if len(args) == 1 and isinstance(args[0], dict):
            data = args[0]
            columns = ', '.join(data.keys())
            placeholders = ', '.join(['?' for _ in data])
            values = list(data.values())
            cursor.execute(f"INSERT INTO {table} ({columns}) VALUES ({placeholders})", values)
            conn.commit()
            return cursor.lastrowid
        elif len(args) >= 2:
            # SQL 和参数
            cursor.execute(args[0], args[1] if len(args) > 1 else ())
            conn.commit()
            return cursor.lastrowid
        raise RuntimeError("insert 需要数据参数")

    def _do_update(self, cursor, conn, table, args):
        if len(args) >= 2:
            data = args[0] if isinstance(args[0], dict) else {}
            where = args[1] if isinstance(args[1], str) else f"id = {args[1]}"
            set_clause = ', '.join(f"{k} = ?" for k in data.keys())
            cursor.execute(f"UPDATE {table} SET {set_clause} WHERE {where}", list(data.values()))
            conn.commit()
            return cursor.rowcount
        raise RuntimeError("update 需要数据和条件参数")

    def _do_delete(self, cursor, conn, table, args):
        if len(args) >= 1:
            if isinstance(args[0], (int, str)):
                cursor.execute(f"DELETE FROM {table} WHERE id = ?", (args[0],))
            else:
                cursor.execute(f"DELETE FROM {table} WHERE {args[0]}")
            conn.commit()
            return cursor.rowcount
        else:
            cursor.execute(f"DELETE FROM {table}")
            conn.commit()
            return cursor.rowcount

    def _do_query(self, cursor, args):
        if len(args) >= 1:
            sql = args[0]
            params = args[1] if len(args) > 1 else ()
            if not isinstance(params, (tuple, list)):
                params = (params,)
            cursor.execute(sql, params)
            rows = cursor.fetchall()
            return [dict(row) for row in rows]
        return []

    def _do_execute(self, cursor, conn, args):
        if len(args) >= 1:
            sql = args[0]
            params = args[1] if len(args) > 1 else ()
            if not isinstance(params, (tuple, list)):
                params = (params,)
            cursor.execute(sql, params)
            conn.commit()
            return cursor.rowcount
        return 0

    def _do_all(self, cursor, table):
        cursor.execute(f"SELECT * FROM {table}")
        return [dict(row) for row in cursor.fetchall()]

    def _do_create_table(self, cursor, conn, table, args):
        if len(args) >= 1:
            sql = args[0]
            cursor.execute(f"CREATE TABLE IF NOT EXISTS {table} ({sql})")
            conn.commit()
            return True
        return False


# ═══════════════════════════════════════════════════════
# HTML 模板引擎
# ═══════════════════════════════════════════════════════

class HtmlTemplate:
    """HTML 模板引擎"""

    @staticmethod
    def render(template_str: str, context: dict) -> str:
        """渲染 HTML 模板"""
        import re

        result = template_str

        # 替换变量 {{ var }}
        for key, value in context.items():
            result = result.replace('{{' + key + '}}', str(value))

        # 替换表达式 ${ expr }
        def replace_expr(match):
            expr = match.group(1)
            try:
                return str(eval(expr, {}, context))
            except Exception:
                return match.group(0)

        result = re.sub(r'\$\{(.+?)\}', replace_expr, result)

        return result