// api.ks - Kestrel REST API + HTML 前端示例
// 演示: 路由定义、HTML 模板、JSON API、数据库

// ── 数据库初始化 ──────────────────────────────────────
db.connect("default", "api_demo.db")

// 创建用户表
db.users.create("id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, email TEXT, age INTEGER")

// 插入示例数据
db.users.insert({name: "Alice", email: "alice@example.com", age: 30})
db.users.insert({name: "Bob", email: "bob@example.com", age: 25})
db.users.insert({name: "Charlie", email: "charlie@example.com", age: 35})

// ── 类型定义 ──────────────────────────────────────────
type User {
    id: Int
    name: String
    email: String
    age: Int
}

// ── API 路由 ──────────────────────────────────────────

// GET /api/users - 获取所有用户
route GET "/api/users" -> fn(req) {
    let users = db.users.query("SELECT * FROM users")
    json_stringify(users)
}

// GET /api/users/:id - 获取单个用户
route GET "/api/users/:id" -> fn(req) {
    let id = req.params.id
    let user = db.users.query("SELECT * FROM users WHERE id = ?", id)
    json_stringify(user)
}

// POST /api/users - 创建用户
route POST "/api/users" -> fn(req) {
    let data = req.body
    let id = db.users.insert(data)
    json_stringify({id: id, status: "created"})
}

// PUT /api/users/:id - 更新用户
route PUT "/api/users/:id" -> fn(req) {
    let id = req.params.id
    let data = req.body
    db.users.update(data, `id = ${id}`)
    json_stringify({status: "updated"})
}

// DELETE /api/users/:id - 删除用户
route DELETE "/api/users/:id" -> fn(req) {
    let id = req.params.id
    db.users.delete(id)
    json_stringify({status: "deleted"})
}

// ── HTML 页面 ─────────────────────────────────────────

// GET / - 首页
route GET "/" -> fn(req) {
    html {
        <!DOCTYPE html>
        <html lang="zh-CN">
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>Kestrel 用户管理</title>
            <style>
                * { margin: 0; padding: 0; box-sizing: border-box; }
                body { 
                    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
                    background: #f0f2f5; min-height: 100vh; 
                }
                .header { 
                    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                    color: white; padding: 2rem; text-align: center;
                }
                .header h1 { font-size: 2.5rem; margin-bottom: 0.5rem; }
                .header p { opacity: 0.9; font-size: 1.1rem; }
                .container { max-width: 800px; margin: 2rem auto; padding: 0 1rem; }
                .card { 
                    background: white; border-radius: 12px; padding: 2rem;
                    box-shadow: 0 2px 12px rgba(0,0,0,0.08); margin-bottom: 1.5rem;
                }
                .card h2 { color: #333; margin-bottom: 1rem; font-size: 1.3rem; }
                .form-group { margin-bottom: 1rem; }
                .form-group label { 
                    display: block; margin-bottom: 0.3rem; color: #555; font-weight: 500; 
                }
                .form-group input { 
                    width: 100%; padding: 0.6rem 0.8rem; border: 1.5px solid #ddd;
                    border-radius: 8px; font-size: 1rem; transition: border-color 0.2s;
                }
                .form-group input:focus { 
                    outline: none; border-color: #667eea; 
                }
                .btn { 
                    padding: 0.6rem 1.5rem; border: none; border-radius: 8px;
                    font-size: 1rem; cursor: pointer; font-weight: 500;
                    transition: all 0.2s;
                }
                .btn-primary { background: #667eea; color: white; }
                .btn-primary:hover { background: #5a6fd6; }
                .btn-danger { background: #e74c3c; color: white; }
                .btn-danger:hover { background: #c0392b; }
                .user-list { list-style: none; }
                .user-item { 
                    display: flex; justify-content: space-between; align-items: center;
                    padding: 1rem; border-bottom: 1px solid #eee;
                }
                .user-item:last-child { border-bottom: none; }
                .user-info { flex: 1; }
                .user-name { font-weight: 600; color: #333; }
                .user-email { color: #888; font-size: 0.9rem; }
                .user-actions { display: flex; gap: 0.5rem; }
                .badge { 
                    display: inline-block; padding: 0.2rem 0.6rem; 
                    background: #e8f0fe; color: #667eea; border-radius: 12px;
                    font-size: 0.85rem; margin-left: 0.5rem;
                }
                .api-section { 
                    background: #f8f9fa; border-radius: 8px; padding: 1rem;
                    margin-top: 1rem; font-family: monospace; font-size: 0.9rem;
                }
                .api-section code { color: #667eea; }
            </style>
        </head>
        <body>
            <div class="header">
                <h1>Kestrel 用户管理系统</h1>
                <p>由 Kestrel 语言驱动 | 路由 + 数据库 + HTML 模板</p>
            </div>
            <div class="container">
                <div class="card">
                    <h2>API 端点</h2>
                    <div class="api-section">
                        <p><code>GET    /api/users</code>      - 获取所有用户</p>
                        <p><code>GET    /api/users/:id</code>   - 获取单个用户</p>
                        <p><code>POST   /api/users</code>       - 创建用户</p>
                        <p><code>PUT    /api/users/:id</code>   - 更新用户</p>
                        <p><code>DELETE /api/users/:id</code>   - 删除用户</p>
                    </div>
                </div>
            </div>
        </body>
        </html>
    }
}

print("[Kestrel API] 用户管理 API 已就绪")
print("[Kestrel API] 访问 http://localhost:8080 查看首页")
print("[Kestrel API] 访问 http://localhost:8080/api/users 获取用户列表")