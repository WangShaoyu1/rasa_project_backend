import asyncio
from flask import Blueprint, request, jsonify
from src.services.rasa_service_mock import rasa_service
from src.services.llm_service import LLMService
from src.services.device_service import DeviceService
from src.models import db, Conversation

chat_bp = Blueprint('chat', __name__)

llm_service = LLMService()
device_service = DeviceService()

@chat_bp.route('/message', methods=['POST'])
def process_chat_message():
    """处理对话消息（核心接口）"""
    try:
        data = request.get_json()
        
        if not data or 'text' not in data:
            return jsonify({
                'success': False,
                'error': '缺少必需字段：text'
            }), 400
        
        text = data['text']
        session_id = data.get('session_id', 'default')
        
        # 1. 首先尝试使用RASA处理
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        rasa_result = loop.run_until_complete(rasa_service.predict_intent(text, session_id))
        loop.close()
        
        intent = rasa_result.get('intent')
        confidence = rasa_result.get('confidence', 0.0)
        entities = rasa_result.get('entities', [])
        model_used = 'rasa'
        
        # 2. 判断是否需要使用大模型
        if confidence < rasa_service.confidence_threshold:
            # 使用大模型处理
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            llm_result = loop.run_until_complete(llm_service.fallback_response(text))
            loop.close()
            
            if llm_result['success']:
                intent = llm_result.get('intent', intent)
                confidence = llm_result.get('confidence', confidence)
                entities = llm_result.get('entities', entities)
                model_used = llm_result.get('model_used', 'llm')
                bot_response = llm_result.get('response', '抱歉，我无法理解您的指令')
            else:
                bot_response = '抱歉，我暂时无法理解您的指令，请重新描述一下'
        else:
            # 使用RASA生成响应
            if intent in ['control_light', 'control_air_conditioner', 'control_curtain']:
                # 设备控制意图
                control_result = device_service.control_device(intent, entities, text)
                if control_result['success']:
                    bot_response = control_result['message']
                else:
                    bot_response = control_result.get('message', '设备控制失败')
            elif intent == 'greet':
                bot_response = '您好！我是智能家居助手，有什么可以帮您的吗？'
            elif intent == 'goodbye':
                bot_response = '再见！祝您生活愉快！'
            else:
                bot_response = '好的，我明白了'
        
        # 3. 保存对话记录
        conversation = Conversation.create_from_dict({
            'session_id': session_id,
            'user_message': text,
            'bot_response': bot_response,
            'intent': intent,
            'confidence': confidence,
            'entities': entities,
            'model_used': model_used
        })
        db.session.add(conversation)
        db.session.commit()
        
        # 4. 返回响应
        return jsonify({
            'success': True,
            'data': {
                'response': bot_response,
                'intent': intent,
                'confidence': confidence,
                'entities': entities,
                'model_used': model_used,
                'session_id': session_id
            }
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e),
            'response': '系统出现错误，请稍后再试'
        }), 500

@chat_bp.route('/history', methods=['GET'])
def get_chat_history():
    """获取对话历史"""
    try:
        session_id = request.args.get('session_id')
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        
        query = Conversation.query
        if session_id:
            query = query.filter_by(session_id=session_id)
        
        pagination = query.order_by(Conversation.created_at.desc()).paginate(
            page=page, per_page=per_page, error_out=False
        )
        
        return jsonify({
            'success': True,
            'data': [conv.to_dict() for conv in pagination.items],
            'pagination': {
                'page': page,
                'per_page': per_page,
                'total': pagination.total,
                'pages': pagination.pages
            }
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@chat_bp.route('/history/<session_id>', methods=['DELETE'])
def clear_session_history(session_id):
    """清除指定会话的对话历史"""
    try:
        deleted_count = Conversation.query.filter_by(session_id=session_id).delete()
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': f'已清除 {deleted_count} 条对话记录'
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@chat_bp.route('/sessions', methods=['GET'])
def get_chat_sessions():
    """获取对话会话列表"""
    try:
        # 获取所有会话ID及其最后一条消息
        sessions = db.session.query(
            Conversation.session_id,
            db.func.max(Conversation.created_at).label('last_message_time'),
            db.func.count(Conversation.id).label('message_count')
        ).group_by(Conversation.session_id).order_by(
            db.func.max(Conversation.created_at).desc()
        ).all()
        
        session_list = []
        for session in sessions:
            # 获取最后一条消息
            last_message = Conversation.query.filter_by(
                session_id=session.session_id
            ).order_by(Conversation.created_at.desc()).first()
            
            session_list.append({
                'session_id': session.session_id,
                'last_message_time': session.last_message_time.isoformat(),
                'message_count': session.message_count,
                'last_user_message': last_message.user_message if last_message else '',
                'last_bot_response': last_message.bot_response if last_message else ''
            })
        
        return jsonify({
            'success': True,
            'data': session_list
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@chat_bp.route('/statistics', methods=['GET'])
def get_chat_statistics():
    """获取对话统计信息"""
    try:
        # 总对话数
        total_conversations = Conversation.query.count()
        
        # 按意图统计
        intent_stats = db.session.query(
            Conversation.intent,
            db.func.count(Conversation.id).label('count')
        ).group_by(Conversation.intent).all()
        
        intent_distribution = {stat.intent or 'unknown': stat.count for stat in intent_stats}
        
        # 按模型统计
        model_stats = db.session.query(
            Conversation.model_used,
            db.func.count(Conversation.id).label('count')
        ).group_by(Conversation.model_used).all()
        
        model_distribution = {stat.model_used or 'unknown': stat.count for stat in model_stats}
        
        # 平均置信度
        avg_confidence = db.session.query(
            db.func.avg(Conversation.confidence)
        ).scalar() or 0.0
        
        # 会话数
        session_count = db.session.query(
            db.func.count(db.func.distinct(Conversation.session_id))
        ).scalar() or 0
        
        return jsonify({
            'success': True,
            'data': {
                'total_conversations': total_conversations,
                'session_count': session_count,
                'average_confidence': round(avg_confidence, 3),
                'intent_distribution': intent_distribution,
                'model_distribution': model_distribution
            }
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@chat_bp.route('/intent/predict', methods=['POST'])
def predict_intent_only():
    """仅预测意图（不执行设备控制）"""
    try:
        data = request.get_json()
        
        if not data or 'text' not in data:
            return jsonify({
                'success': False,
                'error': '缺少必需字段：text'
            }), 400
        
        text = data['text']
        session_id = data.get('session_id', 'test')
        
        # 使用RASA预测意图
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        rasa_result = loop.run_until_complete(rasa_service.predict_intent(text, session_id))
        loop.close()
        
        confidence = rasa_result.get('confidence', 0.0)
        
        # 如果置信度低，尝试使用大模型
        if confidence < rasa_service.confidence_threshold:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            llm_result = loop.run_until_complete(llm_service.process_with_llm(text))
            loop.close()
            
            if llm_result['success']:
                extracted = llm_service.extract_intent_and_entities(llm_result)
                return jsonify({
                    'success': True,
                    'data': {
                        'intent': extracted['intent'],
                        'confidence': extracted['confidence'],
                        'entities': extracted['entities'],
                        'model_used': f"llm_{extracted.get('provider', 'unknown')}"
                    }
                })
        
        return jsonify({
            'success': True,
            'data': {
                'intent': rasa_result.get('intent'),
                'confidence': confidence,
                'entities': rasa_result.get('entities', []),
                'model_used': 'rasa'
            }
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

