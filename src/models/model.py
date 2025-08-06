from datetime import datetime
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy import text
from . import db

class Model(db.Model):
    """RASA模型管理"""
    __tablename__ = 'models'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(__import__("uuid").uuid4()))
    name = db.Column(db.String(100), nullable=False)
    version = db.Column(db.String(20), nullable=False)
    model_path = db.Column(db.String(255))  # 模型文件路径
    training_data_hash = db.Column(db.String(64))  # 训练数据哈希值
    accuracy = db.Column(db.Float)  # 模型准确率
    status = db.Column(db.String(20), default='training')  # training, ready, failed
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f'<Model {self.name} v{self.version}>'
    
    def to_dict(self):
        """转换为字典"""
        return {
            'id': str(self.id),
            'name': self.name,
            'version': self.version,
            'model_path': self.model_path,
            'training_data_hash': self.training_data_hash,
            'accuracy': self.accuracy,
            'status': self.status,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
    
    @classmethod
    def create_from_dict(cls, data):
        """从字典创建模型"""
        model = cls(
            name=data['name'],
            version=data['version'],
            model_path=data.get('model_path'),
            training_data_hash=data.get('training_data_hash'),
            accuracy=data.get('accuracy'),
            status=data.get('status', 'training')
        )
        return model

