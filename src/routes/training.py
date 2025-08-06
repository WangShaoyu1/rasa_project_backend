from flask import Blueprint, request, jsonify
from src.services.training_service import TrainingService
from src.models import db, TrainingData, Intent, Entity

training_bp = Blueprint('training', __name__)
training_service = TrainingService()

@training_bp.route('/data', methods=['GET'])
def get_training_data():
    """获取训练数据列表"""
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        intent_filter = request.args.get('intent')
        
        query = TrainingData.query
        if intent_filter:
            query = query.filter_by(intent=intent_filter)
        
        pagination = query.paginate(
            page=page, per_page=per_page, error_out=False
        )
        
        return jsonify({
            'success': True,
            'data': [item.to_dict() for item in pagination.items],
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

@training_bp.route('/data', methods=['POST'])
def create_training_data():
    """创建单条训练数据"""
    try:
        data = request.get_json()
        
        if not data or 'text' not in data or 'intent' not in data:
            return jsonify({
                'success': False,
                'error': '缺少必需字段：text 和 intent'
            }), 400
        
        training_data = TrainingData.create_from_dict(data)
        db.session.add(training_data)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'data': training_data.to_dict(),
            'message': '训练数据创建成功'
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@training_bp.route('/data/<data_id>', methods=['PUT'])
def update_training_data(data_id):
    """更新训练数据"""
    try:
        data = request.get_json()
        training_data = TrainingData.query.filter_by(id=data_id).first()
        
        if not training_data:
            return jsonify({
                'success': False,
                'error': '训练数据不存在'
            }), 404
        
        if 'text' in data:
            training_data.text = data['text']
        if 'intent' in data:
            training_data.intent = data['intent']
        if 'entities' in data:
            training_data.entities = data['entities']
        if 'metadata' in data:
            training_data.metadata = data['metadata']
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'data': training_data.to_dict(),
            'message': '训练数据更新成功'
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@training_bp.route('/data/<data_id>', methods=['DELETE'])
def delete_training_data(data_id):
    """删除训练数据"""
    try:
        training_data = TrainingData.query.filter_by(id=data_id).first()
        
        if not training_data:
            return jsonify({
                'success': False,
                'error': '训练数据不存在'
            }), 404
        
        db.session.delete(training_data)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': '训练数据删除成功'
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@training_bp.route('/data/import', methods=['POST'])
def import_training_data():
    """批量导入训练数据"""
    try:
        data = request.get_json()
        
        if not data or 'data' not in data:
            return jsonify({
                'success': False,
                'error': '缺少数据字段'
            }), 400
        
        import_type = data.get('type', 'json')
        
        if import_type == 'json':
            result = training_service.import_training_data_from_json(data['data'])
        elif import_type == 'csv':
            result = training_service.import_training_data_from_csv(data['data'])
        else:
            return jsonify({
                'success': False,
                'error': '不支持的导入类型'
            }), 400
        
        return jsonify(result)
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@training_bp.route('/data/export', methods=['GET'])
def export_training_data():
    """导出训练数据"""
    try:
        export_format = request.args.get('format', 'json')
        
        if export_format == 'json':
            result = training_service.export_training_data_to_json()
        else:
            return jsonify({
                'success': False,
                'error': '不支持的导出格式'
            }), 400
        
        return jsonify(result)
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@training_bp.route('/intents', methods=['GET'])
def get_intents():
    """获取意图列表"""
    try:
        intents = Intent.query.all()
        return jsonify({
            'success': True,
            'data': [intent.to_dict() for intent in intents]
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@training_bp.route('/intents', methods=['POST'])
def create_intent():
    """创建意图"""
    try:
        data = request.get_json()
        
        if not data or 'name' not in data:
            return jsonify({
                'success': False,
                'error': '缺少必需字段：name'
            }), 400
        
        # 检查是否已存在
        existing = Intent.query.filter_by(name=data['name']).first()
        if existing:
            return jsonify({
                'success': False,
                'error': '意图已存在'
            }), 400
        
        intent = Intent.create_from_dict(data)
        db.session.add(intent)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'data': intent.to_dict(),
            'message': '意图创建成功'
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@training_bp.route('/intents/<intent_id>', methods=['PUT'])
def update_intent(intent_id):
    """更新意图"""
    try:
        data = request.get_json()
        intent = Intent.query.filter_by(id=intent_id).first()
        
        if not intent:
            return jsonify({
                'success': False,
                'error': '意图不存在'
            }), 404
        
        if 'name' in data:
            intent.name = data['name']
        if 'description' in data:
            intent.description = data['description']
        if 'examples' in data:
            intent.examples = data['examples']
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'data': intent.to_dict(),
            'message': '意图更新成功'
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@training_bp.route('/intents/<intent_id>', methods=['DELETE'])
def delete_intent(intent_id):
    """删除意图"""
    try:
        intent = Intent.query.filter_by(id=intent_id).first()
        
        if not intent:
            return jsonify({
                'success': False,
                'error': '意图不存在'
            }), 404
        
        # 检查是否有关联的训练数据
        training_data_count = TrainingData.query.filter_by(intent=intent.name).count()
        if training_data_count > 0:
            return jsonify({
                'success': False,
                'error': f'无法删除意图，还有 {training_data_count} 条关联的训练数据'
            }), 400
        
        db.session.delete(intent)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': '意图删除成功'
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@training_bp.route('/entities', methods=['GET'])
def get_entities():
    """获取实体列表"""
    try:
        entities = Entity.query.all()
        return jsonify({
            'success': True,
            'data': [entity.to_dict() for entity in entities]
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@training_bp.route('/entities', methods=['POST'])
def create_entity():
    """创建实体"""
    try:
        data = request.get_json()
        
        if not data or 'name' not in data:
            return jsonify({
                'success': False,
                'error': '缺少必需字段：name'
            }), 400
        
        # 检查是否已存在
        existing = Entity.query.filter_by(name=data['name']).first()
        if existing:
            return jsonify({
                'success': False,
                'error': '实体已存在'
            }), 400
        
        entity = Entity.create_from_dict(data)
        db.session.add(entity)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'data': entity.to_dict(),
            'message': '实体创建成功'
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@training_bp.route('/entities/<entity_id>', methods=['PUT'])
def update_entity(entity_id):
    """更新实体"""
    try:
        data = request.get_json()
        entity = Entity.query.filter_by(id=entity_id).first()
        
        if not entity:
            return jsonify({
                'success': False,
                'error': '实体不存在'
            }), 404
        
        if 'name' in data:
            entity.name = data['name']
        if 'entity_type' in data:
            entity.entity_type = data['entity_type']
        if 'values' in data:
            entity.values = data['values']
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'data': entity.to_dict(),
            'message': '实体更新成功'
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@training_bp.route('/entities/<entity_id>', methods=['DELETE'])
def delete_entity(entity_id):
    """删除实体"""
    try:
        entity = Entity.query.filter_by(id=entity_id).first()
        
        if not entity:
            return jsonify({
                'success': False,
                'error': '实体不存在'
            }), 404
        
        db.session.delete(entity)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': '实体删除成功'
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@training_bp.route('/statistics', methods=['GET'])
def get_statistics():
    """获取训练数据统计信息"""
    try:
        result = training_service.get_training_statistics()
        return jsonify(result)
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@training_bp.route('/validate', methods=['GET'])
def validate_training_data():
    """验证训练数据"""
    try:
        result = training_service.validate_training_data()
        return jsonify(result)
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

