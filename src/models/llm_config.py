from datetime import datetime
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy import text
from . import db

class LLMConfig(db.Model):
    """大模型配置模型"""
    __tablename__ = 'llm_configs'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(__import__("uuid").uuid4()))
    provider = db.Column(db.String(50), nullable=False)  # openai, deepseek, qwen等
    model_name = db.Column(db.String(100), nullable=False)
    api_key = db.Column(db.String(255))
    base_url = db.Column(db.String(255))
    is_active = db.Column(db.Boolean, default=False)
    priority = db.Column(db.Integer, default=0)  # 优先级，数字越大优先级越高
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f'<LLMConfig {self.provider}:{self.model_name}>'
    
    def to_dict(self):
        """转换为字典"""
        return {
            'id': str(self.id),
            'provider': self.provider,
            'model_name': self.model_name,
            'api_key': self.api_key[:10] + '...' if self.api_key else None,  # 隐藏API密钥
            'base_url': self.base_url,
            'is_active': self.is_active,
            'priority': self.priority,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
    
    def to_dict_full(self):
        """转换为完整字典（包含API密钥）"""
        data = self.to_dict()
        data['api_key'] = self.api_key
        return data
    
    @classmethod
    def create_from_dict(cls, data):
        """从字典创建大模型配置"""
        config = cls(
            provider=data['provider'],
            model_name=data['model_name'],
            api_key=data.get('api_key'),
            base_url=data.get('base_url'),
            is_active=data.get('is_active', False),
            priority=data.get('priority', 0)
        )
        return config

