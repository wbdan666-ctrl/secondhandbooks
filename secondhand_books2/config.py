# -*- coding: utf-8 -*-
"""
銘傳二手書交易平台 - 配置文件
=============================

定義Flask應用程式的核心配置參數

作者：銘傳大學資訊管理學系
版本：1.0
創建日期：2025/10/4
"""

import os

class Config:
    """Flask應用程式配置類"""
    
    # 安全性配置
    SECRET_KEY = 'your_secret_key'
    
    # 資料庫配置
    SQLALCHEMY_DATABASE_URI = 'sqlite:///database.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # 檔案上傳配置
    UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), 'static/uploads')
    UPLOADED_PHOTOS_DEST = os.path.join(os.path.dirname(__file__), 'static/uploads')