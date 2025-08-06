import json
import csv
import yaml
from typing import Dict, List, Optional, Any
from datetime import datetime
from src.models import db, TrainingData, Intent, Entity, Story

class TrainingService:
    """训练数据管理服务"""
    
    def __init__(self):
        pass
    
    def import_training_data_from_json(self, data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """从JSON数据导入训练数据"""
        try:
            success_count = 0
            error_count = 0
            errors = []
            
            for item in data:
                try:
                    # 验证必需字段
                    if 'text' not in item or 'intent' not in item:
                        error_count += 1
                        errors.append(f"缺少必需字段: {item}")
                        continue
                    
                    # 检查是否已存在
                    existing = TrainingData.query.filter_by(
                        text=item['text'],
                        intent=item['intent']
                    ).first()
                    
                    if existing:
                        # 更新现有数据
                        existing.entities = item.get('entities', [])
                        existing.metadata = item.get('metadata', {})
                        existing.updated_at = datetime.utcnow()
                    else:
                        # 创建新数据
                        training_data = TrainingData.create_from_dict(item)
                        db.session.add(training_data)
                    
                    success_count += 1
                    
                except Exception as e:
                    error_count += 1
                    errors.append(f"处理数据失败: {item.get('text', 'unknown')} - {str(e)}")
            
            db.session.commit()
            
            return {
                'success': True,
                'success_count': success_count,
                'error_count': error_count,
                'errors': errors,
                'message': f'成功导入 {success_count} 条数据，失败 {error_count} 条'
            }
            
        except Exception as e:
            db.session.rollback()
            return {
                'success': False,
                'error': str(e),
                'message': f'导入训练数据失败: {str(e)}'
            }
    
    def import_training_data_from_csv(self, csv_content: str) -> Dict[str, Any]:
        """从CSV内容导入训练数据"""
        try:
            lines = csv_content.strip().split('\n')
            reader = csv.DictReader(lines)
            
            data = []
            for row in reader:
                # 处理实体字段
                entities = []
                if 'entities' in row and row['entities']:
                    try:
                        entities = json.loads(row['entities'])
                    except json.JSONDecodeError:
                        entities = []
                
                data.append({
                    'text': row.get('text', ''),
                    'intent': row.get('intent', ''),
                    'entities': entities,
                    'metadata': {}
                })
            
            return self.import_training_data_from_json(data)
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'message': f'解析CSV数据失败: {str(e)}'
            }
    
    def import_intents_from_json(self, data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """从JSON数据导入意图"""
        try:
            success_count = 0
            error_count = 0
            errors = []
            
            for item in data:
                try:
                    if 'name' not in item:
                        error_count += 1
                        errors.append(f"缺少意图名称: {item}")
                        continue
                    
                    # 检查是否已存在
                    existing = Intent.query.filter_by(name=item['name']).first()
                    
                    if existing:
                        # 更新现有意图
                        existing.description = item.get('description', existing.description)
                        existing.examples = item.get('examples', existing.examples)
                        existing.updated_at = datetime.utcnow()
                    else:
                        # 创建新意图
                        intent = Intent.create_from_dict(item)
                        db.session.add(intent)
                    
                    success_count += 1
                    
                except Exception as e:
                    error_count += 1
                    errors.append(f"处理意图失败: {item.get('name', 'unknown')} - {str(e)}")
            
            db.session.commit()
            
            return {
                'success': True,
                'success_count': success_count,
                'error_count': error_count,
                'errors': errors,
                'message': f'成功导入 {success_count} 个意图，失败 {error_count} 个'
            }
            
        except Exception as e:
            db.session.rollback()
            return {
                'success': False,
                'error': str(e),
                'message': f'导入意图失败: {str(e)}'
            }
    
    def import_entities_from_json(self, data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """从JSON数据导入实体"""
        try:
            success_count = 0
            error_count = 0
            errors = []
            
            for item in data:
                try:
                    if 'name' not in item:
                        error_count += 1
                        errors.append(f"缺少实体名称: {item}")
                        continue
                    
                    # 检查是否已存在
                    existing = Entity.query.filter_by(name=item['name']).first()
                    
                    if existing:
                        # 更新现有实体
                        existing.entity_type = item.get('entity_type', existing.entity_type)
                        existing.values = item.get('values', existing.values)
                        existing.updated_at = datetime.utcnow()
                    else:
                        # 创建新实体
                        entity = Entity.create_from_dict(item)
                        db.session.add(entity)
                    
                    success_count += 1
                    
                except Exception as e:
                    error_count += 1
                    errors.append(f"处理实体失败: {item.get('name', 'unknown')} - {str(e)}")
            
            db.session.commit()
            
            return {
                'success': True,
                'success_count': success_count,
                'error_count': error_count,
                'errors': errors,
                'message': f'成功导入 {success_count} 个实体，失败 {error_count} 个'
            }
            
        except Exception as e:
            db.session.rollback()
            return {
                'success': False,
                'error': str(e),
                'message': f'导入实体失败: {str(e)}'
            }
    
    def export_training_data_to_json(self) -> Dict[str, Any]:
        """导出训练数据为JSON格式"""
        try:
            training_data = TrainingData.query.all()
            
            data = []
            for item in training_data:
                data.append(item.to_rasa_format())
            
            return {
                'success': True,
                'data': data,
                'count': len(data)
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'message': f'导出训练数据失败: {str(e)}'
            }
    
    def export_intents_to_json(self) -> Dict[str, Any]:
        """导出意图为JSON格式"""
        try:
            intents = Intent.query.all()
            
            data = []
            for intent in intents:
                data.append(intent.to_dict())
            
            return {
                'success': True,
                'data': data,
                'count': len(data)
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'message': f'导出意图失败: {str(e)}'
            }
    
    def export_entities_to_json(self) -> Dict[str, Any]:
        """导出实体为JSON格式"""
        try:
            entities = Entity.query.all()
            
            data = []
            for entity in entities:
                data.append(entity.to_dict())
            
            return {
                'success': True,
                'data': data,
                'count': len(data)
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'message': f'导出实体失败: {str(e)}'
            }
    
    def get_training_statistics(self) -> Dict[str, Any]:
        """获取训练数据统计信息"""
        try:
            # 统计训练数据
            total_training_data = TrainingData.query.count()
            
            # 按意图统计
            intent_stats = db.session.query(
                TrainingData.intent,
                db.func.count(TrainingData.id).label('count')
            ).group_by(TrainingData.intent).all()
            
            intent_distribution = {stat.intent: stat.count for stat in intent_stats}
            
            # 统计意图和实体数量
            total_intents = Intent.query.count()
            total_entities = Entity.query.count()
            total_stories = Story.query.count()
            
            return {
                'success': True,
                'statistics': {
                    'total_training_data': total_training_data,
                    'total_intents': total_intents,
                    'total_entities': total_entities,
                    'total_stories': total_stories,
                    'intent_distribution': intent_distribution
                }
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'message': f'获取统计信息失败: {str(e)}'
            }
    
    def validate_training_data(self) -> Dict[str, Any]:
        """验证训练数据的完整性"""
        try:
            issues = []
            
            # 检查是否有训练数据
            training_data_count = TrainingData.query.count()
            if training_data_count == 0:
                issues.append("没有训练数据")
            
            # 检查是否有意图定义
            intent_count = Intent.query.count()
            if intent_count == 0:
                issues.append("没有定义意图")
            
            # 检查训练数据中的意图是否都有定义
            defined_intents = set(intent.name for intent in Intent.query.all())
            used_intents = set(td.intent for td in TrainingData.query.all())
            
            undefined_intents = used_intents - defined_intents
            if undefined_intents:
                issues.append(f"以下意图在训练数据中使用但未定义: {list(undefined_intents)}")
            
            unused_intents = defined_intents - used_intents
            if unused_intents:
                issues.append(f"以下意图已定义但没有训练数据: {list(unused_intents)}")
            
            # 检查每个意图的训练数据数量
            for intent_name in defined_intents:
                count = TrainingData.query.filter_by(intent=intent_name).count()
                if count < 5:
                    issues.append(f"意图 '{intent_name}' 的训练数据不足（少于5条）")
            
            return {
                'success': True,
                'is_valid': len(issues) == 0,
                'issues': issues,
                'training_data_count': training_data_count,
                'intent_count': intent_count
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'message': f'验证训练数据失败: {str(e)}'
            }
    
    def initialize_default_training_data(self):
        """初始化默认训练数据"""
        try:
            # 默认意图
            default_intents = [
                {
                    'name': 'greet',
                    'description': '问候意图',
                    'examples': ['你好', '早上好', '晚上好', 'hi', 'hello', '嗨']
                },
                {
                    'name': 'goodbye',
                    'description': '告别意图',
                    'examples': ['再见', '拜拜', '晚安', 'bye', 'goodbye']
                },
                {
                    'name': 'control_light',
                    'description': '灯光控制',
                    'examples': ['打开客厅灯', '关闭卧室灯', '调亮一点', '把灯调到50%', '开灯', '关灯']
                },
                {
                    'name': 'control_air_conditioner',
                    'description': '空调控制',
                    'examples': ['打开空调', '关闭空调', '调到26度', '空调太冷了', '开空调', '关空调']
                },
                {
                    'name': 'control_curtain',
                    'description': '窗帘控制',
                    'examples': ['打开窗帘', '关闭窗帘', '窗帘开一半', '拉开窗帘', '拉上窗帘']
                }
            ]
            
            # 默认实体
            default_entities = [
                {
                    'name': 'location',
                    'entity_type': 'text',
                    'values': ['客厅', '卧室', '厨房', '卫生间', '书房', '阳台']
                },
                {
                    'name': 'device',
                    'entity_type': 'text',
                    'values': ['灯', '空调', '窗帘', '电视', '音响', '净化器']
                },
                {
                    'name': 'brightness',
                    'entity_type': 'text',
                    'values': ['亮一点', '暗一点', '最亮', '最暗', '50%', '80%']
                },
                {
                    'name': 'temperature',
                    'entity_type': 'text',
                    'values': ['26度', '28度', '低一点', '高一点', '最低', '最高']
                }
            ]
            
            # 默认训练数据
            default_training_data = [
                {'text': '你好', 'intent': 'greet'},
                {'text': '早上好', 'intent': 'greet'},
                {'text': '再见', 'intent': 'goodbye'},
                {'text': '拜拜', 'intent': 'goodbye'},
                {'text': '打开客厅灯', 'intent': 'control_light', 'entities': [
                    {'entity': 'location', 'value': '客厅', 'start': 2, 'end': 4},
                    {'entity': 'device', 'value': '灯', 'start': 4, 'end': 5}
                ]},
                {'text': '关闭卧室灯', 'intent': 'control_light', 'entities': [
                    {'entity': 'location', 'value': '卧室', 'start': 2, 'end': 4},
                    {'entity': 'device', 'value': '灯', 'start': 4, 'end': 5}
                ]},
                {'text': '打开空调', 'intent': 'control_air_conditioner', 'entities': [
                    {'entity': 'device', 'value': '空调', 'start': 2, 'end': 4}
                ]},
                {'text': '调到26度', 'intent': 'control_air_conditioner', 'entities': [
                    {'entity': 'temperature', 'value': '26度', 'start': 2, 'end': 5}
                ]},
                {'text': '打开窗帘', 'intent': 'control_curtain', 'entities': [
                    {'entity': 'device', 'value': '窗帘', 'start': 2, 'end': 4}
                ]}
            ]
            
            # 导入数据
            self.import_intents_from_json(default_intents)
            self.import_entities_from_json(default_entities)
            self.import_training_data_from_json(default_training_data)
            
            return True
            
        except Exception as e:
            print(f"初始化默认训练数据失败: {e}")
            return False

