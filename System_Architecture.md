# 智能家居语音交互系统架构文档

## 系统概述

智能家居语音交互系统是一个基于RASA和大模型协同的智能对话平台，采用微服务架构设计，支持高并发、高可用的智能家居设备控制和语音交互服务。

## 整体架构

### 系统架构图
```
┌─────────────────────────────────────────────────────────────────┐
│                        用户交互层                                │
├─────────────────────────────────────────────────────────────────┤
│  Web管理后台  │  移动端APP  │  语音助手  │  第三方集成  │
│   (React)    │   (Flutter) │  (语音SDK) │   (API)     │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                        API网关层                                │
├─────────────────────────────────────────────────────────────────┤
│           Nginx反向代理 + 负载均衡 + SSL终端                     │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                        应用服务层                                │
├─────────────────────────────────────────────────────────────────┤
│  Flask API服务  │  RASA对话引擎  │  大模型服务  │  设备控制服务  │
│   (REST API)   │   (NLU/Core)   │  (LLM API)  │  (IoT Gateway) │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                        数据存储层                                │
├─────────────────────────────────────────────────────────────────┤
│  PostgreSQL  │    Redis     │  文件存储   │   消息队列   │
│  (主数据库)   │   (缓存)     │  (模型文件)  │   (Celery)   │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                        基础设施层                                │
├─────────────────────────────────────────────────────────────────┤
│    Docker容器    │   Kubernetes   │   监控告警   │   日志收集   │
│   (容器化部署)    │   (容器编排)    │  (Prometheus) │  (ELK Stack) │
└─────────────────────────────────────────────────────────────────┘
```

## 核心组件

### 1. Flask API服务

#### 技术栈
- **框架**：Flask 2.3+
- **数据库ORM**：SQLAlchemy
- **API文档**：Flask-RESTX / Swagger
- **认证授权**：JWT Token
- **跨域处理**：Flask-CORS

#### 主要功能
- RESTful API接口提供
- 用户认证和权限管理
- 数据库操作和事务管理
- 业务逻辑处理
- 第三方服务集成

#### 目录结构
```
src/
├── main.py              # 应用入口
├── config.py            # 配置管理
├── models/              # 数据模型
│   ├── __init__.py
│   ├── user.py
│   ├── intent.py
│   ├── training_data.py
│   └── device.py
├── routes/              # API路由
│   ├── __init__.py
│   ├── auth.py
│   ├── training.py
│   ├── rasa.py
│   └── device.py
├── services/            # 业务服务
│   ├── __init__.py
│   ├── rasa_service.py
│   ├── llm_service.py
│   └── device_service.py
└── utils/               # 工具函数
    ├── __init__.py
    ├── validators.py
    └── helpers.py
```

### 2. RASA对话引擎

#### 核心组件
- **NLU (自然语言理解)**：意图识别和实体提取
- **Core (对话管理)**：对话流程控制和状态管理
- **Actions (自定义动作)**：业务逻辑执行
- **Policies (对话策略)**：对话决策算法

#### 配置文件
```yaml
# config.yml
version: "3.1"

pipeline:
  - name: JiebaTokenizer
  - name: RegexFeaturizer
  - name: LexicalSyntacticFeaturizer
  - name: CountVectorsFeaturizer
  - name: DIETClassifier
    epochs: 100
  - name: EntitySynonymMapper

policies:
  - name: MemoizationPolicy
  - name: TEDPolicy
    max_history: 5
    epochs: 100
  - name: RulePolicy
```

#### 数据格式
```yaml
# nlu.yml
version: "3.1"
nlu:
- intent: control_light
  examples: |
    - 打开[客厅](location)的[灯](device)
    - 关闭[卧室](location)[台灯](device)
    - 调亮[书房](location)的[吸顶灯](device)

# domain.yml
version: "3.1"
intents:
  - control_light
  - control_air_conditioner

entities:
  - location
  - device
  - action

slots:
  location:
    type: text
  device:
    type: text
```

### 3. 大模型服务

#### 支持的模型
```python
LLM_PROVIDERS = {
    'openai': {
        'api_base': 'https://api.openai.com/v1',
        'models': ['gpt-3.5-turbo', 'gpt-4']
    },
    'deepseek': {
        'api_base': 'https://api.deepseek.com/v1',
        'models': ['deepseek-chat', 'deepseek-coder']
    },
    'qwen': {
        'api_base': 'https://dashscope.aliyuncs.com/api/v1',
        'models': ['qwen-turbo', 'qwen-plus']
    }
}
```

#### 协同策略
```python
class LLMCoordinator:
    def __init__(self):
        self.confidence_threshold = 0.7
        self.fallback_models = ['openai', 'deepseek']
    
    def process_message(self, message, rasa_result):
        if rasa_result.confidence < self.confidence_threshold:
            return self.fallback_to_llm(message)
        return rasa_result
    
    def fallback_to_llm(self, message):
        for provider in self.fallback_models:
            try:
                return self.call_llm(provider, message)
            except Exception as e:
                continue
        return self.default_response()
```

