# 智能家居语音交互系统部署指南

## 概述

本文档提供智能家居语音交互系统的完整部署指南，包括本地开发环境、生产环境部署和云端部署等多种方式。

## 系统架构

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   前端管理后台   │    │   Flask后端API  │    │   数据库服务    │
│   React + Vite  │◄──►│  RASA + 大模型  │◄──►│ PostgreSQL/SQLite│
│  localhost:5173 │    │  localhost:5000 │    │   数据持久化    │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

## 环境要求

### 基础环境
- **操作系统**：Ubuntu 20.04+ / CentOS 7+ / Windows 10+ / macOS 10.15+
- **Python**：3.8 - 3.11 (推荐 3.11)
- **Node.js**：18.0+ (推荐 20.x)
- **内存**：最低 4GB，推荐 8GB+
- **存储**：最低 10GB 可用空间

### 数据库选择
- **开发环境**：SQLite (无需额外配置)
- **生产环境**：PostgreSQL 12+ (推荐)
- **云端部署**：腾讯云PostgreSQL / 阿里云RDS

### 可选组件
- **Redis**：用于缓存和会话管理
- **Docker**：容器化部署
- **Nginx**：反向代理和负载均衡

## 快速开始

### 1. 克隆项目
```bash
git clone <repository-url>
cd smart-home-voice-system
```

### 2. 后端部署
```bash
# 进入后端目录
cd backend/smart-home-api

# 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Linux/macOS
# 或 venv\Scripts\activate  # Windows

# 安装依赖
pip install -r requirements.txt

# 配置环境变量
cp .env.example .env
# 编辑 .env 文件，配置数据库连接等

# 启动服务
python src/main.py
```

### 3. 前端部署
```bash
# 进入前端目录
cd frontend/smart-home-admin

# 安装依赖
pnpm install

# 启动开发服务器
pnpm dev
```

### 4. 访问系统
- **前端管理后台**：http://localhost:5173
- **后端API**：http://localhost:5000
- **API文档**：http://localhost:5000/docs



## 详细部署配置

### 环境变量配置

#### 后端环境变量 (.env)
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

# Redis配置 (可选)
REDIS_URL=redis://localhost:6379/0

# 日志配置
LOG_LEVEL=INFO
LOG_FILE=./logs/app.log
```

#### 前端环境变量 (.env)
```bash
# API配置
VITE_API_BASE_URL=http://localhost:5000/api
VITE_WS_URL=ws://localhost:5000/ws

# 应用配置
VITE_APP_TITLE=智能家居语音交互系统
VITE_APP_VERSION=1.0.0
```

### 数据库初始化

#### PostgreSQL 设置
```bash
# 安装PostgreSQL
sudo apt-get install postgresql postgresql-contrib

# 创建数据库和用户
sudo -u postgres psql
CREATE DATABASE smart_home;
CREATE USER smart_home_user WITH PASSWORD 'your_password';
GRANT ALL PRIVILEGES ON DATABASE smart_home TO smart_home_user;
\q

# 初始化数据库表
cd backend/smart-home-api
python -c "from src.main import create_app; app = create_app(); app.app_context().push(); from src.models import db; db.create_all()"
```

#### SQLite 设置 (开发环境)
```bash
# SQLite会自动创建数据库文件
export DATABASE_URL=sqlite:///smart_home.db
python src/main.py
```

### RASA 模型配置

#### 安装RASA
```bash
# 在虚拟环境中安装
pip install rasa

# 初始化RASA项目 (可选)
rasa init --no-prompt

# 训练模型
rasa train

# 启动RASA服务器
rasa run --enable-api --cors "*" --port 5005
```

#### RASA 配置文件
创建 `data/rasa/config.yml`:
```yaml
version: "3.1"

pipeline:
  - name: JiebaTokenizer
  - name: RegexFeaturizer
  - name: LexicalSyntacticFeaturizer
  - name: CountVectorsFeaturizer
  - name: CountVectorsFeaturizer
    analyzer: char_wb
    min_ngram: 1
    max_ngram: 4
  - name: DIETClassifier
    epochs: 100
  - name: EntitySynonymMapper
  - name: ResponseSelector
    epochs: 100

policies:
  - name: MemoizationPolicy
  - name: TEDPolicy
    max_history: 5
    epochs: 100
  - name: RulePolicy
