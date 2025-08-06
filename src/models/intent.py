from datetime import datetime
from sqlalchemy import JSON
from sqlalchemy import text
from . import db

class Intent(db.Model):
    """意图模型"""
    __tablename__ = 'intents'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(__import__("uuid").uuid4()))
    name = db.Column(db.String(100), unique=True, nullable=False, index=True)
    description = db.Column(db.Text)
    examples = db.Column(JSON)  # 存储示例列表
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # 关联关系
    training_data = db.relationship('TrainingData', backref='intent_obj', lazy='dynamic')
    
    def __repr__(self):
        return f'<Intent {self.name}>'
    
    def to_dict(self):
        """转换为字典"""
        return {
            'id': str(self.id),
            'name': self.name,
            'description': self.description,
            'examples': self.examples or [],
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
    
    @classmethod
    def create_from_dict(cls, data):
        """从字典创建意图"""
        intent = cls(
            name=data['name'],
            description=data.get('description'),
            examples=data.get('examples', [])
        )
        return intent