### 4. 设备控制服务

#### 设备抽象层
```python
class DeviceController:
    def __init__(self):
        self.device_types = {
            'light': LightController,
            'air_conditioner': AirConditionerController,
            'curtain': CurtainController
        }
    
    def control_device(self, device_id, action, params):
        device = self.get_device(device_id)
        controller = self.device_types[device.type]()
        return controller.execute(device, action, params)
```

#### 协议适配器
```python
class ProtocolAdapter:
    def __init__(self):
        self.protocols = {
            'mqtt': MQTTAdapter(),
            'http': HTTPAdapter(),
            'modbus': ModbusAdapter()
        }
    
    def send_command(self, device, command):
        adapter = self.protocols[device.protocol]
        return adapter.send(device.address, command)
```

## 数据库设计

### 核心表结构

#### 用户管理
```sql
-- 用户表
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    username VARCHAR(50) UNIQUE NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

#### 训练数据
```sql
-- 意图表
CREATE TABLE intents (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(100) UNIQUE NOT NULL,
    description TEXT,
    examples JSONB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 训练数据表
CREATE TABLE training_data (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    text TEXT NOT NULL,
    intent VARCHAR(100) NOT NULL,
    entities JSONB,
    metadata JSONB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

#### 设备管理
```sql
-- 设备表
CREATE TABLE devices (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(100) NOT NULL,
    type VARCHAR(50) NOT NULL,
    location VARCHAR(100),
    protocol VARCHAR(50),
    address VARCHAR(255),
    config JSONB,
    status JSONB,
    is_online BOOLEAN DEFAULT false,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

#### 对话历史
```sql
-- 对话会话表
CREATE TABLE conversations (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    session_id VARCHAR(100) NOT NULL,
    user_id UUID REFERENCES users(id),
    started_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    ended_at TIMESTAMP,
    metadata JSONB
);

-- 对话消息表
CREATE TABLE messages (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    conversation_id UUID REFERENCES conversations(id),
    sender VARCHAR(20) NOT NULL, -- 'user' or 'bot'
    text TEXT NOT NULL,
    intent VARCHAR(100),
    entities JSONB,
    confidence FLOAT,
    model_used VARCHAR(50),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### 索引优化
```sql
-- 性能优化索引
CREATE INDEX idx_training_data_intent ON training_data(intent);
CREATE INDEX idx_devices_type_location ON devices(type, location);
CREATE INDEX idx_messages_conversation_id ON messages(conversation_id);
CREATE INDEX idx_conversations_session_id ON conversations(session_id);
```

## 安全架构

### 认证授权
```python
# JWT Token认证
class AuthService:
    def __init__(self):
        self.secret_key = os.getenv('JWT_SECRET_KEY')
        self.algorithm = 'HS256'
        self.expire_hours = 24
    
    def generate_token(self, user_id):
        payload = {
            'user_id': user_id,
            'exp': datetime.utcnow() + timedelta(hours=self.expire_hours)
        }
        return jwt.encode(payload, self.secret_key, algorithm=self.algorithm)
    
    def verify_token(self, token):
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=[self.algorithm])
            return payload['user_id']
        except jwt.ExpiredSignatureError:
            raise AuthenticationError('Token expired')
```

### 数据加密
```python
# 敏感数据加密
class EncryptionService:
    def __init__(self):
        self.key = Fernet.generate_key()
        self.cipher = Fernet(self.key)
    
    def encrypt_api_key(self, api_key):
        return self.cipher.encrypt(api_key.encode()).decode()
    
    def decrypt_api_key(self, encrypted_key):
        return self.cipher.decrypt(encrypted_key.encode()).decode()
```

### API限流
```python
# 接口限流
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

limiter = Limiter(
    app,
    key_func=get_remote_address,
    default_limits=["100 per hour"]
)

@app.route('/api/chat')
@limiter.limit("10 per minute")
def chat():
    pass
```

## 性能优化

### 缓存策略
```python
# Redis缓存
class CacheService:
    def __init__(self):
        self.redis = redis.Redis(
            host=os.getenv('REDIS_HOST'),
            port=os.getenv('REDIS_PORT'),
            decode_responses=True
        )
    
    def cache_model_result(self, key, result, ttl=3600):
        self.redis.setex(key, ttl, json.dumps(result))
    
    def get_cached_result(self, key):
        cached = self.redis.get(key)
        return json.loads(cached) if cached else None
```

### 异步处理
```python
# Celery异步任务
from celery import Celery

celery = Celery('smart_home')

@celery.task
def train_model_async(training_data):
    # 异步模型训练
    rasa_service = RasaService()
    return rasa_service.train_model(training_data)

@celery.task
def batch_device_control(device_commands):
    # 批量设备控制
    for command in device_commands:
        device_service.control_device(**command)
```

### 数据库优化
```python
# 连接池配置
SQLALCHEMY_ENGINE_OPTIONS = {
    'pool_size': 20,
    'max_overflow': 30,
    'pool_pre_ping': True,
    'pool_recycle': 3600
}

# 查询优化
class TrainingDataService:
    def get_paginated_data(self, page, per_page, intent=None):
        query = TrainingData.query
        if intent:
            query = query.filter(TrainingData.intent == intent)
        return query.paginate(page=page, per_page=per_page)
```

## 监控告警

### 健康检查
```python
@app.route('/health')
def health_check():
    checks = {
        'database': check_database_connection(),
        'redis': check_redis_connection(),
        'rasa': check_rasa_service(),
        'disk_space': check_disk_space()
    }
    
    status = 'healthy' if all(checks.values()) else 'unhealthy'
    return jsonify({'status': status, 'checks': checks})
```

### 指标收集
```python
# Prometheus指标
from prometheus_client import Counter, Histogram, Gauge

# 请求计数器
request_count = Counter('http_requests_total', 'Total HTTP requests', ['method', 'endpoint'])

# 响应时间
response_time = Histogram('http_request_duration_seconds', 'HTTP request duration')

# 在线设备数量
online_devices = Gauge('devices_online_total', 'Number of online devices')
```

### 日志管理
```python
# 结构化日志
import structlog

logger = structlog.get_logger()

def log_api_request(request, response, duration):
    logger.info(
        "api_request",
        method=request.method,
        path=request.path,
        status_code=response.status_code,
        duration=duration,
        user_id=getattr(request, 'user_id', None)
    )
```

## 扩展性设计

### 微服务拆分
```
┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐
│   用户服务      │  │   对话服务      │  │   设备服务      │
│  User Service   │  │  Chat Service   │  │ Device Service  │
└─────────────────┘  └─────────────────┘  └─────────────────┘
         │                     │                     │
         └─────────────────────┼─────────────────────┘
                               │
                    ┌─────────────────┐
                    │   API网关       │
                    │  API Gateway    │
                    └─────────────────┘
```

### 插件架构
```python
# 插件接口
class DevicePlugin:
    def __init__(self):
        self.name = None
        self.version = None
    
    def initialize(self, config):
        pass
    
    def control_device(self, device, action, params):
        raise NotImplementedError
    
    def get_device_status(self, device):
        raise NotImplementedError

# 插件管理器
class PluginManager:
    def __init__(self):
        self.plugins = {}
    
    def load_plugin(self, plugin_path):
        plugin = importlib.import_module(plugin_path)
        self.plugins[plugin.name] = plugin
    
    def get_plugin(self, device_type):
        return self.plugins.get(device_type)
```

### 配置中心
```python
# 动态配置管理
class ConfigManager:
    def __init__(self):
        self.config_cache = {}
        self.watchers = {}
    
    def get_config(self, key, default=None):
        if key in self.config_cache:
            return self.config_cache[key]
        
        value = self.fetch_from_remote(key)
        self.config_cache[key] = value or default
        return value or default
    
    def watch_config(self, key, callback):
        self.watchers[key] = callback
    
    def update_config(self, key, value):
        self.config_cache[key] = value
        if key in self.watchers:
            self.watchers[key](value)
```

## 部署架构

### 容器化部署
```yaml
# docker-compose.yml
version: '3.8'
services:
  api:
    build: ./backend
    ports:
      - "5000:5000"
    environment:
      - DATABASE_URL=postgresql://user:pass@postgres:5432/db
    depends_on:
      - postgres
      - redis
  
  frontend:
    build: ./frontend
    ports:
      - "3000:80"
    depends_on:
      - api
  
  postgres:
    image: postgres:15
    environment:
      POSTGRES_DB: smart_home
      POSTGRES_USER: smart_home_user
      POSTGRES_PASSWORD: password
    volumes:
      - postgres_data:/var/lib/postgresql/data
  
  redis:
    image: redis:7-alpine
    volumes:
      - redis_data:/data

volumes:
  postgres_data:
  redis_data:
```

### Kubernetes部署
```yaml
# k8s-deployment.yml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: smart-home-api
spec:
  replicas: 3
  selector:
    matchLabels:
      app: smart-home-api
  template:
    metadata:
      labels:
        app: smart-home-api
    spec:
      containers:
      - name: api
        image: smart-home-api:latest
        ports:
        - containerPort: 5000
        env:
        - name: DATABASE_URL
          valueFrom:
            secretKeyRef:
              name: db-secret
              key: url
---
apiVersion: v1
kind: Service
metadata:
  name: smart-home-api-service
spec:
  selector:
    app: smart-home-api
  ports:
  - port: 80
    targetPort: 5000
  type: LoadBalancer
```

这份架构文档详细描述了系统的各个层次和组件，为开发、部署和维护提供了完整的技术指导。

