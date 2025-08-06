# 智能家居语音交互系统 - 后端API服务

[![Python](https://img.shields.io/badge/python-3.8%2B-blue.svg)](https://python.org)
[![Flask](https://img.shields.io/badge/flask-2.3-green.svg)](https://flask.palletsprojects.com)
[![RASA](https://img.shields.io/badge/rasa-3.6-orange.svg)](https://rasa.com)
[![PostgreSQL](https://img.shields.io/badge/postgresql-12%2B-blue.svg)](https://postgresql.org)

基于Flask的智能家居语音交互系统后端API服务，集成RASA对话引擎和多厂商大模型，提供完整的RESTful API接口。

## ✨ 核心特性

- 🚀 **Flask RESTful API** - 完整的后端API服务
- 🤖 **RASA集成** - 智能对话引擎集成
- 🧠 **多厂商大模型** - 支持OpenAI、DeepSeek、Qwen等
- 🏠 **设备控制** - 智能家居设备管理和控制
- 📊 **数据管理** - 训练数据和模型管理
- 🔒 **企业级安全** - JWT认证、API限流、数据加密
- 📈 **监控告警** - 完整的系统监控和日志

## 🛠️ 技术栈

- **Web框架**: Flask 2.3+
- **数据库**: PostgreSQL 12+ / SQLite
- **ORM**: SQLAlchemy
- **对话引擎**: RASA 3.6+
- **缓存**: Redis 6+
- **异步任务**: Celery
- **API文档**: Flask-RESTX / Swagger
- **容器化**: Docker + Docker Compose

## 🚀 快速开始

### 环境要求

- Python 3.8+ (推荐 3.11)
- PostgreSQL 12+ 或 SQLite
- Redis 6+ (可选)

### 安装部署

#### 1. 克隆项目
```bash
git clone https://github.com/WangShaoyu1/rasa_project_backend.git
cd rasa_project_backend
```

#### 2. 创建虚拟环境
```bash
python -m venv venv
source venv/bin/activate  # Linux/macOS
# 或 venv\Scripts\activate  # Windows
```

#### 3. 安装依赖
```bash
pip install -r requirements.txt
```

#### 4. 配置环境变量
```bash
cp .env.example .env
# 编辑 .env 文件配置数据库和API密钥
```

#### 5. 初始化数据库
```bash
# PostgreSQL
python -c "from src.main import create_app; app = create_app(); app.app_context().push(); from src.models import db; db.create_all()"

# SQLite (开发环境)
export DATABASE_URL=sqlite:///smart_home.db
python src/main.py
```

#### 6. 启动服务
```bash
python src/main.py
```

访问 http://localhost:5000 查看API服务

## 🔧 配置说明

### 环境变量配置

创建 `.env` 文件：

```bash
# 数据库配置
DATABASE_URL=postgresql://username:password@localhost:5432/smart_home
# 或使用SQLite: sqlite:///smart_home.db

# Flask配置
FLASK_ENV=production
SECRET_KEY=your-secret-key-here
DEBUG=False

# RASA配置
RASA_MODEL_PATH=./data/models
RASA_CONFIDENCE_THRESHOLD=0.7

# 大模型配置
OPENAI_API_KEY=your-openai-api-key
OPENAI_API_BASE=https://api.openai.com/v1
DEEPSEEK_API_KEY=your-deepseek-api-key
QWEN_API_KEY=your-qwen-api-key

# Redis配置 (可选)
REDIS_URL=redis://localhost:6379/0

# 日志配置
LOG_LEVEL=INFO
LOG_FILE=./logs/app.log
```

### 支持的大模型

| 厂商 | 模型 | 环境变量 |
|------|------|----------|
| OpenAI | GPT-3.5/GPT-4 | OPENAI_API_KEY |
| DeepSeek | DeepSeek Chat | DEEPSEEK_API_KEY |
| 阿里云 | 通义千问 | QWEN_API_KEY |
| Google | Gemini | GEMINI_API_KEY |
| 字节跳动 | 豆包 | DOUBAO_API_KEY |
| Anthropic | Claude | CLAUDE_API_KEY |

## 📁 项目结构

```
src/
├── main.py              # 应用入口
├── config.py            # 配置管理
├── models/              # 数据模型
│   ├── __init__.py
│   ├── user.py
│   ├── intent.py
│   ├── training_data.py
│   ├── device.py
│   └── conversation.py
├── routes/              # API路由
│   ├── __init__.py
│   ├── training.py      # 训练数据管理
│   ├── rasa.py         # RASA模型管理
│   ├── llm.py          # 大模型配置
│   ├── device.py       # 设备管理
│   └── chat.py         # 对话接口
├── services/            # 业务服务
│   ├── __init__.py
│   ├── rasa_service.py  # RASA集成服务
│   ├── llm_service.py   # 大模型服务
│   ├── device_service.py # 设备控制服务
│   └── training_service.py # 训练数据服务
└── utils/               # 工具函数
    ├── __init__.py
    ├── validators.py
    └── helpers.py
```

## 📚 API文档

### 核心API接口

#### 训练数据管理 (`/api/training`)
- `GET /api/training/data` - 获取训练数据列表
- `POST /api/training/data` - 创建训练数据
- `PUT /api/training/data/{id}` - 更新训练数据
- `DELETE /api/training/data/{id}` - 删除训练数据
- `POST /api/training/upload` - 批量上传训练数据
- `GET /api/training/export` - 导出训练数据

#### RASA模型管理 (`/api/rasa`)
- `GET /api/rasa/models` - 获取模型列表
- `POST /api/rasa/train` - 训练新模型
- `POST /api/rasa/load/{model_id}` - 加载指定模型
- `POST /api/rasa/predict` - 意图预测
- `POST /api/rasa/test` - 模型测试

#### 大模型配置 (`/api/llm`)
- `GET /api/llm/configs` - 获取大模型配置
- `POST /api/llm/configs` - 创建大模型配置
- `PUT /api/llm/configs/{id}` - 更新配置
- `POST /api/llm/test/{id}` - 测试大模型连接

#### 设备管理 (`/api/devices`)
- `GET /api/devices` - 获取设备列表
- `POST /api/devices` - 添加设备
- `PUT /api/devices/{id}` - 更新设备
- `POST /api/devices/{id}/control` - 控制设备

#### 对话接口 (`/api/chat`)
- `POST /api/chat/message` - 发送消息
- `GET /api/chat/history` - 获取对话历史
- `POST /api/chat/session` - 创建会话

详细API文档请查看: [API_Documentation.md](API_Documentation.md)

## 🏗️ 系统架构

### RASA + 大模型协同架构

```
用户输入 → RASA NLU → 置信度判断 →
[高置信度] RASA Core处理
[低置信度] 大模型API处理 →
设备控制 → 响应反馈
```

### 数据库设计

核心数据表：
- **users** - 用户管理
- **intents** - 意图定义
- **training_data** - 训练数据
- **models** - 模型管理
- **devices** - 设备信息
- **conversations** - 对话历史
- **llm_configs** - 大模型配置

## 🔗 相关仓库

- **前端管理后台**: [rasa_project_frontend](https://github.com/WangShaoyu1/rasa_project_frontend)
- **RASA Core**: [rasa_project_rasa](https://github.com/WangShaoyu1/rasa_project_rasa)

## 🚀 部署

### Docker部署

```bash
# 使用Docker Compose一键部署
docker-compose up -d

# 查看服务状态
docker-compose ps

# 查看日志
docker-compose logs -f api
```

### 生产环境部署

详细的部署指南请查看: [Deployment_Guide.md](Deployment_Guide.md)

支持多种部署方式：
- **本地部署**: 直接运行Python应用
- **Docker部署**: 容器化部署
- **Kubernetes部署**: 集群部署
- **云端部署**: 腾讯云、阿里云、AWS等

## 🛠️ 开发指南

### 添加新API

1. 在 `src/routes/` 创建路由文件
2. 在 `src/services/` 创建业务服务
3. 在 `src/models/` 创建数据模型
4. 更新API文档

### 添加新的大模型支持

1. 在 `src/services/llm_service.py` 添加新的提供商
2. 更新配置文件和环境变量
3. 添加相应的测试用例

### 数据库迁移

```bash
# 创建迁移文件
flask db migrate -m "描述"

# 执行迁移
flask db upgrade
```

## 📄 许可证

本项目采用 MIT 许可证 - 查看 [LICENSE](LICENSE) 文件了解详情。

## 🤝 贡献

欢迎提交 Issue 和 Pull Request 来改进这个项目。

## 📞 支持

如有问题或建议，请通过以下方式联系：

- 📧 邮箱：support@smart-home-voice.com
- 🐛 问题反馈：[GitHub Issues](https://github.com/WangShaoyu1/rasa_project_backend/issues)

---

⭐ 如果这个项目对您有帮助，请给我们一个星标！
