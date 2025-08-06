import json
import asyncio
from typing import Dict, List, Optional, Any
import openai
import requests
from src.models import LLMConfig, SystemConfig
from src.config import Config

class LLMService:
    """大模型接入服务"""
    
    def __init__(self):
        self.config = Config()
        self.active_configs = {}
        self.load_active_configs()
    
    def load_active_configs(self):
        """加载激活的大模型配置"""
        try:
            configs = LLMConfig.query.filter_by(is_active=True).order_by(LLMConfig.priority.desc()).all()
            self.active_configs = {}
            
            for config in configs:
                self.active_configs[config.provider] = {
                    'model_name': config.model_name,
                    'api_key': config.api_key,
                    'base_url': config.base_url,
                    'priority': config.priority
                }
        except Exception as e:
            print(f"加载大模型配置失败: {e}")
    
    def get_system_prompt(self) -> str:
        """获取系统提示词"""
        return """你是一个智能家居语音助手，专门帮助用户控制家中的智能设备。

你的主要功能包括：
1. 理解用户的设备控制指令
2. 识别设备类型、位置和操作
3. 提供友好的响应

支持的设备类型：
- 灯光（客厅灯、卧室灯、厨房灯等）
- 空调（客厅空调、卧室空调等）
- 窗帘（客厅窗帘、卧室窗帘等）
- 电视、音响、净化器等

支持的操作：
- 开启/关闭设备
- 调节亮度、温度、音量等
- 查询设备状态

请根据用户的指令，识别出：
1. 意图（intent）：如control_light、control_air_conditioner等
2. 实体（entities）：设备类型、位置、操作参数等
3. 提供合适的响应

请用JSON格式回复，包含：
{
    "intent": "意图名称",
    "entities": [{"entity": "实体类型", "value": "实体值", "start": 开始位置, "end": 结束位置}],
    "response": "给用户的回复",
    "confidence": 置信度(0-1)
}"""
    
    async def call_openai_api(self, text: str, config: Dict[str, Any]) -> Dict[str, Any]:
        """调用OpenAI API"""
        try:
            client = openai.AsyncOpenAI(
                api_key=config['api_key'],
                base_url=config['base_url']
            )
            
            messages = [
                {"role": "system", "content": self.get_system_prompt()},
                {"role": "user", "content": f"用户说：{text}"}
            ]
            
            response = await client.chat.completions.create(
                model=config['model_name'],
                messages=messages,
                temperature=0.3,
                max_tokens=1000
            )
            
            content = response.choices[0].message.content
            
            # 尝试解析JSON响应
            try:
                result = json.loads(content)
                return {
                    'success': True,
                    'result': result,
                    'provider': 'openai'
                }
            except json.JSONDecodeError:
                # 如果不是JSON格式，返回文本响应
                return {
                    'success': True,
                    'result': {
                        'intent': 'unknown',
                        'entities': [],
                        'response': content,
                        'confidence': 0.5
                    },
                    'provider': 'openai'
                }
                
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'provider': 'openai'
            }
    
    async def call_generic_api(self, text: str, config: Dict[str, Any], provider: str) -> Dict[str, Any]:
        """调用通用大模型API"""
        try:
            headers = {
                'Authorization': f'Bearer {config["api_key"]}',
                'Content-Type': 'application/json'
            }
            
            data = {
                'model': config['model_name'],
                'messages': [
                    {"role": "system", "content": self.get_system_prompt()},
                    {"role": "user", "content": f"用户说：{text}"}
                ],
                'temperature': 0.3,
                'max_tokens': 1000
            }
            
            async with asyncio.timeout(30):  # 30秒超时
                response = requests.post(
                    f"{config['base_url']}/chat/completions",
                    headers=headers,
                    json=data,
                    timeout=30
                )
            
            if response.status_code == 200:
                result = response.json()
                content = result['choices'][0]['message']['content']
                
                # 尝试解析JSON响应
                try:
                    parsed_result = json.loads(content)
                    return {
                        'success': True,
                        'result': parsed_result,
                        'provider': provider
                    }
                except json.JSONDecodeError:
                    return {
                        'success': True,
                        'result': {
                            'intent': 'unknown',
                            'entities': [],
                            'response': content,
                            'confidence': 0.5
                        },
                        'provider': provider
                    }
            else:
                return {
                    'success': False,
                    'error': f'API调用失败: {response.status_code}',
                    'provider': provider
                }
                
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'provider': provider
            }
    
    async def process_with_llm(self, text: str, preferred_provider: str = None) -> Dict[str, Any]:
        """使用大模型处理文本"""
        try:
            # 重新加载配置
            self.load_active_configs()
            
            if not self.active_configs:
                return {
                    'success': False,
                    'error': '没有可用的大模型配置'
                }
            
            # 确定使用的提供商
            providers_to_try = []
            
            if preferred_provider and preferred_provider in self.active_configs:
                providers_to_try.append(preferred_provider)
            
            # 按优先级排序其他提供商
            other_providers = sorted(
                [p for p in self.active_configs.keys() if p != preferred_provider],
                key=lambda p: self.active_configs[p]['priority'],
                reverse=True
            )
            providers_to_try.extend(other_providers)
            
            # 依次尝试调用
            for provider in providers_to_try:
                config = self.active_configs[provider]
                
                try:
                    if provider == 'openai':
                        result = await self.call_openai_api(text, config)
                    else:
                        result = await self.call_generic_api(text, config, provider)
                    
                    if result['success']:
                        return result
                    
                except Exception as e:
                    print(f"调用 {provider} 失败: {e}")
                    continue
            
            return {
                'success': False,
                'error': '所有大模型调用都失败了'
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def extract_intent_and_entities(self, llm_result: Dict[str, Any]) -> Dict[str, Any]:
        """从大模型结果中提取意图和实体"""
        try:
            if not llm_result.get('success'):
                return {
                    'intent': 'unknown',
                    'entities': [],
                    'confidence': 0.0,
                    'response': '抱歉，我无法理解您的指令'
                }
            
            result = llm_result.get('result', {})
            
            return {
                'intent': result.get('intent', 'unknown'),
                'entities': result.get('entities', []),
                'confidence': result.get('confidence', 0.5),
                'response': result.get('response', '好的，我明白了'),
                'provider': llm_result.get('provider', 'unknown')
            }
            
        except Exception as e:
            return {
                'intent': 'unknown',
                'entities': [],
                'confidence': 0.0,
                'response': f'处理结果时出错: {str(e)}'
            }
    
    async def fallback_response(self, text: str) -> Dict[str, Any]:
        """当RASA置信度低时的回退处理"""
        try:
            # 使用大模型处理
            llm_result = await self.process_with_llm(text)
            
            if llm_result['success']:
                extracted = self.extract_intent_and_entities(llm_result)
                return {
                    'success': True,
                    'intent': extracted['intent'],
                    'entities': extracted['entities'],
                    'confidence': extracted['confidence'],
                    'response': extracted['response'],
                    'model_used': f"llm_{extracted.get('provider', 'unknown')}"
                }
            else:
                return {
                    'success': False,
                    'intent': 'unknown',
                    'entities': [],
                    'confidence': 0.0,
                    'response': '抱歉，我暂时无法理解您的指令，请重新描述一下',
                    'model_used': 'fallback',
                    'error': llm_result.get('error')
                }
                
        except Exception as e:
            return {
                'success': False,
                'intent': 'unknown',
                'entities': [],
                'confidence': 0.0,
                'response': '系统出现错误，请稍后再试',
                'model_used': 'error',
                'error': str(e)
            }
    
    def add_llm_config(self, provider: str, model_name: str, api_key: str, 
                      base_url: str, is_active: bool = True, priority: int = 0) -> bool:
        """添加大模型配置"""
        try:
            # 检查是否已存在
            existing = LLMConfig.query.filter_by(provider=provider, model_name=model_name).first()
            if existing:
                # 更新现有配置
                existing.api_key = api_key
                existing.base_url = base_url
                existing.is_active = is_active
                existing.priority = priority
            else:
                # 创建新配置
                config = LLMConfig(
                    provider=provider,
                    model_name=model_name,
                    api_key=api_key,
                    base_url=base_url,
                    is_active=is_active,
                    priority=priority
                )
                from src.models import db
                db.session.add(config)
            
            from src.models import db
            db.session.commit()
            
            # 重新加载配置
            self.load_active_configs()
            return True
            
        except Exception as e:
            print(f"添加大模型配置失败: {e}")
            return False