```

### 大模型接入配置

#### OpenAI GPT
```python
# 在 .env 文件中配置
OPENAI_API_KEY=sk-your-api-key
OPENAI_API_BASE=https://api.openai.com/v1
OPENAI_MODEL=gpt-3.5-turbo
```

#### DeepSeek
```python
DEEPSEEK_API_KEY=your-deepseek-api-key
DEEPSEEK_API_BASE=https://api.deepseek.com/v1
DEEPSEEK_MODEL=deepseek-chat
```

#### 通义千问 (Qwen)
```python
QWEN_API_KEY=your-qwen-api-key
QWEN_API_BASE=https://dashscope.aliyuncs.com/api/v1
QWEN_MODEL=qwen-turbo
```

#### 豆包 (Doubao)
```python
DOUBAO_API_KEY=your-doubao-api-key
DOUBAO_API_BASE=https://ark.cn-beijing.volces.com/api/v3
DOUBAO_MODEL=doubao-lite-4k
```

### 反向代理配置

#### Nginx 配置
创建 `/etc/nginx/sites-available/smart-home`:
```nginx
server {
    listen 80;
    server_name your-domain.com;

    # 前端静态文件
    location / {
        root /var/www/smart-home-admin/dist;
        try_files $uri $uri/ /index.html;
    }

    # 后端API代理
    location /api/ {
        proxy_pass http://localhost:5000/api/;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    # WebSocket代理
    location /ws/ {
        proxy_pass http://localhost:5000/ws/;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header Host $host;
    }
}
```

启用配置：
```bash
sudo ln -s /etc/nginx/sites-available/smart-home /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```


## Docker 容器化部署

### 使用 Docker Compose (推荐)
```bash
# 启动所有服务
docker-compose up -d

# 查看服务状态
docker-compose ps

# 查看日志
docker-compose logs -f

# 停止服务
docker-compose down
```

### 单独构建镜像
```bash
# 构建后端镜像
cd backend/smart-home-api
docker build -t smart-home-api .

# 构建前端镜像
cd frontend/smart-home-admin
docker build -t smart-home-admin .

# 运行容器
docker run -d -p 5000:5000 --name api smart-home-api
docker run -d -p 3000:80 --name admin smart-home-admin
```

### Docker Compose 配置优化
更新 `docker/docker-compose.yml`:
```yaml
version: '3.8'

services:
  postgres:
    image: postgres:15
    environment:
      POSTGRES_DB: smart_home
      POSTGRES_USER: smart_home_user
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD}
    volumes:
      - postgres_data:/var/lib/postgresql/data
      - ./init.sql:/docker-entrypoint-initdb.d/init.sql
    ports:
      - "5432:5432"
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U smart_home_user -d smart_home"]
      interval: 30s
      timeout: 10s
      retries: 3

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"
    volumes:
      - redis_data:/data

  api:
    build:
      context: ../backend/smart-home-api
      dockerfile: ../../docker/Dockerfile.backend
    environment:
      DATABASE_URL: postgresql://smart_home_user:${POSTGRES_PASSWORD}@postgres:5432/smart_home
      REDIS_URL: redis://redis:6379/0
      FLASK_ENV: production
    ports:
      - "5000:5000"
    depends_on:
      postgres:
        condition: service_healthy
      redis:
        condition: service_started
    volumes:
      - ../data:/app/data
      - ../logs:/app/logs

  admin:
    build:
      context: ../frontend/smart-home-admin
      dockerfile: ../../docker/Dockerfile.frontend
    ports:
      - "3000:80"
    depends_on:
      - api

volumes:
  postgres_data:
  redis_data:
```

## 云端部署

### 腾讯云部署

#### 1. 云服务器 (CVM) 配置
```bash
# 购买CVM实例
# 推荐配置：2核4GB，Ubuntu 20.04

# 安全组配置
# 开放端口：22(SSH), 80(HTTP), 443(HTTPS), 5000(API)

# 连接服务器
ssh ubuntu@your-server-ip
```

#### 2. 云数据库 PostgreSQL
```bash
# 在腾讯云控制台创建PostgreSQL实例
# 配置网络：选择与CVM相同的VPC
# 记录连接信息：host, port, username, password

# 更新环境变量
DATABASE_URL=postgresql://username:password@host:port/database
```

#### 3. 对象存储 COS (可选)
```bash
# 用于存储RASA模型文件和日志
# 配置访问密钥
COS_SECRET_ID=your-secret-id
COS_SECRET_KEY=your-secret-key
COS_REGION=ap-beijing
COS_BUCKET=smart-home-models
```

#### 4. 部署脚本
创建 `scripts/deploy-tencent.sh`:
```bash
#!/bin/bash

# 更新系统
sudo apt update && sudo apt upgrade -y

# 安装Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh
sudo usermod -aG docker $USER

# 安装Docker Compose
sudo curl -L "https://github.com/docker/compose/releases/download/v2.20.0/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose

# 克隆项目
git clone <your-repository-url>
cd smart-home-voice-system

# 配置环境变量
cp .env.example .env
# 编辑 .env 文件

# 启动服务
docker-compose up -d

# 配置Nginx
sudo apt install nginx -y
sudo cp nginx/smart-home.conf /etc/nginx/sites-available/
sudo ln -s /etc/nginx/sites-available/smart-home.conf /etc/nginx/sites-enabled/
sudo nginx -t && sudo systemctl reload nginx

