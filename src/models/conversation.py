from datetime import datetime
from sqlalchemy import JSON
from sqlalchemy import text
from . import db

class Conversation(db.Model):
    """对话历史模型"""
    __tablename__ = 'conversations'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(__import__("uuid").uuid4()))
    session_id = db.Column(db.String(100), nullable=False, index=True)
    user_message = db.Column(db.Text, nullable=False)
    bot_response = db.Column(db.Text)
    intent = db.Column(db.String(100))
    confidence = db.Column(db.Float)
    entities = db.Column(JSON)
    model_used = db.Column(db.String(50))  # rasa, openai, deepseek等
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    
    def __repr__(self):
        return f'<Conversation {self.session_id}>'
    
    def to_dict(self):
        """转换为字典"""
        return {
            'id': str(self.id),
            'session_id': self.session_id,
            'user_message': self.user_message,
            'bot_response': self.bot_response,
            'intent': self.intent,
            'confidence': self.confidence,
            'entities': self.entities or [],
            'model_used': self.model_used,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
    
    @classmethod
    def create_from_dict(cls, data):
        """从字典创建对话记录"""
        conversation = cls(
            session_id=data['session_id'],
            user_message=data['user_message'],
            bot_response=data.get('bot_response'),
            intent=data.get('intent'),
            confidence=data.get('confidence'),
            entities=data.get('entities', []),
            model_used=data.get('model_used')
        )
        return conversation

