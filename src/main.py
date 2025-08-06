import os
import sys
# DON'T CHANGE THIS !!!
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from flask import Flask, send_from_directory
from flask_cors import CORS
from src.models import db
from src.config import config
from src.routes.user import user_bp
from src.routes.training import training_bp
from src.routes.rasa import rasa_bp
from src.routes.llm import llm_bp
from src.routes.device import device_bp
from src.routes.chat import chat_bp

def create_app(config_name='default'):
    """应用工厂函数"""
    app = Flask(__name__, static_folder=os.path.join(os.path.dirname(__file__), 'static'))
    
    # 加载配置
    app.config.from_object(config[config_name])
    
    # 初始化扩展
    db.init_app(app)
    CORS(app, origins=app.config.get('CORS_ORIGINS', ['*']))
    
    # 注册蓝图
    app.register_blueprint(user_bp, url_prefix='/api/users')
    app.register_blueprint(training_bp, url_prefix='/api/training')
    app.register_blueprint(rasa_bp, url_prefix='/api/rasa')
    app.register_blueprint(llm_bp, url_prefix='/api/llm')
    app.register_blueprint(device_bp, url_prefix='/api/devices')
    app.register_blueprint(chat_bp, url_prefix='/api/chat')
    
    # 创建数据库表
    with app.app_context():
        db.create_all()
        
        # 初始化默认数据
        from src.services.training_service import TrainingService
        from src.services.device_service import DeviceService
        
        training_service = TrainingService()
        device_service = DeviceService()
        
        # 检查是否需要初始化数据
        from src.models import Intent, Device
        if Intent.query.count() == 0:
            training_service.initialize_default_training_data()
        
        if Device.query.count() == 0:
            device_service.initialize_default_devices()
    
    @app.route('/', defaults={'path': ''})
    @app.route('/<path:path>')
    def serve(path):
        static_folder_path = app.static_folder
        if static_folder_path is None:
            return "Static folder not configured", 404

        if path != "" and os.path.exists(os.path.join(static_folder_path, path)):
            return send_from_directory(static_folder_path, path)
        else:
            index_path = os.path.join(static_folder_path, 'index.html')
            if os.path.exists(index_path):
                return send_from_directory(static_folder_path, 'index.html')
            else:
                return "index.html not found", 404
    
    @app.route('/health')
    def health_check():
        """健康检查接口"""
        return {'status': 'healthy', 'message': '智能家居语音交互系统运行正常'}
    
    return app

# 创建应用实例
config_name = os.getenv('FLASK_ENV', 'default')
app = create_app(config_name)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
