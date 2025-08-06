"""
数据库兼容性模块
处理不同数据库类型的字段兼容性问题
"""
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import JSON, Text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.dialects.sqlite import JSON as SQLiteJSON

db = SQLAlchemy()

def get_json_type():
    """根据数据库类型返回合适的JSON字段类型"""
    # 在SQLite中使用JSON，在PostgreSQL中使用JSONB
    try:
        from sqlalchemy import create_engine
        from flask import current_app
        
        if current_app:
            db_url = current_app.config.get('SQLALCHEMY_DATABASE_URI', '')
            if 'sqlite' in db_url:
                return JSON
            elif 'postgresql' in db_url:
                return JSONB
        
        # 默认使用JSON
        return JSON
    except:
        return JSON

