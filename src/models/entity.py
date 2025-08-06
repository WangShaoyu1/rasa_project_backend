from datetime import datetime
from sqlalchemy import JSON
from sqlalchemy import text
from . import db

class Entity(db.Model):
    """实体模型"""
    __tablename__ = 'entities'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(__import__("uuid").uuid4()))
    name = db.Column(db.String(100), unique=True, nullable=False, index=True)
    entity_type = db.Column(db.String(50), nullable=False)  # text, list, regex等
    values = db.Column(JSON)  # 存储实体值列表
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f'<Entity {self.name}>'
    
    def to_dict(self):
        """转换为字典"""
        return {
            'id': str(self.id),
            'name': self.name,
            'entity_type': self.entity_type,
            'values': self.values or [],
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
    
    @classmethod
    def create_from_dict(cls, data):
        """从字典创建实体"""
        entity = cls(
            name=data['name'],
            entity_type=data.get('entity_type', 'text'),
            values=data.get('values', [])
        )
        return entity

