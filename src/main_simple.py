"""
简化版Flask应用 - 用于快速启动和测试
"""
import os
from flask import Flask, jsonify
from flask_cors import CORS

def create_simple_app():
    """创建简化的Flask应用"""
    app = Flask(__name__)
    
    # 基础配置
    app.config['SECRET_KEY'] = 'dev-secret-key'
    app.config['DEBUG'] = True
    
    # 启用CORS
    CORS(app, origins=["http://localhost:5173", "http://127.0.0.1:5173"])
    
    # 健康检查接口
    @app.route('/health')
    def health_check():
        return jsonify({
            'status': 'ok',
            'message': '智能家居语音交互系统后端服务运行正常',
            'version': '1.0.0'
        })
    
    # 模拟API接口
    @app.route('/api/training/data', methods=['GET'])
    def get_training_data():
        return jsonify({
            'success': True,
            'data': [
                {
                    'id': '1',
                    'text': '打开客厅的灯',
                    'intent': 'control_light',
                    'entities': [
                        {'entity': 'location', 'value': '客厅'},
                        {'entity': 'device', 'value': '灯'}
                    ],
                    'created_at': '2025-08-06T08:00:00Z'
                },
                {
                    'id': '2', 
                    'text': '关闭空调',
                    'intent': 'control_air_conditioner',
                    'entities': [
                        {'entity': 'device', 'value': '空调'}
                    ],
                    'created_at': '2025-08-06T08:01:00Z'
                }
            ],
            'total': 2
        })
    
    @app.route('/api/training/statistics', methods=['GET'])
    def get_training_statistics():
        return jsonify({
            'success': True,
            'data': {
                'total_data': 2,
                'intent_distribution': {
                    'control_light': 1,
                    'control_air_conditioner': 1
                },
                'entity_distribution': {
                    'location': 1,
                    'device': 2
                }
            }
        })
    
    @app.route('/api/rasa/status', methods=['GET'])
    def get_rasa_status():
        return jsonify({
            'success': True,
            'data': {
                'model_ready': False,
                'model_loaded': False,
                'model_path': None,
                'confidence_threshold': 0.7,
                'models_count': 0
            }
        })
    
    @app.route('/api/rasa/models', methods=['GET'])
    def get_rasa_models():
        return jsonify({
            'success': True,
            'data': []
        })
    
    @app.route('/api/llm/configs', methods=['GET'])
    def get_llm_configs():
        return jsonify({
            'success': True,
            'data': []
        })
    
    @app.route('/api/devices', methods=['GET'])
    def get_devices():
        return jsonify({
            'success': True,
            'data': [
                {
                    'id': '1',
                    'name': '客厅主灯',
                    'type': 'light',
                    'location': '客厅',
                    'is_online': True,
                    'status': {'brightness': 80, 'power': True},
                    'created_at': '2025-08-06T08:00:00Z',
                    'updated_at': '2025-08-06T08:00:00Z'
                },
                {
                    'id': '2',
                    'name': '卧室空调',
                    'type': 'air_conditioner', 
                    'location': '卧室',
                    'is_online': True,
                    'status': {'temperature': 26, 'power': False},
                    'created_at': '2025-08-06T08:00:00Z',
                    'updated_at': '2025-08-06T08:00:00Z'
                }
            ]
        })
    
    @app.route('/api/devices/types', methods=['GET'])
    def get_device_types():
        return jsonify({
            'success': True,
            'data': ['light', 'air_conditioner', 'curtain', 'speaker', 'tv', 'sensor']
        })
    
    @app.route('/api/devices/locations', methods=['GET'])
    def get_device_locations():
        return jsonify({
            'success': True,
            'data': ['客厅', '卧室', '厨房', '书房', '阳台']
        })
    
    @app.route('/api/devices/statistics', methods=['GET'])
    def get_device_statistics():
        return jsonify({
            'success': True,
            'data': {
                'total_devices': 2,
                'status_distribution': {
                    'online': 2,
                    'offline': 0
                },
                'type_distribution': {
                    'light': 1,
                    'air_conditioner': 1
                },
                'location_distribution': {
                    '客厅': 1,
                    '卧室': 1
                }
            }
        })
    
    @app.route('/api/training/intents', methods=['GET'])
    def get_training_intents():
        return jsonify({
            'success': True,
            'data': ['control_light', 'control_air_conditioner', 'greet', 'goodbye']
        })
    
    @app.route('/api/training/entities', methods=['GET'])
    def get_training_entities():
        return jsonify({
            'success': True,
            'data': ['device', 'location', 'action']
        })
    
    @app.route('/api/chat', methods=['POST'])
    def chat():
        return jsonify({
            'success': True,
            'data': {
                'response': '好的，我来帮您控制设备。',
                'intent': {
                    'name': 'control_light',
                    'confidence': 0.95
                },
                'entities': [],
                'session_id': 'test-session-123'
            }
        })
    
    return app

if __name__ == '__main__':
    app = create_simple_app()
    print("🚀 智能家居语音交互系统后端服务启动中...")
    print("📍 服务地址: http://localhost:5000")
    print("🔗 健康检查: http://localhost:5000/health")
    print("📚 API文档: 请查看 docs/API_Documentation.md")
    app.run(host='0.0.0.0', port=5000, debug=True)

