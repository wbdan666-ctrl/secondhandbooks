# -*- coding: utf-8 -*-
"""
銘傳二手書交易平台 - 表單定義
============================

定義所有網頁表單和驗證規則

作者：銘傳大學資訊管理學系
版本：1.0
創建日期：2025/10/4
"""

# 導入Flask表單基類
from flask_wtf import FlaskForm
# 導入文件上傳相關字段和驗證器
from flask_wtf.file import FileField, FileAllowed
# 導入各種表單字段類型
from wtforms import StringField, PasswordField, FloatField, IntegerField, TextAreaField, SubmitField, SelectField
# 導入表單驗證器
from wtforms.validators import DataRequired, Email, EqualTo, Length, NumberRange

class LoginForm(FlaskForm):
    """
    用戶登入表單
    
    包含電子郵件和密碼字段，用於用戶身份驗證
    """
    # 電子郵件字段，必填且必須符合電子郵件格式
    email = StringField('Email', validators=[DataRequired(), Email()])
    # 密碼字段，必填
    password = PasswordField('Password', validators=[DataRequired()])
    # 提交按鈕
    submit = SubmitField('登入')

class RegisterForm(FlaskForm):
    """
    用戶註冊表單
    
    包含用戶註冊所需的所有字段：用戶名、電子郵件、密碼確認和校區選擇
    """
    # 用戶名字段，必填且長度在4到150之間
    username = StringField('Username', validators=[DataRequired(), Length(min=4, max=150)])
    # 電子郵件字段，必填且必須符合電子郵件格式
    email = StringField('Email', validators=[DataRequired(), Email()])
    # 密碼字段，必填
    password = PasswordField('Password', validators=[DataRequired()])
    # 確認密碼字段，必填且必須與密碼字段相同
    confirm_password = PasswordField('Confirm Password', validators=[DataRequired(), EqualTo('password')])
    
    # 校區選擇字段，提供五個校區選項
    # 桃園：主校區，位於桃園市中壢區
    # 台北：台北校區，位於台北市中正區
    # 基河：基河校區，位於台北市士林區
    # 金門：金門校區，位於金門縣金沙鎮
    # 美國：美國校區，位於美國加州
    campus = SelectField('校區', choices=[
        ('桃園', '桃園校區'), 
        ('台北', '台北校區'), 
        ('基河', '基河校區'), 
        ('金門', '金門校區'), 
        ('美國', '美國校區')
    ], validators=[DataRequired()])
    # 提交按鈕
    submit = SubmitField('註冊')

