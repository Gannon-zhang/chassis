# Chassis

Python 模块化后端底盘。为你的 FastAPI 项目提供所有非业务能力 ——
认证、缓存、Repository 层、管理后台、安全防护、文件存储 ——
以独立安装的包形式按需取用。

```
                    ┌──────────────────────────┐
                    │        业务项目            │
                    │  (FastAPI app, 你的代码)    │
                    │                          │
                    │  models.py   routes.py    │
                    │  providers.py             │
                    └──────────┬───────────────┘
                               │ 导入
            ┌──────────────────┼──────────────────┐
            │                  │                  │
    ┌───────▼──────┐  ┌───────▼──────┐  ┌───────▼──────┐
    │ chassis-auth │  │ chassis-repo │  │chassis-cache │  ...
    └──────────────┘  └──────────────┘  └──────────────┘
            │                  │                  │
            └──────────────────┼──────────────────┘
                               │
                      ┌────────▼────────┐
                      │   chassis-core   │
                      │  (配置, 依赖注入)  │
                      └─────────────────┘
```

Chassis 是一个库，不是一个服务。你的业务项目拥有 FastAPI 应用、服务器进程和数据库。
Chassis 以插件形式接入。

## 模块

| 包 | 状态 | 测试 | 说明 |
|----|------|------|------|
| [chassis-core](chassis/packages/core/) | 已实现 | 61 | 基础设施 — 配置、依赖注入、异常、安全中间件 |
| [chassis-repo](chassis/packages/repo/) | 已实现 | 50 | 类型安全的泛型 CRUD Repository |
| [chassis-auth](chassis/packages/auth/) | 已实现 | 89 | OAuth + 短信（阿里云/腾讯云/Twilio）+ 邮件（SMTP/SendGrid）+ Mock |
| [chassis-cache](chassis/packages/cache/) | 已实现 | 34 | @cached / @invalidates_on 装饰器，Redis 支持 |
| [chassis-admin](chassis/packages/admin/) | 已实现 | 9 | 可挂载的管理后台，表浏览器，认证 |
| [chassis-storage](chassis/packages/storage/) | 已实现 | 26 | 文件存储（本地 + S3 兼容：AWS、MinIO 等） |

**总计：269 个测试**

## 使用方式

```toml
# pyproject.toml — 按需选择
[project]
dependencies = [
    "chassis-core",
    "chassis-repo",
    "chassis-auth[wechat,google,github,apple,microsoft]",
    "chassis-cache[redis]",
    "chassis-admin",
    "chassis-storage",
]
```

```python
# main.py — chassis 负责搭建，你负责业务逻辑
from fastapi import FastAPI
from chassis_core.app import setup_security
from chassis_repo.session import setup_repo, SessionDep
from chassis_auth.manager import setup_auth
from chassis_cache.decorators import cached, invalidates_on
from chassis_cache.setup import setup_cache
from chassis_admin.app import create_admin_app, AdminAuthConfig
from chassis_storage.setup import setup_storage

from .providers import WeChatProvider
from .routes import orders, products

app = FastAPI()
setup_security(app, cors_origins=["https://shop.example.com"])
setup_repo(database_url="postgresql://localhost/mydb")
setup_auth(app, providers=[WeChatProvider()])

cache = setup_cache()  # 有 Redis 用 Redis，否则用内存
storage = setup_storage()  # 本地或 S3

admin_app = create_admin_app(
    models={"orders": Order, "products": Product},
    auth=AdminAuthConfig(username="admin", password="..."),
)
app.mount("/admin", admin_app)
app.include_router(orders.router)

@orders.router.get("/orders")
@cached(ttl=60, namespace="orders", manager=cache)
async def list_orders(db: SessionDep):
    return await db.execute(select(Order))

@orders.router.put("/orders/{id}")
@invalidates_on(namespace="orders", manager=cache, key="orders:{id}")
async def update_order(id: str, data: dict, db: SessionDep):
    ...
```

## 设计理念

- **库，不是框架**：你拥有 `main.py`。你来启动服务器。Chassis 不反客为主。
- **Protocol，不是继承**：通过实现 Protocol 来覆盖行为，无需继承基类。
- **按需取用**：每个 `chassis-*` 包都是可选的，只装你需要的。
- **极致强类型**：pyright strict 模式。除非真的是 `Any`，否则不用。
- **真实基础设施测试**：不 mock 数据库或 Redis。测试用真实的 SQLite 和 Redis。

## 开发指南

### 前置要求

- Python 3.12+
- [uv](https://docs.astral.sh/uv/)（包管理器）
- Node.js（用于 OpenSpec CLI）

### 环境搭建

```bash
git clone <repo-url>
cd chassis

# 开发模式安装 chassis 包
uv pip install -e chassis/packages/core
uv pip install -e chassis/packages/repo

# 安装开发工具
uv pip install -r requirements-dev.txt

# 验证
make test    # 204 tests passed
make lint    # All checks passed
make format  # All files formatted
```

### 开发流程

1. `/opsx:propose "功能描述"` — 创建规格说明
2. 编写测试（RED）→ 实现（GREEN）→ 重构（REFACTOR）
3. `make test && make lint && make format`
4. 使用英文约定式提交格式提交

详见 [CLAUDE.md](CLAUDE.md) 了解完整开发规范。
详见 [CONTEXT.md](CONTEXT.md) 了解领域语言参考。
详见 [docs/adr/](docs/adr/) 了解架构决策记录。

---

[English version](README.md)
