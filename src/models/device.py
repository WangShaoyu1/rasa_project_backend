from datetime import datetime
from sqlalchemy import JSON
from sqlalchemy import text
from . import db

class Device(db.Model):
    """智能设备模型"""
    __tablename__ = 'devices'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(__import__("uuid").uuid4()))
    name = db.Column(db.String(100), nullable=False)
    device_type = db.Column(db.String(50), nullable=False, index=True)  # light, air_conditioner, curtain等
    location = db.Column(db.String(100))  # 位置：客厅、卧室等
    status = db.Column(db.String(20), default='offline')  # online, offline, error
    properties = db.Column(JSON)  # 设备属性：亮度、温度等
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f'<Device {self.name} ({self.device_type})>'
    
    def to_dict(self):
        """转换为字典"""
        return {
            'id': str(self.id),
            'name': self.name,
            'device_type': self.device_type,
            'location': self.location,
            'status': self.status,
            'properties': self.properties or {},
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
    
    @classmethod
    def create_from_dict(cls, data):
        """从字典创建设备"""
        device = cls(
            name=data['name'],
            device_type=data['device_type'],
            location=data.get('location'),
            status=data.get('status', 'offline'),
            properties=data.get('properties', {})
        )
        return device
    
    def update_properties(self, new_properties):
        """更新设备属性"""
        if self.properties is None:
            self.properties = {}
        self.properties.update(new_properties)
        self.updated_at = datetime.utcnow()

