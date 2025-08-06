import json
from typing import Dict, List, Optional, Any
from datetime import datetime
from src.models import Device, db

class DeviceService:
    """设备控制服务"""
    
    def __init__(self):
        self.device_types = {
            'light': '灯光',
            'air_conditioner': '空调',
            'curtain': '窗帘',
            'tv': '电视',
            'speaker': '音响',
            'air_purifier': '空气净化器',
            'fan': '风扇',
            'heater': '暖气'
        }
        
        self.locations = {
            'living_room': '客厅',
            'bedroom': '卧室',
            'kitchen': '厨房',
            'bathroom': '卫生间',
            'study': '书房',
            'balcony': '阳台'
        }
    
    def get_all_devices(self) -> List[Dict[str, Any]]:
        """获取所有设备"""
        try:
            devices = Device.query.all()
            return [device.to_dict() for device in devices]
        except Exception as e:
            print(f"获取设备列表失败: {e}")
            return []
    
    def get_device_by_id(self, device_id: str) -> Optional[Dict[str, Any]]:
        """根据ID获取设备"""
        try:
            device = Device.query.filter_by(id=device_id).first()
            return device.to_dict() if device else None
        except Exception as e:
            print(f"获取设备失败: {e}")
            return None
    
    def get_devices_by_type(self, device_type: str) -> List[Dict[str, Any]]:
        """根据类型获取设备"""
        try:
            devices = Device.query.filter_by(device_type=device_type).all()
            return [device.to_dict() for device in devices]
        except Exception as e:
            print(f"获取设备失败: {e}")
            return []
    
    def get_devices_by_location(self, location: str) -> List[Dict[str, Any]]:
        """根据位置获取设备"""
        try:
            devices = Device.query.filter_by(location=location).all()
            return [device.to_dict() for device in devices]
        except Exception as e:
            print(f"获取设备失败: {e}")
            return []
    
    def find_device(self, device_type: str = None, location: str = None, name: str = None) -> Optional[Device]:
        """查找设备"""
        try:
            query = Device.query
            
            if device_type:
                query = query.filter_by(device_type=device_type)
            if location:
                query = query.filter_by(location=location)
            if name:
                query = query.filter(Device.name.ilike(f'%{name}%'))
            
            return query.first()
        except Exception as e:
            print(f"查找设备失败: {e}")
            return None
    
    def create_device(self, name: str, device_type: str, location: str = None, 
                     properties: Dict[str, Any] = None) -> Dict[str, Any]:
        """创建设备"""
        try:
            device = Device(
                name=name,
                device_type=device_type,
                location=location,
                status='online',
                properties=properties or {}
            )
            
            db.session.add(device)
            db.session.commit()
            
            return {
                'success': True,
                'device': device.to_dict(),
                'message': f'设备 {name} 创建成功'
            }
        except Exception as e:
            db.session.rollback()
            return {
                'success': False,
                'error': str(e),
                'message': f'创建设备失败: {str(e)}'
            }
    
    def update_device_status(self, device_id: str, status: str) -> Dict[str, Any]:
        """更新设备状态"""
        try:
            device = Device.query.filter_by(id=device_id).first()
            if not device:
                return {
                    'success': False,
                    'error': '设备不存在'
                }
            
            device.status = status
            device.updated_at = datetime.utcnow()
            db.session.commit()
            
            return {
                'success': True,
                'device': device.to_dict(),
                'message': f'设备状态更新为 {status}'
            }
        except Exception as e:
            db.session.rollback()
            return {
                'success': False,
                'error': str(e)
            }
    
    def update_device_properties(self, device_id: str, properties: Dict[str, Any]) -> Dict[str, Any]:
        """更新设备属性"""
        try:
            device = Device.query.filter_by(id=device_id).first()
            if not device:
                return {
                    'success': False,
                    'error': '设备不存在'
                }
            
            device.update_properties(properties)
            db.session.commit()
            
            return {
                'success': True,
                'device': device.to_dict(),
                'message': '设备属性更新成功'
            }
        except Exception as e:
            db.session.rollback()
            return {
                'success': False,
                'error': str(e)
            }
    
    def control_device(self, intent: str, entities: List[Dict[str, Any]], 
                      text: str = "") -> Dict[str, Any]:
        """根据意图和实体控制设备"""
        try:
            # 解析实体
            device_type = None
            location = None
            action = None
            value = None
            
            for entity in entities:
                entity_name = entity.get('entity', '')
                entity_value = entity.get('value', '')
                
                if entity_name == 'device':
                    device_type = self._normalize_device_type(entity_value)
                elif entity_name == 'location':
                    location = self._normalize_location(entity_value)
                elif entity_name in ['action', 'operation']:
                    action = entity_value
                elif entity_name in ['brightness', 'temperature', 'volume']:
                    value = entity_value
            
            # 查找设备
            device = self.find_device(device_type=device_type, location=location)
            
            if not device:
                return {
                    'success': False,
                    'error': '未找到匹配的设备',
                    'message': f'没有找到{location or ""}{device_type or ""}设备'
                }
            
            # 执行控制操作
            result = self._execute_device_control(device, intent, action, value, text)
            
            return result
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'message': f'设备控制失败: {str(e)}'
            }
    
    def _normalize_device_type(self, device_name: str) -> str:
        """标准化设备类型"""
        device_mapping = {
            '灯': 'light',
            '灯光': 'light',
            '电灯': 'light',
            '空调': 'air_conditioner',
            '窗帘': 'curtain',
            '电视': 'tv',
            '音响': 'speaker',
            '净化器': 'air_purifier',
            '空气净化器': 'air_purifier',
            '风扇': 'fan',
            '暖气': 'heater'
        }
        
        return device_mapping.get(device_name, device_name)
    
    def _normalize_location(self, location_name: str) -> str:
        """标准化位置"""
        location_mapping = {
            '客厅': 'living_room',
            '卧室': 'bedroom',
            '厨房': 'kitchen',
            '卫生间': 'bathroom',
            '书房': 'study',
            '阳台': 'balcony'
        }
        
        return location_mapping.get(location_name, location_name)
    
    def _execute_device_control(self, device: Device, intent: str, action: str, 
                               value: str, text: str) -> Dict[str, Any]:
        """执行具体的设备控制"""
        try:
            response_message = ""
            new_properties = {}
            
            if intent == 'control_light':
                response_message = self._control_light(device, action, value, text, new_properties)
            elif intent == 'control_air_conditioner':
                response_message = self._control_air_conditioner(device, action, value, text, new_properties)
            elif intent == 'control_curtain':
                response_message = self._control_curtain(device, action, value, text, new_properties)
            else:
                response_message = self._control_generic_device(device, action, value, text, new_properties)
            
            # 更新设备属性
            if new_properties:
                device.update_properties(new_properties)
                db.session.commit()
            
            return {
                'success': True,
                'device': device.to_dict(),
                'message': response_message,
                'action_performed': action or 'unknown'
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'message': f'设备控制执行失败: {str(e)}'
            }
    
    def _control_light(self, device: Device, action: str, value: str, text: str, 
                      new_properties: Dict[str, Any]) -> str:
        """控制灯光"""
        if '开' in text or '打开' in text:
            new_properties['power'] = 'on'
            new_properties['brightness'] = new_properties.get('brightness', 80)
            return f"已打开{device.location or ''}{device.name}"
        elif '关' in text or '关闭' in text:
            new_properties['power'] = 'off'
            return f"已关闭{device.location or ''}{device.name}"
        elif '亮' in text or '调亮' in text:
            current_brightness = device.properties.get('brightness', 50) if device.properties else 50
            new_brightness = min(100, current_brightness + 20)
            new_properties['brightness'] = new_brightness
            new_properties['power'] = 'on'
            return f"已将{device.location or ''}{device.name}亮度调至{new_brightness}%"
        elif '暗' in text or '调暗' in text:
            current_brightness = device.properties.get('brightness', 50) if device.properties else 50
            new_brightness = max(10, current_brightness - 20)
            new_properties['brightness'] = new_brightness
            return f"已将{device.location or ''}{device.name}亮度调至{new_brightness}%"
        elif '%' in text or '百分' in text:
            # 提取百分比数值
            import re
            match = re.search(r'(\d+)', text)
            if match:
                brightness = int(match.group(1))
                brightness = max(0, min(100, brightness))
                new_properties['brightness'] = brightness
                new_properties['power'] = 'on' if brightness > 0 else 'off'
                return f"已将{device.location or ''}{device.name}亮度调至{brightness}%"
        
        return f"已控制{device.location or ''}{device.name}"
    
    def _control_air_conditioner(self, device: Device, action: str, value: str, text: str,
                                new_properties: Dict[str, Any]) -> str:
        """控制空调"""
        if '开' in text or '打开' in text:
            new_properties['power'] = 'on'
            new_properties['temperature'] = new_properties.get('temperature', 26)
            return f"已打开{device.location or ''}{device.name}，温度设为{new_properties['temperature']}度"
        elif '关' in text or '关闭' in text:
            new_properties['power'] = 'off'
            return f"已关闭{device.location or ''}{device.name}"
        elif '度' in text:
            # 提取温度数值
            import re
            match = re.search(r'(\d+)', text)
            if match:
                temperature = int(match.group(1))
                temperature = max(16, min(30, temperature))
                new_properties['temperature'] = temperature
                new_properties['power'] = 'on'
                return f"已将{device.location or ''}{device.name}温度调至{temperature}度"
        elif '冷' in text or '凉' in text:
            current_temp = device.properties.get('temperature', 26) if device.properties else 26
            new_temp = max(16, current_temp - 2)
            new_properties['temperature'] = new_temp
            new_properties['power'] = 'on'
            return f"已将{device.location or ''}{device.name}温度调至{new_temp}度"
        elif '热' in text or '暖' in text:
            current_temp = device.properties.get('temperature', 26) if device.properties else 26
            new_temp = min(30, current_temp + 2)
            new_properties['temperature'] = new_temp
            new_properties['power'] = 'on'
            return f"已将{device.location or ''}{device.name}温度调至{new_temp}度"
        
        return f"已控制{device.location or ''}{device.name}"
    
    def _control_curtain(self, device: Device, action: str, value: str, text: str,
                        new_properties: Dict[str, Any]) -> str:
        """控制窗帘"""
        if '开' in text or '打开' in text:
            new_properties['position'] = 'open'
            new_properties['openness'] = 100
            return f"已打开{device.location or ''}{device.name}"
        elif '关' in text or '关闭' in text:
            new_properties['position'] = 'closed'
            new_properties['openness'] = 0
            return f"已关闭{device.location or ''}{device.name}"
        elif '一半' in text or '50%' in text:
            new_properties['position'] = 'half'
            new_properties['openness'] = 50
            return f"已将{device.location or ''}{device.name}开启一半"
        
        return f"已控制{device.location or ''}{device.name}"
    
    def _control_generic_device(self, device: Device, action: str, value: str, text: str,
                               new_properties: Dict[str, Any]) -> str:
        """控制通用设备"""
        if '开' in text or '打开' in text:
            new_properties['power'] = 'on'
            return f"已打开{device.location or ''}{device.name}"
        elif '关' in text or '关闭' in text:
            new_properties['power'] = 'off'
            return f"已关闭{device.location or ''}{device.name}"
        
        return f"已控制{device.location or ''}{device.name}"
    
    def initialize_default_devices(self):
        """初始化默认设备"""
        try:
            default_devices = [
                {'name': '客厅灯', 'device_type': 'light', 'location': 'living_room', 
                 'properties': {'power': 'off', 'brightness': 80}},
                {'name': '卧室灯', 'device_type': 'light', 'location': 'bedroom',
                 'properties': {'power': 'off', 'brightness': 60}},
                {'name': '厨房灯', 'device_type': 'light', 'location': 'kitchen',
                 'properties': {'power': 'off', 'brightness': 100}},
                {'name': '客厅空调', 'device_type': 'air_conditioner', 'location': 'living_room',
                 'properties': {'power': 'off', 'temperature': 26, 'mode': 'cool'}},
                {'name': '卧室空调', 'device_type': 'air_conditioner', 'location': 'bedroom',
                 'properties': {'power': 'off', 'temperature': 26, 'mode': 'cool'}},
                {'name': '客厅窗帘', 'device_type': 'curtain', 'location': 'living_room',
                 'properties': {'position': 'closed', 'openness': 0}},
                {'name': '卧室窗帘', 'device_type': 'curtain', 'location': 'bedroom',
                 'properties': {'position': 'closed', 'openness': 0}},
            ]
            
            for device_data in default_devices:
                existing = Device.query.filter_by(
                    name=device_data['name'],
                    device_type=device_data['device_type'],
                    location=device_data['location']
                ).first()
                
                if not existing:
                    device = Device(
                        name=device_data['name'],
                        device_type=device_data['device_type'],
                        location=device_data['location'],
                        status='online',
                        properties=device_data['properties']
                    )
                    db.session.add(device)
            
            db.session.commit()
            return True
            
        except Exception as e:
            db.session.rollback()
            print(f"初始化默认设备失败: {e}")
            return False

