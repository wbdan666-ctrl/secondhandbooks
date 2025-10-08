# -*- coding: utf-8 -*-
"""
銘傳二手書交易平台 - 主應用程式
===============================

銘傳大學二手書交易平台的主應用程式入口點。
支援五個校區（桃園、台北、基河、金門、美國）的學生進行二手書交易。

作者：銘傳大學資訊管理學系
版本：1.0
創建日期：2025/10/4
"""

# 導入必要模組
from flask import Flask
from model import db, User
from flask_login import LoginManager
from datetime import timezone, timedelta
try:
    from zoneinfo import ZoneInfo
except Exception:
    ZoneInfo = None


def format_local(dt, fmt='%Y-%m-%d %H:%M'):
    """將UTC或無時區的時間轉換為台北本地時間並格式化顯示。

    - 若`dt`為None，回傳空字串。
    - 若沒有時區資訊，假設為UTC。
    - 優先使用`ZoneInfo('Asia/Taipei')`，若不可用則以+8小時做為後備。
    """
    if dt is None:
        return ''
    # 假設無tz的為UTC
    if getattr(dt, 'tzinfo', None) is None:
        dt = dt.replace(tzinfo=timezone.utc)
    try:
        if ZoneInfo is not None:
            tz = ZoneInfo('Asia/Taipei')
            return dt.astimezone(tz).strftime(fmt)
    except Exception:
        pass
    # 後備方案：直接加8小時
    return (dt + timedelta(hours=8)).strftime(fmt)
# 導入配置類
from config import Config

def create_app():
    """
    創建並配置Flask應用程式
    
    Returns:
        Flask: 配置完成的Flask應用程式實例
    """
    # 創建Flask應用程式實例
    app = Flask(__name__)
    
    # 從配置類載入配置
    app.config.from_object(Config)
    
    # 初始化資料庫
    db.init_app(app)
    
    # 初始化用戶認證管理器
    login_manager = LoginManager()
    login_manager.init_app(app)
    login_manager.login_view = 'login'
    login_manager.login_message = '請先登入以訪問此頁面。'
    login_manager.login_message_category = 'info'
    
    @login_manager.user_loader
    def load_user(user_id):
        """載入用戶"""
        return User.query.get(int(user_id))

    # 創建資料庫表格
    with app.app_context():
        db.create_all()

    # 註冊Jinja本地時間過濾器
    app.jinja_env.filters['localtime'] = format_local
    
    # 註冊路由
    from routes import init_routes
    init_routes(app)
    
    return app

# 創建應用程式實例
app = create_app()

if __name__ == '__main__':
    # 啟動開發伺服器
    app.run(debug=True, host='0.0.0.0', port=5000)