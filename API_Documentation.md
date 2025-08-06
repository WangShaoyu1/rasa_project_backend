# 智能家居语音交互系统 API 文档

## 概述

本文档描述了智能家居语音交互系统的RESTful API接口。系统基于RASA + 大模型协同架构，提供训练数据管理、模型训练、设备控制、对话处理等功能。

## 基础信息

- **Base URL**: `http://localhost:5000/api`
- **Content-Type**: `application/json`
- **响应格式**: JSON

## 通用响应格式

### 成功响应
```json
{
    "success": true,
    "data": {},
    "message": "操作成功"
}
```

### 错误响应
```json
{
    "success": false,
    "error": "错误信息",
    "message": "操作失败"
}
```

## API 接口

### 1. 训练数据管理 (`/training`)

#### 1.1 获取训练数据列表
- **GET** `/training/data`
- **参数**:
  - `page`: 页码 (默认: 1)
  - `per_page`: 每页数量 (默认: 20)
  - `intent`: 意图过滤

#### 1.2 创建训练数据
- **POST** `/training/data`
- **请求体**:
```json
{
    "text": "打开客厅灯",
    "intent": "control_light",
    "entities": [
        {"entity": "location", "value": "客厅", "start": 2, "end": 4},
        {"entity": "device", "value": "灯", "start": 4, "end": 5}
    ]
}
```

#### 1.3 批量导入训练数据
- **POST** `/training/data/import`
- **请求体**:
```json
{
    "type": "json",
    "data": [
        {"text": "你好", "intent": "greet"},
        {"text": "再见", "intent": "goodbye"}
    ]
}
```

#### 1.4 导出训练数据
- **GET** `/training/data/export?format=json`

#### 1.5 意图管理
- **GET** `/training/intents` - 获取意图列表
- **POST** `/training/intents` - 创建意图
- **PUT** `/training/intents/{id}` - 更新意图
- **DELETE** `/training/intents/{id}` - 删除意图

#### 1.6 实体管理
- **GET** `/training/entities` - 获取实体列表
- **POST** `/training/entities` - 创建实体
- **PUT** `/training/entities/{id}` - 更新实体
- **DELETE** `/training/entities/{id}` - 删除实体

### 2. RASA模型管理 (`/rasa`)

#### 2.1 模型列表
- **GET** `/rasa/models`

#### 2.2 训练模型
- **POST** `/rasa/train`
- **请求体**:
```json
{
    "model_name": "model_20250806"
}
```

#### 2.3 加载模型
- **POST** `/rasa/models/{model_id}/load`

#### 2.4 预测意图
- **POST** `/rasa/predict`
- **请求体**:
```json
{
    "text": "打开客厅灯",
    "session_id": "user123"
}
```

#### 2.5 测试模型
- **POST** `/rasa/test`
- **请求体**:
```json
{
    "test_data": [
        {"text": "你好", "intent": "greet"},
        {"text": "打开灯", "intent": "control_light"}
    ]
}
```

#### 2.6 单条测试
- **POST** `/rasa/test/single`
- **请求体**:
```json
{
    "text": "打开客厅灯",
    "expected_intent": "control_light"
}
```

### 3. 大模型管理 (`/llm`)

#### 3.1 配置管理
- **GET** `/llm/configs` - 获取配置列表
- **POST** `/llm/configs` - 创建配置
- **PUT** `/llm/configs/{id}` - 更新配置
- **DELETE** `/llm/configs/{id}` - 删除配置

#### 3.2 创建大模型配置
- **POST** `/llm/configs`
- **请求体**:
```json
{
    "provider": "openai",
    "model_name": "gpt-3.5-turbo",
    "api_key": "sk-xxx",
    "base_url": "https://api.openai.com/v1",
    "is_active": true,
    "priority": 10
}
```

#### 3.3 测试大模型
- **POST** `/llm/test`
- **请求体**:
```json
{
    "text": "打开客厅灯",
    "provider": "openai"
}
```

#### 3.4 获取支持的提供商
- **GET** `/llm/providers`

### 4. 设备管理 (`/devices`)

#### 4.1 设备列表
- **GET** `/devices`
- **参数**:
  - `type`: 设备类型过滤
  - `location`: 位置过滤

#### 4.2 创建设备
- **POST** `/devices`
- **请求体**:
```json
{
    "name": "客厅灯",
    "device_type": "light",
    "location": "living_room",
    "properties": {
        "power": "off",
        "brightness": 80
    }
}
```

#### 4.3 控制设备
- **POST** `/devices/control`
- **请求体**:
```json
{
    "intent": "control_light",
    "entities": [
        {"entity": "location", "value": "客厅"},
        {"entity": "device", "value": "灯"}
    ],
    "text": "打开客厅灯"
}
```

#### 4.4 设备类型和位置
- **GET** `/devices/types` - 获取设备类型
- **GET** `/devices/locations` - 获取位置列表

### 5. 对话接口 (`/chat`)

#### 5.1 处理对话消息（核心接口）
- **POST** `/chat/message`
- **请求体**:
```json
{
    "text": "打开客厅灯",
    "session_id": "user123"
}
```
- **响应**:
```json
{
    "success": true,
    "data": {
        "response": "已打开客厅灯",
        "intent": "control_light",
        "confidence": 0.95,
        "entities": [...],
        "model_used": "rasa",
        "session_id": "user123"
    }
}
```

#### 5.2 对话历史
- **GET** `/chat/history` - 获取对话历史
- **GET** `/chat/sessions` - 获取会话列表
- **DELETE** `/chat/history/{session_id}` - 清除会话历史

#### 5.3 仅预测意图
- **POST** `/chat/intent/predict`
- **请求体**:
```json
{
    "text": "打开客厅灯"
}
```

### 6. 系统状态

#### 6.1 健康检查
- **GET** `/health`

#### 6.2 服务状态
- **GET** `/rasa/status` - RASA服务状态
- **GET** `/llm/status` - 大模型服务状态

## 错误码

| 状态码 | 说明 |
|--------|------|
| 200 | 成功 |
| 400 | 请求参数错误 |
| 404 | 资源不存在 |
| 500 | 服务器内部错误 |

## 使用示例

### 完整对话流程

1. **配置大模型**:
```bash
curl -X POST http://localhost:5000/api/llm/configs \
  -H "Content-Type: application/json" \
  -d '{
    "provider": "openai",
    "model_name": "gpt-3.5-turbo",
    "api_key": "your-api-key",
    "base_url": "https://api.openai.com/v1",
    "is_active": true,
    "priority": 10
  }'
```

2. **导入训练数据**:
```bash
curl -X POST http://localhost:5000/api/training/data/import \
  -H "Content-Type: application/json" \
  -d '{
    "type": "json",
    "data": [
      {"text": "打开客厅灯", "intent": "control_light"},
      {"text": "关闭空调", "intent": "control_air_conditioner"}
    ]
  }'
```

3. **训练模型**:
```bash
curl -X POST http://localhost:5000/api/rasa/train \
  -H "Content-Type: application/json" \
  -d '{"model_name": "home_model_v1"}'
```

4. **发送对话消息**:
```bash
curl -X POST http://localhost:5000/api/chat/message \
  -H "Content-Type: application/json" \
  -d '{
    "text": "打开客厅灯",
    "session_id": "user123"
  }'
```

## 注意事项

1. **RASA模型**: 首次使用需要先导入训练数据并训练模型
2. **大模型配置**: 需要有效的API密钥才能使用大模型功能
3. **设备控制**: 目前为模拟控制，实际部署时需要集成真实设备接口
4. **会话管理**: 系统会自动保存对话历史，支持多会话并发

