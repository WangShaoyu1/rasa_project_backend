import asyncio
from flask import Blueprint, request, jsonify
from src.services.rasa_service_mock import rasa_service
from src.models import db, Model

rasa_bp = Blueprint('rasa', __name__)


@rasa_bp.route('/models', methods=['GET'])
def get_models():
    """获取模型列表"""
    try:
        models = Model.query.order_by(Model.created_at.desc()).all()
        return jsonify({
            'success': True,
            'data': [model.to_dict() for model in models]
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@rasa_bp.route('/models/<model_id>', methods=['GET'])
def get_model(model_id):
    """获取单个模型信息"""
    try:
        model = Model.query.filter_by(id=model_id).first()
        
        if not model:
            return jsonify({
                'success': False,
                'error': '模型不存在'
            }), 404
        
        return jsonify({
            'success': True,
            'data': model.to_dict()
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@rasa_bp.route('/models/<model_id>/load', methods=['POST'])
def load_model(model_id):
    """加载指定模型"""
    try:
        model = Model.query.filter_by(id=model_id).first()
        
        if not model:
            return jsonify({
                'success': False,
                'error': '模型不存在'
            }), 404
        
        if model.status != 'ready':
            return jsonify({
                'success': False,
                'error': '模型状态不是ready，无法加载'
            }), 400
        
        # 异步加载模型
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        success = loop.run_until_complete(rasa_service.load_model(model.model_path))
        loop.close()
        
        if success:
            return jsonify({
                'success': True,
                'message': f'模型 {model.name} 加载成功'
            })
        else:
            return jsonify({
                'success': False,
                'error': '模型加载失败'
            }), 500
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@rasa_bp.route('/train', methods=['POST'])
def train_model():
    """训练新模型"""
    try:
        data = request.get_json() or {}
        model_name = data.get('model_name')
        
        # 异步训练模型
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        result = loop.run_until_complete(rasa_service.train_model(model_name))
        loop.close()
        
        if result['success']:
            return jsonify(result)
        else:
            return jsonify(result), 500
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e),
            'message': f'训练模型失败: {str(e)}'
        }), 500

@rasa_bp.route('/predict', methods=['POST'])
def predict_intent():
    """预测意图"""
    try:
        data = request.get_json()
        
        if not data or 'text' not in data:
            return jsonify({
                'success': False,
                'error': '缺少必需字段：text'
            }), 400
        
        text = data['text']
        session_id = data.get('session_id', 'default')
        
        # 异步预测意图
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        result = loop.run_until_complete(rasa_service.predict_intent(text, session_id))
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

@rasa_bp.route('/process', methods=['POST'])
def process_message():
    """处理完整对话消息"""
    try:
        data = request.get_json()
        
        if not data or 'text' not in data:
            return jsonify({
                'success': False,
                'error': '缺少必需字段：text'
            }), 400
        
        text = data['text']
        session_id = data.get('session_id', 'default')
        
        # 异步处理消息
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        result = loop.run_until_complete(rasa_service.process_message(text, session_id))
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

@rasa_bp.route('/test', methods=['POST'])
def test_model():
    """测试模型准确率"""
    try:
        data = request.get_json()
        
        if not data or 'test_data' not in data:
            return jsonify({
                'success': False,
                'error': '缺少测试数据'
            }), 400
        
        test_data = data['test_data']
        
        # 验证测试数据格式
        for item in test_data:
            if 'text' not in item or 'intent' not in item:
                return jsonify({
                    'success': False,
                    'error': '测试数据格式错误，需要包含text和intent字段'
                }), 400
        
        # 异步测试模型
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        result = loop.run_until_complete(rasa_service.test_model(test_data))
        loop.close()
        
        return jsonify(result)
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@rasa_bp.route('/test/single', methods=['POST'])
def test_single():
    """单条测试"""
    try:
        data = request.get_json()
        
        if not data or 'text' not in data or 'expected_intent' not in data:
            return jsonify({
                'success': False,
                'error': '缺少必需字段：text 和 expected_intent'
            }), 400
        
        text = data['text']
        expected_intent = data['expected_intent']
        session_id = data.get('session_id', 'test')
        
        # 异步预测意图
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        prediction = loop.run_until_complete(rasa_service.predict_intent(text, session_id))
        loop.close()
        
        predicted_intent = prediction.get('intent')
        confidence = prediction.get('confidence', 0.0)
        entities = prediction.get('entities', [])
        
        is_correct = predicted_intent == expected_intent
        
        return jsonify({
            'success': True,
            'data': {
                'text': text,
                'expected_intent': expected_intent,
                'predicted_intent': predicted_intent,
                'confidence': confidence,
                'entities': entities,
                'correct': is_correct
            }
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@rasa_bp.route('/config/generate', methods=['GET'])
def generate_config():
    """生成RASA配置文件"""
    try:
        config_data = rasa_service.generate_config_data()
        return jsonify({
            'success': True,
            'data': config_data
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@rasa_bp.route('/training-data/generate', methods=['GET'])
def generate_training_data():
    """生成RASA训练数据"""
    try:
        nlu_data = rasa_service.generate_training_data()
        return jsonify({
            'success': True,
            'data': nlu_data
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@rasa_bp.route('/domain/generate', methods=['GET'])
def generate_domain():
    """生成RASA Domain数据"""
    try:
        domain_data = rasa_service.generate_domain_data()
        return jsonify({
            'success': True,
            'data': domain_data
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@rasa_bp.route('/stories/generate', methods=['GET'])
def generate_stories():
    """生成RASA Stories数据"""
    try:
        stories_data = rasa_service.generate_stories_data()
        return jsonify({
            'success': True,
            'data': stories_data
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@rasa_bp.route('/status', methods=['GET'])
def get_status():
    """获取RASA服务状态"""
    try:
        status = {
            'model_loaded': rasa_service.agent is not None,
            'model_path': rasa_service.model_path,
            'confidence_threshold': rasa_service.confidence_threshold
        }
        
        if rasa_service.agent:
            status['model_ready'] = True
        else:
            status['model_ready'] = False
        
        return jsonify({
            'success': True,
            'data': status
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

