from datetime import datetime
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy import text
from . import db

class Story(db.Model):
    """对话故事模型"""
    __tablename__ = 'stories'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(__import__("uuid").uuid4()))
    name = db.Column(db.String(100), nullable=False)
    story_content = db.Column(db.Text, nullable=False)  # YAML格式的故事内容
    description = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f'<Story {self.name}>'
    
    def to_dict(self):
        """转换为字典"""
        return {
            'id': str(self.id),
            'name': self.name,
            'story_content': self.story_content,
            'description': self.description,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
    
    @classmethod
    def create_from_dict(cls, data):
        """从字典创建故事"""
        story = cls(
            name=data['name'],
            story_content=data['story_content'],
            description=data.get('description')
        )
        return story

