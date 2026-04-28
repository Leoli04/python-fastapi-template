# FastAPI Web 后端模板

一个基于 FastAPI 的 Python Web 后端模板，采用经典的三层架构（API - Service - DAO），提供统一响应封装、统一异常处理和丰富的工具类。

## 项目技术栈

| 分类 | 技术 | 版本 | 作用 |
|------|------|------|------|
| **Web框架** | FastAPI | 0.109.0 | 异步API框架，自动生成OpenAPI文档 |
| **ASGI服务器** | Uvicorn | 0.27.0 | ASGI服务器，支持热重载 |
| **数据验证** | Pydantic | 2.5.3 | 数据验证和序列化 |
| **配置管理** | pydantic-settings | 2.1.0 | 环境变量配置管理 |
| **ORM框架** | SQLAlchemy | 2.0.25 | 数据库ORM映射 |
| **数据库驱动** | PyMySQL | 1.1.0 | MySQL数据库驱动 |
| **密码加密** | passlib | 1.7.4 | 密码哈希验证 |
| **JWT认证** | python-jose | 3.3.0 | JWT Token生成和验证 |
| **缓存** | Redis | 5.0.1 | Redis客户端 |
| **HTTP客户端** | httpx | 0.26.0 | 异步HTTP请求 |
| **环境变量** | python-dotenv | 1.0.0 | .env文件读取 |

## 项目结构

```
python-fastapi-template/
├── api/                      # API层（控制器层）
│   ├── v1/                   # API版本
│   │   └── demo.py           # 示例API
│   ├── __init__.py
│   └── dependencies.py      # 依赖注入
│
├── config/                   # 配置层
│   ├── settings.py           # 应用配置
│   └── database.py           # 数据库配置
│
├── core/                     # 核心模块
│   ├── response.py           # 统一响应封装
│   ├── exceptions.py         # 统一异常处理
│   └── log.py                # 日志配置
│
├── dao/                      # 数据访问层
│   ├── base.py               # 基础DAO
│   └── demo_dao.py           # 示例DAO
│
├── models/                   # 数据模型层（ORM）
│   └── demo.py               # 示例模型
│
├── schemas/                  # 数据模型层（DTO/VO）
│   ├── common.py             # 通用Schema
│   └── demo.py               # 示例Schema
│
├── services/                 # 服务层
│   ├── base.py               # 基础Service
│   └── demo_service.py       # 示例Service
│
├── utils/                    # 工具类
│   ├── crypto.py             # 加密工具
│   ├── datetime_utils.py     # 日期时间工具
│   └── string_utils.py       # 字符串工具
│
├── main.py                   # 应用入口
├── requirements.txt          # 依赖文件
└── README.md                 # 项目文档
```

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置环境

复制 `.env.example` 为 `.env` 并修改配置：

```bash
cp .env.example .env
```

主要配置项：

```env
# 应用配置
APP_NAME=FastAPI Template
APP_DEBUG=true

# 数据库配置
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=your_password
DB_NAME=fastapi_template

# Redis配置
REDIS_HOST=localhost
REDIS_PORT=6379

# JWT配置
JWT_SECRET_KEY=your-secret-key
```

### 3. 运行应用

```bash
# 开发模式
uvicorn main:app --reload --host 0.0.0.0 --port 8000

# 或直接运行
python main.py
```

### 4. 访问文档

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc
- OpenAPI JSON: http://localhost:8000/openapi.json

## 功能特性

### 1. 统一响应封装

所有API响应都采用统一格式：

```json
{
    "code": "00000",
    "message": "success",
    "data": {...},
    "request_id": "uuid",
    "timestamp": 1234567890
}
```

响应码说明：
- `00000`: 成功
- `A00001`: 业务错误
- `A00002`: 参数校验错误
- `A00003`: 资源不存在
- `A00004`: 未授权
- `A00005`: 禁止访问
- `B00001`: 内部服务器错误

### 2. 统一异常处理

支持自定义业务异常：

```python
from core.exceptions import BusinessException, NotFoundException

# 抛出业务异常
raise BusinessException(message="操作失败")

# 抛出404异常
raise NotFoundException(message="用户不存在")
```

### 3. 三层架构

#### API层（控制器层）

处理HTTP请求，参数校验，调用Service层：

```python
# api/v1/demo.py
@router.get("/{demo_id}", response_model=SuccessResponse)
async def get_demo(demo_id: int, db: Session = Depends(get_db)):
    demo = demo_service.get_demo(db, demo_id)
    return SuccessResponse.success(data=demo)
```

#### Service层（服务层）

处理业务逻辑：

```python
# services/demo_service.py
class DemoService(BaseService[Demo, DemoDao]):
    def get_demo(self, db: Session, id: int) -> Demo:
        demo = self.dao.get_by_id(db, id)
        if not demo:
            raise NotFoundException(message=f"示例不存在, ID: {id}")
        return demo
```

#### DAO层（数据访问层）

