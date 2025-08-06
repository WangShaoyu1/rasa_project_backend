from datetime import datetime
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy import text, JSON
from .database import db

class TrainingData(db.Model):
    """训练数据模型"""
    __tablename__ = 'training_data'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(__import__('uuid').uuid4()))
    text = db.Column(db.Text, nullable=False)
    intent = db.Column(db.String(100), nullable=False, index=True)
    entities = db.Column(JSON)  # 存储实体标注信息
    extra_metadata = db.Column(JSON)  # 存储额外元数据
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f'<TrainingData {self.text[:50]}...>'
    
    def to_dict(self):
        """转换为字典"""
        return {
            'id': self.id,
            'text': self.text,
            'intent': self.intent,
            'entities': self.entities or [],
            'metadata': self.extra_metadata or {},
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
    
    def to_rasa_format(self):
        """转换为RASA训练格式"""
        return {
            'text': self.text,
            'intent': self.intent,
            'entities': self.entities or []
        }
    
    @classmethod
    def create_from_dict(cls, data):
        """从字典创建训练数据"""
        training_data = cls(
            text=data['text'],
            intent=data['intent'],
            entities=data.get('entities', []),
            extra_metadata=data.get('metadata', {})
        )
        return training_data
    
    @classmethod
    def create_from_rasa_format(cls, data):
        """从RASA格式创建训练数据"""
        return cls.create_from_dict(data)