class AddBookForm(FlaskForm):
    """
    新增書籍表單
    
    用於用戶發布二手書籍的表單，包含書籍的詳細資訊。
    支援圖片上傳、多種書籍狀況選擇、系所分類等功能。
    
    字段說明:
        title: 書籍標題，必填，1-200字符
        author: 作者姓名，必填，1-100字符
        price: 書籍價格，必填，浮點數
        condition: 書籍狀況，從全新到六成新以下
        subject: 適用系所，涵蓋銘傳大學所有學系
        grade_level: 適用年級，從大一到研究所
        isbn: 國際標準書號，選填，最多20字符
        publisher: 出版社名稱，選填，最多100字符
        description: 書籍詳細描述，選填
        campus: 書籍所在校區，必填
        image: 書籍圖片上傳，支援JPG/PNG格式
    """
    # === 基本書籍資訊 ===
    # 書籍標題，必填字段，長度限制1-200字符
    title = StringField('書名', validators=[DataRequired(), Length(min=1, max=200)])
    # 作者姓名，必填字段，長度限制1-100字符
    author = StringField('作者', validators=[DataRequired(), Length(min=1, max=100)])
    # 書籍價格，必填字段，使用整數類型，限制為正整數
    price = IntegerField('價格', validators=[DataRequired(message='請輸入價格'), NumberRange(min=1, message='價格必須大於0')])
    
    # === 書籍狀況選擇 ===
    # 書籍狀況下拉選單，提供五個等級的狀況選擇
    # 從全新（未使用過）到六成新以下（有明顯使用痕跡）
    condition = SelectField('狀況', choices=[
        ('全新', '全新'),
        ('九成新', '九成新'),
        ('八成新', '八成新'),
        ('七成新', '七成新'),
        ('六成新以下', '六成新以下')
    ], validators=[DataRequired()])
    
    # === 學術分類資訊 ===
    # 適用系所選擇，涵蓋銘傳大學所有學院和學系
    # 包括管理學院、傳播學院、設計學院、資訊學院、觀光學院、
    # 社會科學院、法律學院、人文學院、健康科技學院等
    subject = SelectField('系所', choices=[
        ('', '請選擇系所'),
        # 管理學院
        ('企業管理學系', '企業管理學系'),
        ('國際企業學系', '國際企業學系'),
        ('會計學系', '會計學系'),
        ('財務金融學系', '財務金融學系'),
        ('風險管理與保險學系', '風險管理與保險學系'),
        ('經濟與金融學系', '經濟與金融學系'),
        # 傳播學院
        ('新聞學系', '新聞學系'),
        ('廣播電視學系', '廣播電視學系'),
        ('廣告暨策略行銷學系', '廣告暨策略行銷學系'),
        # 設計學院
        ('商業設計學系', '商業設計學系'),
        ('商品設計學系', '商品設計學系'),
        ('數位媒體設計學系', '數位媒體設計學系'),
        ('建築學系', '建築學系'),
        ('都市規劃與防災學系', '都市規劃與防災學系'),
        # 資訊學院
        ('資訊管理學系', '資訊管理學系'),
        ('資訊工程學系', '資訊工程學系'),
        ('電子工程學系', '電子工程學系'),
        ('電腦與通訊工程學系', '電腦與通訊工程學系'),
        ('人工智慧應用學系', '人工智慧應用學系'),
        # 觀光學院
        ('觀光事業學系', '觀光事業學系'),
        ('休閒遊憩管理學系', '休閒遊憩管理學系'),
        ('餐旅管理學系', '餐旅管理學系'),
        # 社會科學院
        ('公共事務學系', '公共事務學系'),
        ('諮商與工商心理學系', '諮商與工商心理學系'),
        ('犯罪防治學系', '犯罪防治學系'),
        # 法律學院
        ('法律學系', '法律學系'),
        # 人文學院
        ('應用中文學系', '應用中文學系'),
        ('應用英語學系', '應用英語學系'),
        ('應用日語學系', '應用日語學系'),
        ('華語文教學學系', '華語文教學學系'),
        # 健康科技學院
        ('生物科技學系', '生物科技學系'),
        ('醫療資訊與管理學系', '醫療資訊與管理學系'),
        ('生物醫學工程學系', '生物醫學工程學系'),
        # 其他學程
        ('應用統計與資料科學學系', '應用統計與資料科學學系'),
        ('經濟與金融學系', '經濟與金融學系'),
        # 學士學位學程
        ('國際事務與外交學士學位學程', '國際事務與外交學士學位學程'),
        ('觀光與旅遊學士學位學程', '觀光與旅遊學士學位學程'),
        ('資訊科技與管理學士學位學程', '資訊科技與管理學士學位學程'),
        ('其他', '其他')
    ])

    # === 年級分類 ===
    # 適用年級選擇，從大學一年級到研究所
    grade_level = SelectField('適用年級', choices=[
        ('', '請選擇年級'),
        ('大學一年級', '大學一年級'),
        ('大學二年級', '大學二年級'),
        ('大學三年級', '大學三年級'),
        ('大學四年級', '大學四年級'),
        ('研究所', '研究所'),
    ])
    
    # === 出版資訊 ===
    # ISBN國際標準書號，選填字段，最多20字符
    isbn = StringField('ISBN', validators=[Length(max=20)])
    # 出版社名稱，選填字段，最多100字符
    publisher = StringField('出版社', validators=[Length(max=100)])
    
    # === 詳細描述 ===
    # 書籍詳細描述，選填的多行文本字段
    # 用戶可以在此添加書籍的詳細說明、使用心得、注意事項等
    description = TextAreaField('書籍描述')
    
    # === 地理位置資訊 ===
    # 書籍所在校區，必填字段
    # 支援銘傳大學五個校區：桃園、台北、基河、金門、美國
    campus = SelectField('所在校區', choices=[
        ('桃園', '桃園'),
        ('台北', '台北'),
        ('基河', '基河'),
        ('金門', '金門'),
        ('美國', '美國')
    ], validators=[DataRequired()])
    
    # === 圖片上傳 ===
    # 書籍圖片上傳字段，支援JPG、PNG、JPEG格式
    # 使用FileAllowed驗證器限制上傳文件類型，提高安全性
    image = FileField('書籍圖片', validators=[
        FileAllowed(['jpg', 'png', 'jpeg'], '只允許上傳 JPG, PNG 格式的圖片！')
    ])
    
    # === 提交按鈕 ===
    submit = SubmitField('新增書籍')

class SearchForm(FlaskForm):
    """
    搜尋表單
    
    用於搜尋書籍，支持按書名、作者或校區進行搜尋
    """
    # 搜尋查詢字段，必填
    query = StringField('搜尋書名、作者或校區', validators=[DataRequired()])
    # 提交按鈕
    submit = SubmitField('搜尋')

class CommentForm(FlaskForm):
    """
    留言表單
    
    用於在書籍詳情頁面發表留言和評論
    """
    # 留言內容字段，必填，文本區域類型，限制長度在1到500字符之間
    content = TextAreaField('留言內容', 
                          validators=[DataRequired(), Length(min=1, max=500)], 
                          render_kw={"rows": 3, "placeholder": "請輸入您的留言..."})
    # 提交按鈕
    submit = SubmitField('發送留言')