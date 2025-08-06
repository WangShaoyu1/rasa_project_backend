import asyncio
from flask import Blueprint, request, jsonify
from src.services.llm_service import LLMService
from src.models import db, LLMConfig

llm_bp = Blueprint('llm', __name__)
llm_service = LLMService()

@llm_bp.route('/configs', methods=['GET'])
def get_llm_configs():
    """获取大模型配置列表"""
    try:
        configs = LLMConfig.query.order_by(LLMConfig.priority.desc()).all()
        return jsonify({
            'success': True,
            'data': [config.to_dict() for config in configs]
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@llm_bp.route('/configs', methods=['POST'])
def create_llm_config():
    """创建大模型配置"""
    try:
        data = request.get_json()
        
        required_fields = ['provider', 'model_name', 'api_key', 'base_url']
        for field in required_fields:
            if field not in data:
                return jsonify({
                    'success': False,
                    'error': f'缺少必需字段：{field}'
                }), 400
        
        # 检查是否已存在相同配置
        existing = LLMConfig.query.filter_by(
            provider=data['provider'],
            model_name=data['model_name']
        ).first()
        
        if existing:
            return jsonify({
                'success': False,
                'error': '相同的大模型配置已存在'
            }), 400
        
        config = LLMConfig.create_from_dict(data)
        db.session.add(config)
        db.session.commit()
        
        # 重新加载配置
        llm_service.load_active_configs()
        
        return jsonify({
            'success': True,
            'data': config.to_dict(),
            'message': '大模型配置创建成功'
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@llm_bp.route('/configs/<config_id>', methods=['PUT'])
def update_llm_config(config_id):
    """更新大模型配置"""
    try:
        data = request.get_json()
        config = LLMConfig.query.filter_by(id=config_id).first()
        
        if not config:
            return jsonify({
                'success': False,
                'error': '配置不存在'
            }), 404
        
        # 更新字段
        if 'provider' in data:
            config.provider = data['provider']
        if 'model_name' in data:
            config.model_name = data['model_name']
        if 'api_key' in data:
            config.api_key = data['api_key']
        if 'base_url' in data:
            config.base_url = data['base_url']
        if 'is_active' in data:
            config.is_active = data['is_active']
        if 'priority' in data:
            config.priority = data['priority']
        
        db.session.commit()
        
        # 重新加载配置
        llm_service.load_active_configs()
        
        return jsonify({
            'success': True,
            'data': config.to_dict(),
            'message': '大模型配置更新成功'
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@llm_bp.route('/configs/<config_id>', methods=['DELETE'])
def delete_llm_config(config_id):
    """删除大模型配置"""
    try:
        config = LLMConfig.query.filter_by(id=config_id).first()
        
        if not config:
            return jsonify({
                'success': False,
                'error': '配置不存在'
            }), 404
        
        db.session.delete(config)
        db.session.commit()
        
        # 重新加载配置
        llm_service.load_active_configs()
        
        return jsonify({
            'success': True,
            'message': '大模型配置删除成功'
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@llm_bp.route('/configs/<config_id>/toggle', methods=['POST'])
def toggle_llm_config(config_id):
    """切换大模型配置的激活状态"""
    try:
        config = LLMConfig.query.filter_by(id=config_id).first()
        
        if not config:
            return jsonify({
                'success': False,
                'error': '配置不存在'
            }), 404
        
        config.is_active = not config.is_active
        db.session.commit()
        
        # 重新加载配置
        llm_service.load_active_configs()
        
        status = '激活' if config.is_active else '停用'
        return jsonify({
            'success': True,
            'data': config.to_dict(),
            'message': f'大模型配置已{status}'
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@llm_bp.route('/test', methods=['POST'])
def test_llm():
    """测试大模型调用"""
    try:
        data = request.get_json()
        
        if not data or 'text' not in data:
            return jsonify({
                'success': False,
                'error': '缺少必需字段：text'
            }), 400
        
        text = data['text']
        preferred_provider = data.get('provider')
        
        # 异步调用大模型
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        result = loop.run_until_complete(llm_service.process_with_llm(text, preferred_provider))
        loop.close()
        
        return jsonify({
            'success': True,
            'data': result
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@llm_bp.route('/fallback', methods=['POST'])
def fallback_response():
    """大模型回退处理"""
    try:
        data = request.get_json()
        
        if not data or 'text' not in data:
            return jsonify({
                'success': False,
                'error': '缺少必需字段：text'
            }), 400
        
        text = data['text']
        
        # 异步调用回退处理
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        result = loop.run_until_complete(llm_service.fallback_response(text))
        loop.close()
        
        return jsonify(result)
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@llm_bp.route('/providers', methods=['GET'])
def get_supported_providers():
    """获取支持的大模型提供商列表"""
    try:
        providers = [
            {
                'name': 'openai',
                'display_name': 'OpenAI',
                'models': ['gpt-3.5-turbo', 'gpt-4', 'gpt-4-turbo'],
                'default_base_url': 'https://api.openai.com/v1'
            },
            {
                'name': 'deepseek',
                'display_name': 'DeepSeek',
                'models': ['deepseek-chat', 'deepseek-coder'],
                'default_base_url': 'https://api.deepseek.com/v1'
            },
            {
                'name': 'qwen',
                'display_name': '通义千问',
                'models': ['qwen-turbo', 'qwen-plus', 'qwen-max'],
                'default_base_url': 'https://dashscope.aliyuncs.com/compatible-mode/v1'
            },
            {
                'name': 'gemini',
                'display_name': 'Google Gemini',
                'models': ['gemini-pro', 'gemini-pro-vision'],
                'default_base_url': 'https://generativelanguage.googleapis.com/v1'
            },
            {
                'name': 'doubao',
                'display_name': '豆包',
                'models': ['doubao-lite-4k', 'doubao-pro-4k'],
                'default_base_url': 'https://ark.cn-beijing.volces.com/api/v3'
            },
            {
                'name': 'claude',
                'display_name': 'Claude',
                'models': ['claude-3-haiku', 'claude-3-sonnet', 'claude-3-opus'],
                'default_base_url': 'https://api.anthropic.com/v1'
            }
        ]
        
        return jsonify({
            'success': True,
            'data': providers
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@llm_bp.route('/status', methods=['GET'])
def get_llm_status():
    """获取大模型服务状态"""
    try:
        active_configs = llm_service.active_configs
        
        status = {
            'active_configs_count': len(active_configs),
            'active_providers': list(active_configs.keys()),
            'configs': []
        }
        
        for provider, config in active_configs.items():
            status['configs'].append({
                'provider': provider,
                'model_name': config['model_name'],
                'priority': config['priority'],
                'has_api_key': bool(config.get('api_key'))
            })
        
        return jsonify({
            'success': True,
            'data': status
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@llm_bp.route('/reload', methods=['POST'])
def reload_configs():
    """重新加载大模型配置"""
    try:
        llm_service.load_active_configs()
        
        return jsonify({
            'success': True,
            'message': '大模型配置重新加载成功',
            'active_configs_count': len(llm_service.active_configs)
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