处理数据库操作：

```python
# dao/demo_dao.py
class DemoDao(BaseDao[Demo]):
    def get_by_id(self, db: Session, id: int) -> Optional[Demo]:
        return db.query(Demo).filter(Demo.id == id).first()
```

### 4. 分页支持

```python
# 请求
GET /api/v1/demos?page=1&page_size=10

# 响应
{
    "items": [...],
    "total": 100,
    "page": 1,
    "page_size": 10,
    "total_pages": 10,
    "has_next": true,
    "has_prev": false
}
```

### 5. 日志追踪

每个请求都有唯一的 `request_id`，方便日志追踪：

```python
logger.info(f"获取用户: {user_id}", extra={"request_id": request_id})
```

### 6. 工具类

#### 密码加密

```python
from utils.crypto import generate_password_hash, verify_password

# 生成密码哈希
hashed = generate_password_hash("password123")

# 验证密码
is_valid = verify_password("password123", hashed)
```

#### 日期时间工具

```python
from utils.datetime_utils import get_current_timestamp, format_datetime

timestamp = get_current_timestamp()
date_str = format_datetime()
```

#### 字符串工具

```python
from utils.string_utils import mask_sensitive_info, is_valid_phone

# 手机号脱敏
masked = mask_sensitive_info("13812345678", "phone")  # "138****5678"

# 验证手机号
is_valid = is_valid_phone("13812345678")  # True
```

## API 文档

### 基础路径

```
http://localhost:8000/api/v1
```

### 示例管理

| 方法 | 路径 | 描述 |
|------|------|------|
| GET | /demos | 获取示例列表 |
| GET | /demos/{id} | 获取示例详情 |
| POST | /demos | 创建示例 |
| PUT | /demos/{id} | 更新示例 |
| DELETE | /demos/{id} | 删除示例 |
| POST | /demos/{id}/enable | 启用示例 |
| POST | /demos/{id}/disable | 禁用示例 |

### 请求示例

#### 创建示例

```bash
curl -X POST "http://localhost:8000/api/v1/demos" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "测试示例",
    "description": "这是一个测试示例",
    "email": "test@example.com",
    "phone": "13812345678"
  }'
```

#### 获取列表

```bash
curl -X GET "http://localhost:8000/api/v1/demos?page=1&page_size=10&keyword=测试"
```

## 开发指南

### 添加新功能

1. **定义数据模型** (`models/`)
```python
# models/user.py
class User(Base):
    __tablename__ = "sys_user"
    id = Column(Integer, primary_key=True)
    username = Column(String(50), unique=True)
    # ...
```

2. **定义Schema** (`schemas/`)
```python
# schemas/user.py
class UserCreate(BaseModel):
    username: str
    # ...

class UserResponse(BaseModel):
    id: int
    username: str
    # ...
```

3. **创建DAO** (`dao/`)
```python
# dao/user_dao.py
class UserDao(BaseDao[User]):
    def __init__(self):
        super().__init__(User)
    
    def get_by_username(self, db: Session, username: str):
        return db.query(User).filter(User.username == username).first()
```

4. **创建Service** (`services/`)
```python
# services/user_service.py
class UserService(BaseService[User, UserDao]):
    def __init__(self):
        self.dao = UserDao()
        super().__init__()
    
    def get_user(self, db: Session, user_id: int):
        return self.dao.get_by_id(db, user_id)
```

5. **创建API** (`api/v1/`)
```python
# api/v1/user.py
@router.get("/{user_id}", response_model=SuccessResponse)
async def get_user(user_id: int, db: Session = Depends(get_db)):
    user = user_service.get_user(db, user_id)
    return SuccessResponse.success(data=user)
```

### 数据库迁移

生产环境建议使用 Alembic：

```bash
# 安装alembic
pip install alembic

# 初始化
alembic init alembic

# 生成迁移
alembic revision --autogenerate -m "add user table"

# 执行迁移
alembic upgrade head

# 回滚
alembic downgrade -1
```

> ⚠️ 注意：DDL操作（创建表、修改表结构等）应在数据库层面通过迁移工具管理，代码中不应该包含create_tables/drop_tables等操作。

## 配置说明

### 环境变量

| 变量名 | 描述 | 默认值 |
|--------|------|--------|
| APP_NAME | 应用名称 | FastAPI Template |
| APP_DEBUG | 调试模式 | true |
| HOST | 服务地址 | 0.0.0.0 |
| PORT | 服务端口 | 8000 |
| DB_HOST | 数据库地址 | localhost |
| DB_PORT | 数据库端口 | 3306 |
| DB_USER | 数据库用户名 | root |
| DB_PASSWORD | 数据库密码 | - |
| DB_NAME | 数据库名称 | fastapi_template |
| REDIS_HOST | Redis地址 | localhost |
| REDIS_PORT | Redis端口 | 6379 |
| JWT_SECRET_KEY | JWT密钥 | - |

## 许可证

MIT License
