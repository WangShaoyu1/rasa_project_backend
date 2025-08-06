from flask import Blueprint, request, jsonify
from src.services.device_service import DeviceService
from src.models import db, Device

device_bp = Blueprint('device', __name__)
device_service = DeviceService()

@device_bp.route('/', methods=['GET'])
def get_devices():
    """获取设备列表"""
    try:
        device_type = request.args.get('type')
        location = request.args.get('location')
        
        if device_type:
            devices = device_service.get_devices_by_type(device_type)
        elif location:
            devices = device_service.get_devices_by_location(location)
        else:
            devices = device_service.get_all_devices()
        
        return jsonify({
            'success': True,
            'data': devices
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@device_bp.route('/<device_id>', methods=['GET'])
def get_device(device_id):
    """获取单个设备信息"""
    try:
        device = device_service.get_device_by_id(device_id)
        
        if not device:
            return jsonify({
                'success': False,
                'error': '设备不存在'
            }), 404
        
        return jsonify({
            'success': True,
            'data': device
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@device_bp.route('/', methods=['POST'])
def create_device():
    """创建设备"""
    try:
        data = request.get_json()
        
        required_fields = ['name', 'device_type']
        for field in required_fields:
            if field not in data:
                return jsonify({
                    'success': False,
                    'error': f'缺少必需字段：{field}'
                }), 400
        
        result = device_service.create_device(
            name=data['name'],
            device_type=data['device_type'],
            location=data.get('location'),
            properties=data.get('properties', {})
        )
        
        if result['success']:
            return jsonify(result)
        else:
            return jsonify(result), 500
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@device_bp.route('/<device_id>', methods=['PUT'])
def update_device(device_id):
    """更新设备信息"""
    try:
        data = request.get_json()
        device = Device.query.filter_by(id=device_id).first()
        
        if not device:
            return jsonify({
                'success': False,
                'error': '设备不存在'
            }), 404
        
        # 更新基本信息
        if 'name' in data:
            device.name = data['name']
        if 'device_type' in data:
            device.device_type = data['device_type']
        if 'location' in data:
            device.location = data['location']
        if 'status' in data:
            device.status = data['status']
        
        # 更新属性
        if 'properties' in data:
            device.update_properties(data['properties'])
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'data': device.to_dict(),
            'message': '设备更新成功'
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@device_bp.route('/<device_id>', methods=['DELETE'])
def delete_device(device_id):
    """删除设备"""
    try:
        device = Device.query.filter_by(id=device_id).first()
        
        if not device:
            return jsonify({
                'success': False,
                'error': '设备不存在'
            }), 404
        
        db.session.delete(device)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': '设备删除成功'
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@device_bp.route('/<device_id>/control', methods=['POST'])
def control_device_by_id(device_id):
    """通过ID控制设备"""
    try:
        data = request.get_json()
        device = Device.query.filter_by(id=device_id).first()
        
        if not device:
            return jsonify({
                'success': False,
                'error': '设备不存在'
            }), 404
        
        # 更新设备属性
        if 'properties' in data:
            result = device_service.update_device_properties(device_id, data['properties'])
            return jsonify(result)
        
        return jsonify({
            'success': False,
            'error': '缺少控制参数'
        }), 400
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@device_bp.route('/control', methods=['POST'])
def control_device():
    """通过意图和实体控制设备"""
    try:
        data = request.get_json()
        
        required_fields = ['intent', 'entities']
        for field in required_fields:
            if field not in data:
                return jsonify({
                    'success': False,
                    'error': f'缺少必需字段：{field}'
                }), 400
        
        intent = data['intent']
        entities = data['entities']
        text = data.get('text', '')
        
        result = device_service.control_device(intent, entities, text)
        
        if result['success']:
            return jsonify(result)
        else:
            return jsonify(result), 400
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@device_bp.route('/types', methods=['GET'])
def get_device_types():
    """获取支持的设备类型"""
    try:
        device_types = [
            {
                'type': 'light',
                'name': '灯光',
                'properties': ['power', 'brightness', 'color'],
                'actions': ['开启', '关闭', '调亮', '调暗', '设置亮度']
            },
            {
                'type': 'air_conditioner',
                'name': '空调',
                'properties': ['power', 'temperature', 'mode', 'fan_speed'],
                'actions': ['开启', '关闭', '调温', '设置模式']
            },
            {
                'type': 'curtain',
                'name': '窗帘',
                'properties': ['position', 'openness'],
                'actions': ['打开', '关闭', '半开']
            },
            {
                'type': 'tv',
                'name': '电视',
                'properties': ['power', 'volume', 'channel'],
                'actions': ['开启', '关闭', '调音量', '换台']
            },
            {
                'type': 'speaker',
                'name': '音响',
                'properties': ['power', 'volume', 'source'],
                'actions': ['开启', '关闭', '调音量', '切换音源']
            },
            {
                'type': 'air_purifier',
                'name': '空气净化器',
                'properties': ['power', 'mode', 'fan_speed'],
                'actions': ['开启', '关闭', '设置模式']
            }
        ]
        
        return jsonify({
            'success': True,
            'data': device_types
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@device_bp.route('/locations', methods=['GET'])
def get_locations():
    """获取支持的位置列表"""
    try:
        locations = [
            {'key': 'living_room', 'name': '客厅'},
            {'key': 'bedroom', 'name': '卧室'},
            {'key': 'kitchen', 'name': '厨房'},
            {'key': 'bathroom', 'name': '卫生间'},
            {'key': 'study', 'name': '书房'},
            {'key': 'balcony', 'name': '阳台'}
        ]
        
        return jsonify({
            'success': True,
            'data': locations
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@device_bp.route('/statistics', methods=['GET'])
def get_device_statistics():
    """获取设备统计信息"""
    try:
        # 统计设备总数
        total_devices = Device.query.count()
        
        # 按类型统计
        type_stats = db.session.query(
            Device.device_type,
            db.func.count(Device.id).label('count')
        ).group_by(Device.device_type).all()
        
        type_distribution = {stat.device_type: stat.count for stat in type_stats}
        
        # 按位置统计
        location_stats = db.session.query(
            Device.location,
            db.func.count(Device.id).label('count')
        ).group_by(Device.location).all()
        
        location_distribution = {stat.location or 'unknown': stat.count for stat in location_stats}
        
        # 按状态统计
        status_stats = db.session.query(
            Device.status,
            db.func.count(Device.id).label('count')
        ).group_by(Device.status).all()
        
        status_distribution = {stat.status: stat.count for stat in status_stats}
        
        return jsonify({
            'success': True,
            'data': {
                'total_devices': total_devices,
                'type_distribution': type_distribution,
                'location_distribution': location_distribution,
                'status_distribution': status_distribution
            }
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@device_bp.route('/initialize', methods=['POST'])
def initialize_default_devices():
    """初始化默认设备"""
    try:
        success = device_service.initialize_default_devices()
        
        if success:
            return jsonify({
                'success': True,
                'message': '默认设备初始化成功'
            })
        else:
            return jsonify({
                'success': False,
                'error': '默认设备初始化失败'
            }), 500
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

