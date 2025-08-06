import os
import json
import yaml
import hashlib
import asyncio
from datetime import datetime
from typing import Dict, List, Optional, Any
import requests
from rasa.core.agent import Agent
from rasa.model import get_model_metadata
from rasa.train import train_async
from rasa.core.tracker_store import InMemoryTrackerStore
from src.models import db, TrainingData, Intent, Entity, Story, Model
from src.config import Config

class RasaService:
    """RASA集成服务"""
    
    def __init__(self):
        self.config = Config()
        self.agent = None
        self.model_path = None
        self.confidence_threshold = self.config.RASA_CONFIDENCE_THRESHOLD
        
    async def load_model(self, model_path: str = None) -> bool:
        """加载RASA模型"""
        try:
            if model_path is None:
                # 查找最新的模型
                model_record = Model.query.filter_by(status='ready').order_by(Model.created_at.desc()).first()
                if model_record and model_record.model_path:
                    model_path = model_record.model_path
                else:
                    return False
            
            if os.path.exists(model_path):
                self.agent = Agent.load(model_path)
                self.model_path = model_path
                return True
            return False
        except Exception as e:
            print(f"加载模型失败: {e}")
            return False
    
    async def predict_intent(self, text: str, session_id: str = "default") -> Dict[str, Any]:
        """预测意图"""
        try:
            if not self.agent:
                return {
                    'intent': None,
                    'confidence': 0.0,
                    'entities': [],
                    'error': '模型未加载'
                }
            
            # 使用RASA进行意图识别
            result = await self.agent.parse_message(text)
            
            intent_name = result.get('intent', {}).get('name')
            confidence = result.get('intent', {}).get('confidence', 0.0)
            entities = result.get('entities', [])
            
            return {
                'intent': intent_name,
                'confidence': confidence,
                'entities': entities,
                'text': text,
                'session_id': session_id
            }
        except Exception as e:
            return {
                'intent': None,
                'confidence': 0.0,
                'entities': [],
                'error': str(e)
            }
    
    async def process_message(self, text: str, session_id: str = "default") -> Dict[str, Any]:
        """处理完整对话消息"""
        try:
            if not self.agent:
                return {
                    'response': '系统未就绪，请稍后再试',
                    'intent': None,
                    'confidence': 0.0,
                    'entities': []
                }
            
            # 处理消息并获取响应
            response = await self.agent.handle_text(text, sender_id=session_id)
            
            # 解析结果
            intent_result = await self.predict_intent(text, session_id)
            
            bot_response = response[0]['text'] if response else "抱歉，我没有理解您的意思"
            
            return {
                'response': bot_response,
                'intent': intent_result.get('intent'),
                'confidence': intent_result.get('confidence'),
                'entities': intent_result.get('entities', []),
                'session_id': session_id
            }
        except Exception as e:
            return {
                'response': f'处理消息时出错: {str(e)}',
                'intent': None,
                'confidence': 0.0,
                'entities': []
            }
    
    def generate_training_data(self) -> Dict[str, Any]:
        """生成RASA训练数据"""
        try:
            # 获取所有训练数据
            training_data = TrainingData.query.all()
            intents = Intent.query.all()
            entities = Entity.query.all()
            
            # 构建NLU数据
            nlu_data = {
                'version': '3.1',
                'nlu': []
            }
            
            # 添加意图和示例
            for intent in intents:
                intent_examples = [td for td in training_data if td.intent == intent.name]
                if intent_examples:
                    examples = []
                    for example in intent_examples:
                        example_text = example.text
                        if example.entities:
                            # 处理实体标注
                            for entity in example.entities:
                                start = entity.get('start', 0)
                                end = entity.get('end', len(example_text))
                                entity_name = entity.get('entity', '')
                                value = entity.get('value', '')
                                # 格式化实体标注
                                example_text = example_text[:start] + f"[{value}]({entity_name})" + example_text[end:]
                        examples.append(example_text)
                    
                    nlu_data['nlu'].append({
                        'intent': intent.name,
                        'examples': examples
                    })
            
            # 添加实体定义
            if entities:
                lookup_tables = []
                for entity in entities:
                    if entity.values:
                        lookup_tables.append({
                            'lookup': entity.name,
                            'examples': entity.values
                        })
                if lookup_tables:
                    nlu_data['nlu'].extend(lookup_tables)
            
            return nlu_data
        except Exception as e:
            raise Exception(f"生成训练数据失败: {str(e)}")
    
    def generate_domain_data(self) -> Dict[str, Any]:
        """生成RASA Domain数据"""
        try:
            intents = Intent.query.all()
            entities = Entity.query.all()
            
            domain_data = {
                'version': '3.1',
                'intents': [intent.name for intent in intents],
                'entities': [entity.name for entity in entities],
                'responses': {
                    'utter_greet': [
                        {'text': '您好！我是智能家居助手，有什么可以帮您的吗？'}
                    ],
                    'utter_goodbye': [
                        {'text': '再见！祝您生活愉快！'}
                    ],
                    'utter_default': [
                        {'text': '抱歉，我没有理解您的意思，请重新描述一下。'}
                    ]
                },
                'actions': [
                    'action_control_device',
                    'action_query_device_status',
                    'action_default_fallback'
                ],
                'session_config': {
                    'session_expiration_time': 60,
                    'carry_over_slots_to_new_session': True
                }
            }
            
            return domain_data
        except Exception as e:
            raise Exception(f"生成Domain数据失败: {str(e)}")
    
    def generate_stories_data(self) -> Dict[str, Any]:
        """生成RASA Stories数据"""
        try:
            stories = Story.query.all()
            
            stories_data = {
                'version': '3.1',
                'stories': []
            }
            
            for story in stories:
                try:
                    # 解析YAML格式的故事内容
                    story_content = yaml.safe_load(story.story_content)
                    if isinstance(story_content, dict):
                        stories_data['stories'].append(story_content)
                except yaml.YAMLError:
                    # 如果不是有效的YAML，跳过
                    continue
            
            # 添加默认故事
            if not stories_data['stories']:
                stories_data['stories'] = [
                    {
                        'story': 'greet story',
                        'steps': [
                            {'intent': 'greet'},
                            {'action': 'utter_greet'}
                        ]
                    },
                    {
                        'story': 'goodbye story', 
                        'steps': [
                            {'intent': 'goodbye'},
                            {'action': 'utter_goodbye'}
                        ]
                    }
                ]
            
            return stories_data
        except Exception as e:
            raise Exception(f"生成Stories数据失败: {str(e)}")
    
    def generate_config_data(self) -> Dict[str, Any]:
        """生成RASA配置数据"""
        return {
            'version': '3.1',
            'assistant_id': 'smart_home_assistant',
            'language': 'zh',
            'pipeline': [
                {'name': 'JiebaTokenizer'},
                {'name': 'RegexFeaturizer'},
                {'name': 'LexicalSyntacticFeaturizer'},
                {'name': 'CountVectorsFeaturizer'},
                {'name': 'CountVectorsFeaturizer',
                 'analyzer': 'char_wb',
                 'min_ngram': 1,
                 'max_ngram': 4},
                {'name': 'DIETClassifier',
                 'epochs': 100,
                 'constrain_similarities': True},
                {'name': 'EntitySynonymMapper'},
                {'name': 'ResponseSelector',
                 'epochs': 100,
                 'constrain_similarities': True},
                {'name': 'FallbackClassifier',
                 'threshold': 0.3,
                 'ambiguity_threshold': 0.1}
            ],
            'policies': [
                {'name': 'MemoizationPolicy'},
                {'name': 'RulePolicy'},
                {'name': 'UnexpecTEDIntentPolicy',
                 'max_history': 5,
                 'epochs': 100},
                {'name': 'TEDPolicy',
                 'max_history': 5,
                 'epochs': 100,
                 'constrain_similarities': True}
            ]
        }
    
    async def train_model(self, model_name: str = None) -> Dict[str, Any]:
        """训练RASA模型"""
        try:
            if model_name is None:
                model_name = f"model_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            
            # 创建训练目录
            training_dir = os.path.join(self.config.RASA_TRAINING_DATA_PATH, model_name)
            os.makedirs(training_dir, exist_ok=True)
            
            # 生成训练文件
            nlu_data = self.generate_training_data()
            domain_data = self.generate_domain_data()
            stories_data = self.generate_stories_data()
            config_data = self.generate_config_data()
            
            # 保存训练文件
            with open(os.path.join(training_dir, 'nlu.yml'), 'w', encoding='utf-8') as f:
                yaml.dump(nlu_data, f, allow_unicode=True, default_flow_style=False)
            
            with open(os.path.join(training_dir, 'domain.yml'), 'w', encoding='utf-8') as f:
                yaml.dump(domain_data, f, allow_unicode=True, default_flow_style=False)
            
            with open(os.path.join(training_dir, 'stories.yml'), 'w', encoding='utf-8') as f:
                yaml.dump(stories_data, f, allow_unicode=True, default_flow_style=False)
            
            with open(os.path.join(training_dir, 'config.yml'), 'w', encoding='utf-8') as f:
                yaml.dump(config_data, f, allow_unicode=True, default_flow_style=False)
            
            # 计算训练数据哈希
            training_data_str = json.dumps(nlu_data, sort_keys=True)
            data_hash = hashlib.md5(training_data_str.encode()).hexdigest()
            
            # 创建模型记录
            model_record = Model(
                name=model_name,
                version="1.0",
                training_data_hash=data_hash,
                status='training'
            )
            db.session.add(model_record)
            db.session.commit()
            
            # 开始训练
            model_path = await train_async(
                domain=os.path.join(training_dir, 'domain.yml'),
                config=os.path.join(training_dir, 'config.yml'),
                training_files=[
                    os.path.join(training_dir, 'nlu.yml'),
                    os.path.join(training_dir, 'stories.yml')
                ],
                output=self.config.RASA_MODEL_PATH
            )
            
            # 更新模型记录
            model_record.model_path = model_path
            model_record.status = 'ready'
            db.session.commit()
            
            return {
                'success': True,
                'model_id': str(model_record.id),
                'model_path': model_path,
                'message': f'模型 {model_name} 训练完成'
            }
            
        except Exception as e:
            # 更新模型状态为失败
            if 'model_record' in locals():
                model_record.status = 'failed'
                db.session.commit()
            
            return {
                'success': False,
                'error': str(e),
                'message': f'模型训练失败: {str(e)}'
            }
    
    async def test_model(self, test_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """测试模型准确率"""
        try:
            if not self.agent:
                return {
                    'success': False,
                    'error': '模型未加载'
                }
            
            total_tests = len(test_data)
            correct_predictions = 0
            results = []
            
            for test_case in test_data:
                text = test_case['text']
                expected_intent = test_case['intent']
                
                prediction = await self.predict_intent(text)
                predicted_intent = prediction.get('intent')
                confidence = prediction.get('confidence', 0.0)
                
                is_correct = predicted_intent == expected_intent
                if is_correct:
                    correct_predictions += 1
                
                results.append({
                    'text': text,
                    'expected_intent': expected_intent,
                    'predicted_intent': predicted_intent,
                    'confidence': confidence,
                    'correct': is_correct
                })
            
            accuracy = correct_predictions / total_tests if total_tests > 0 else 0.0
            
            return {
                'success': True,
                'accuracy': accuracy,
                'total_tests': total_tests,
                'correct_predictions': correct_predictions,
                'results': results
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }

