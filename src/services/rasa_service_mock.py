"""
RASA服务模拟版本 - 用于开发和测试
在没有安装RASA的情况下提供基本功能
"""
import os
import json
import yaml
import uuid
from datetime import datetime
from typing import Dict, List, Any, Optional

class MockRasaService:
    """RASA服务模拟类"""
    
    def __init__(self):
        self.models_dir = "data/models"
        self.training_data_dir = "data/training"
        self.config_dir = "data/config"
        self.current_model = None
        self.model_ready = False
        self.confidence_threshold = 0.7
        
        # 确保目录存在
        os.makedirs(self.models_dir, exist_ok=True)
        os.makedirs(self.training_data_dir, exist_ok=True)
        os.makedirs(self.config_dir, exist_ok=True)
    
    def load_model(self, model_path: str) -> bool:
        """加载模型"""
        try:
            self.current_model = model_path
            self.model_ready = True
            return True
        except Exception as e:
            print(f"加载模型失败: {e}")
            return False
    
    def predict_intent(self, text: str) -> Dict[str, Any]:
        """意图预测"""
        # 模拟意图识别
        mock_intents = {
            "你好": {"intent": "greet", "confidence": 0.95},
            "再见": {"intent": "goodbye", "confidence": 0.92},
            "打开灯": {"intent": "control_light", "confidence": 0.88},
            "关闭灯": {"intent": "control_light", "confidence": 0.85},
            "打开空调": {"intent": "control_air_conditioner", "confidence": 0.90},
            "关闭空调": {"intent": "control_air_conditioner", "confidence": 0.87},
            "打开窗帘": {"intent": "control_curtain", "confidence": 0.83},
            "关闭窗帘": {"intent": "control_curtain", "confidence": 0.81}
        }
        
        # 简单的关键词匹配
        best_match = {"intent": "unknown", "confidence": 0.3}
        for keyword, result in mock_intents.items():
            if keyword in text:
                best_match = result
                break
        
        # 模拟实体提取
        entities = []
        if "灯" in text:
            entities.append({"entity": "device", "value": "灯", "start": text.find("灯"), "end": text.find("灯") + 1})
        if "空调" in text:
            entities.append({"entity": "device", "value": "空调", "start": text.find("空调"), "end": text.find("空调") + 2})
        if "窗帘" in text:
            entities.append({"entity": "device", "value": "窗帘", "start": text.find("窗帘"), "end": text.find("窗帘") + 2})
        
        if "客厅" in text:
            entities.append({"entity": "location", "value": "客厅", "start": text.find("客厅"), "end": text.find("客厅") + 2})
        if "卧室" in text:
            entities.append({"entity": "location", "value": "卧室", "start": text.find("卧室"), "end": text.find("卧室") + 2})
        
        return {
            "text": text,
            "intent": {
                "name": best_match["intent"],
                "confidence": best_match["confidence"]
            },
            "entities": entities,
            "intent_ranking": [
                {"name": best_match["intent"], "confidence": best_match["confidence"]},
                {"name": "unknown", "confidence": 1 - best_match["confidence"]}
            ]
        }
    
    def process_message(self, text: str, session_id: str = None) -> Dict[str, Any]:
        """处理消息"""
        prediction = self.predict_intent(text)
        
        # 模拟对话响应
        responses = {
            "greet": "你好！我是智能家居助手，有什么可以帮助您的吗？",
            "goodbye": "再见！祝您生活愉快！",
            "control_light": "好的，我来帮您控制灯光。",
            "control_air_conditioner": "好的，我来帮您控制空调。",
            "control_curtain": "好的，我来帮您控制窗帘。",
            "unknown": "抱歉，我没有理解您的意思，请换个说法试试。"
        }
        
        intent_name = prediction["intent"]["name"]
        response_text = responses.get(intent_name, responses["unknown"])
        
        return {
            "text": text,
            "intent": prediction["intent"],
            "entities": prediction["entities"],
            "response": response_text,
            "session_id": session_id or str(uuid.uuid4())
        }
    
    def train_model(self, model_name: str, training_data: List[Dict]) -> Dict[str, Any]:
        """训练模型"""
        try:
            # 模拟训练过程
            model_id = str(uuid.uuid4())
            model_path = os.path.join(self.models_dir, f"{model_name}_{model_id}.tar.gz")
            
            # 创建模拟模型文件
            with open(model_path, 'w') as f:
                json.dump({
                    "model_name": model_name,
                    "model_id": model_id,
                    "training_data_count": len(training_data),
                    "created_at": datetime.utcnow().isoformat()
                }, f)
            
            return {
                "success": True,
                "model_id": model_id,
                "model_path": model_path,
                "model_name": model_name,
                "training_data_count": len(training_data)
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def get_models(self) -> List[Dict[str, Any]]:
        """获取模型列表"""
        models = []
        if os.path.exists(self.models_dir):
            for filename in os.listdir(self.models_dir):
                if filename.endswith('.tar.gz'):
                    model_path = os.path.join(self.models_dir, filename)
                    try:
                        with open(model_path, 'r') as f:
                            model_info = json.load(f)
                        
                        models.append({
                            "id": model_info.get("model_id", filename),
                            "name": model_info.get("model_name", filename),
                            "path": model_path,
                            "status": "ready",
                            "created_at": model_info.get("created_at", datetime.utcnow().isoformat()),
                            "file_size": os.path.getsize(model_path)
                        })
                    except:
                        # 如果文件格式不正确，创建基本信息
                        models.append({
                            "id": filename,
                            "name": filename,
                            "path": model_path,
                            "status": "ready",
                            "created_at": datetime.utcnow().isoformat(),
                            "file_size": os.path.getsize(model_path)
                        })
        
        return models
    
    def test_model(self, test_data: List[Dict]) -> Dict[str, Any]:
        """测试模型"""
        if not self.model_ready:
            return {"error": "模型未加载"}
        
        correct_predictions = 0
        total_predictions = len(test_data)
        results = []
        
        for item in test_data:
            prediction = self.predict_intent(item["text"])
            predicted_intent = prediction["intent"]["name"]
            actual_intent = item["intent"]
            
            is_correct = predicted_intent == actual_intent
            if is_correct:
                correct_predictions += 1
            
            results.append({
                "text": item["text"],
                "actual_intent": actual_intent,
                "predicted_intent": predicted_intent,
                "confidence": prediction["intent"]["confidence"],
                "correct": is_correct
            })
        
        accuracy = correct_predictions / total_predictions if total_predictions > 0 else 0
        
        return {
            "accuracy": accuracy,
            "total_tests": total_predictions,
            "correct_predictions": correct_predictions,
            "results": results
        }
    
    def get_status(self) -> Dict[str, Any]:
        """获取RASA状态"""
        return {
            "model_ready": self.model_ready,
            "model_loaded": self.current_model is not None,
            "model_path": self.current_model,
            "confidence_threshold": self.confidence_threshold,
            "models_count": len(self.get_models())
        }
    
    def generate_nlu_data(self, training_data: List[Dict]) -> str:
        """生成NLU训练数据"""
        nlu_data = {
            "version": "3.1",
            "nlu": []
        }
        
        # 按意图分组
        intents_data = {}
        for item in training_data:
            intent = item["intent"]
            if intent not in intents_data:
                intents_data[intent] = []
            intents_data[intent].append(item["text"])
        
        # 生成训练数据
        for intent, examples in intents_data.items():
            nlu_data["nlu"].append({
                "intent": intent,
                "examples": "\n".join([f"- {example}" for example in examples])
            })
        
        return yaml.dump(nlu_data, default_flow_style=False, allow_unicode=True)
    
    def generate_domain(self, intents: List[str], entities: List[str]) -> str:
        """生成Domain文件"""
        domain = {
            "version": "3.1",
            "intents": intents,
            "entities": entities,
            "responses": {
                f"utter_{intent}": [{"text": f"处理{intent}意图"}] for intent in intents
            },
            "actions": [f"action_{intent}" for intent in intents]
        }
        
        return yaml.dump(domain, default_flow_style=False, allow_unicode=True)
    
    def generate_config(self) -> str:
        """生成配置文件"""
        config = {
            "version": "3.1",
            "assistant_id": "smart_home_assistant",
            "language": "zh",
            "pipeline": [
                {"name": "JiebaTokenizer"},
                {"name": "RegexFeaturizer"},
                {"name": "LexicalSyntacticFeaturizer"},
                {"name": "CountVectorsFeaturizer"},
                {"name": "CountVectorsFeaturizer", "analyzer": "char_wb", "min_ngram": 1, "max_ngram": 4},
                {"name": "DIETClassifier", "epochs": 100},
                {"name": "EntitySynonymMapper"},
                {"name": "ResponseSelector", "epochs": 100}
            ],
            "policies": [
                {"name": "MemoizationPolicy"},
                {"name": "TEDPolicy", "max_history": 5, "epochs": 100},
                {"name": "RulePolicy"}
            ]
        }
        
        return yaml.dump(config, default_flow_style=False, allow_unicode=True)
    
    def generate_stories(self, intents: List[str]) -> str:
        """生成Stories文件"""
        stories = {
            "version": "3.1",
            "stories": []
        }
        
        for intent in intents:
            stories["stories"].append({
                "story": f"{intent}_story",
                "steps": [
                    {"intent": intent},
                    {"action": f"utter_{intent}"}
                ]
            })
        
        return yaml.dump(stories, default_flow_style=False, allow_unicode=True)

# 创建全局实例
rasa_service = MockRasaService()