# 配置SSL证书 (可选)
sudo apt install certbot python3-certbot-nginx -y
sudo certbot --nginx -d your-domain.com
```

### 阿里云部署

#### 1. ECS + RDS + OSS 架构
```bash
# ECS：计算实例
# RDS：关系型数据库
# OSS：对象存储
# SLB：负载均衡器
```

#### 2. 配置示例
```bash
# RDS连接
DATABASE_URL=postgresql://username:password@rm-xxxxx.mysql.rds.aliyuncs.com:5432/smart_home

# OSS配置
OSS_ACCESS_KEY_ID=your-access-key-id
OSS_ACCESS_KEY_SECRET=your-access-key-secret
OSS_ENDPOINT=oss-cn-hangzhou.aliyuncs.com
OSS_BUCKET=smart-home-storage
```

### AWS 部署

#### 1. EC2 + RDS + S3 架构
```bash
# EC2：计算实例
# RDS：PostgreSQL数据库
# S3：文件存储
# ALB：应用负载均衡器
```

#### 2. 部署配置
```bash
# RDS连接
DATABASE_URL=postgresql://username:password@smart-home.xxxxx.us-east-1.rds.amazonaws.com:5432/smart_home

# S3配置
AWS_ACCESS_KEY_ID=your-access-key-id
AWS_SECRET_ACCESS_KEY=your-secret-access-key
AWS_DEFAULT_REGION=us-east-1
S3_BUCKET=smart-home-models
```

## 生产环境优化

### 性能优化
```bash
# 1. 数据库连接池
DATABASE_POOL_SIZE=20
DATABASE_MAX_OVERFLOW=30

# 2. Redis缓存
CACHE_TYPE=redis
CACHE_REDIS_URL=redis://localhost:6379/1

# 3. 异步任务队列
CELERY_BROKER_URL=redis://localhost:6379/2
CELERY_RESULT_BACKEND=redis://localhost:6379/3

# 4. 日志轮转
LOG_MAX_BYTES=10485760  # 10MB
LOG_BACKUP_COUNT=5
```

### 安全配置
```bash
# 1. HTTPS配置
SSL_CERT_PATH=/etc/ssl/certs/smart-home.crt
SSL_KEY_PATH=/etc/ssl/private/smart-home.key

# 2. API限流
RATE_LIMIT_STORAGE_URL=redis://localhost:6379/4
RATE_LIMIT_DEFAULT=100/hour

# 3. CORS配置
CORS_ORIGINS=["https://your-domain.com"]

# 4. 安全头
SECURITY_HEADERS=true
```

### 监控配置
```bash
# 1. 健康检查
HEALTH_CHECK_INTERVAL=30
HEALTH_CHECK_TIMEOUT=10

# 2. 指标收集
METRICS_ENABLED=true
METRICS_PORT=9090

# 3. 日志聚合
LOG_AGGREGATION_URL=https://your-log-service.com
```

## 故障排除

### 常见问题

#### 1. 数据库连接失败
```bash
# 检查数据库服务状态
sudo systemctl status postgresql

# 检查连接配置
psql $DATABASE_URL

# 检查防火墙
sudo ufw status
```

#### 2. RASA模型加载失败
```bash
# 检查模型文件
ls -la data/models/

# 检查RASA服务
rasa run --enable-api --debug

# 重新训练模型
rasa train --force
```

#### 3. 前端无法访问后端
```bash
# 检查CORS配置
curl -H "Origin: http://localhost:5173" \
     -H "Access-Control-Request-Method: GET" \
     -H "Access-Control-Request-Headers: X-Requested-With" \
     -X OPTIONS \
     http://localhost:5000/api/health

# 检查网络连接
telnet localhost 5000
```

#### 4. 大模型API调用失败
```bash
# 检查API密钥
echo $OPENAI_API_KEY

# 测试API连接
curl -H "Authorization: Bearer $OPENAI_API_KEY" \
     https://api.openai.com/v1/models

# 检查网络代理
export https_proxy=http://proxy:port
```

### 日志分析
```bash
# 查看应用日志
tail -f logs/app.log

# 查看错误日志
grep ERROR logs/app.log

# 查看访问日志
tail -f /var/log/nginx/access.log

# 查看系统日志
journalctl -u smart-home-api -f
```

## 维护指南

### 定期维护任务
```bash
# 1. 数据库备份
pg_dump $DATABASE_URL > backup_$(date +%Y%m%d).sql

# 2. 日志清理
find logs/ -name "*.log" -mtime +30 -delete

# 3. 模型文件清理
find data/models/ -name "*.tar.gz" -mtime +7 -delete

# 4. 系统更新
sudo apt update && sudo apt upgrade -y
```

### 扩容方案
```bash
# 1. 水平扩容
# 增加API服务器实例
# 配置负载均衡器

# 2. 垂直扩容
# 升级服务器配置
# 增加内存和CPU

# 3. 数据库扩容
# 读写分离
# 分库分表
```

这份部署指南涵盖了从开发环境到生产环境的完整部署流程，可以根据实际需求选择合适的部署方式。

