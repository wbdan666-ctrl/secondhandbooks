# -*- coding: utf-8 -*-
"""
銘傳二手書交易平台 - 資料庫模型
==============================

定義所有資料庫表格和模型類別

作者：銘傳大學資訊管理學系
版本：1.0
創建日期：2025/10/4
"""

# 導入SQLAlchemy ORM框架
from flask_sqlalchemy import SQLAlchemy
# 導入用戶認證所需的基類
from flask_login import UserMixin
# 導入密碼加密和驗證工具
from werkzeug.security import generate_password_hash, check_password_hash

# 創建SQLAlchemy實例
db = SQLAlchemy()

class User(db.Model, UserMixin):
    """
    用戶模型類
    
    管理平台用戶的基本信息，包括認證、角色管理等功能。
    支援銘傳大學五個校區的用戶註冊和管理。
    
    繼承自：
        db.Model: SQLAlchemy基礎模型類
        UserMixin: Flask-Login用戶認證混入類，提供認證相關方法
    
    屬性:
        id (int): 用戶唯一識別碼，主鍵，自動遞增
        username (str): 用戶名，唯一且不能為空，最大150字符
        email (str): 電子郵件地址，唯一且不能為空，用於登入和通知
        password (str): 密碼哈希值，不能為空，使用Werkzeug加密
        campus (str): 所屬校區（桃園/台北/基河/金門/美國），最大50字符
        role (str): 用戶角色（buyer/seller），預設為買家，最大10字符
        books (relationship): 與Book模型的一對多關係，用戶擁有的書籍
        
    關聯關係:
        - 一對多：用戶可以擁有多本書籍
        - 一對多：用戶可以發表多條評論
        - 一對多：用戶可以收藏多本書籍
        - 一對多：用戶可以創建多個書單
        - 一對多：用戶可以接收多個通知
    """
    __tablename__ = 'user'
    
    # === 主鍵欄位 ===
    id = db.Column(db.Integer, primary_key=True, comment='用戶唯一識別碼')
    
    # === 基本資訊欄位 ===
    # 用戶名，必須唯一，用於登入識別和顯示
    username = db.Column(db.String(150), unique=True, nullable=False, comment='用戶名，唯一識別')
    # 電子郵件地址，必須唯一，用於帳號驗證、登入和通知發送
    email = db.Column(db.String(150), unique=True, nullable=False, comment='電子郵件地址')
    # 密碼哈希值，使用Werkzeug的generate_password_hash進行加密儲存
    password = db.Column(db.String(150), nullable=False, comment='加密後的密碼哈希值')
    
    # === 校區和角色資訊 ===
    # 校區資訊，支援銘傳大學五個校區：
    # - 桃園校區（主校區）
    # - 台北校區（台北市中正區）
    # - 基河校區（台北市士林區）
    # - 金門校區（金門縣金沙鎮）
    # - 美國校區（美國加州）
    campus = db.Column(db.String(50), nullable=False, comment='所屬校區')
    # 用戶角色：buyer（買家）或seller（賣家），預設為買家
    # 用戶可以透過toggle_role方法切換角色
    role = db.Column(db.String(10), default='buyer', comment='用戶角色')
    
    # === 關聯關係定義 ===
    # 一對多關係：用戶擁有的書籍列表
    # backref='owner'：在Book模型中創建反向引用，可透過book.owner訪問書籍擁有者
    # lazy=True：延遲載入，只有在訪問時才從資料庫載入相關數據
    books = db.relationship('Book', backref='owner', lazy=True)

    def set_password(self, password):
        """
        設置用戶密碼
        
        將明文密碼轉換為安全的哈希值進行存儲，使用werkzeug的密碼哈希功能。
        
        參數:
            password (str): 明文密碼
        """
        self.password = generate_password_hash(password)

    def check_password(self, password):
        """
        驗證用戶密碼
        
        檢查提供的明文密碼是否與存儲的哈希值匹配。
        
        參數:
            password (str): 要驗證的明文密碼
            
        返回:
            bool: 密碼正確返回True，否則返回False
        """
        return check_password_hash(self.password, password)
        
    def toggle_role(self):
        """
        切換用戶角色
        
        在買家（buyer）和賣家（seller）角色之間切換。
        
        返回:
            str: 切換後的新角色
        """
        if self.role == 'buyer':
            self.role = 'seller'
        else:
            self.role = 'buyer'
        return self.role

    def __repr__(self):
        """用戶對象的字符串表示"""
        return f'<User {self.username}>'

class Book(db.Model):
    """
    書籍模型類
    
    管理平台上的書籍信息，包括基本資料、銷售狀態、分類等。
    
    屬性:
        id (int): 書籍唯一識別碼，主鍵
        title (str): 書籍標題
        author (str): 作者
        price (float): 價格
        description (str): 書籍描述
        is_sold (bool): 是否已售出
        sale_status (str): 銷售狀態（available/pending/sold）
        campus (str): 所在校區
        image_filename (str): 圖片檔案名
        user_id (int): 擁有者ID，外鍵
        category (str): 書籍分類
        subject (str): 學科
        grade_level (str): 年級
        isbn (str): ISBN號碼
        publisher (str): 出版社
        condition (str): 書籍狀況
    """
    __tablename__ = 'book'
    
    # 書籍ID，主鍵
    id = db.Column(db.Integer, primary_key=True)
    # 書籍標題，不能為空
    title = db.Column(db.String(200), nullable=False)
    # 作者，不能為空
    author = db.Column(db.String(200), nullable=False)
    # 價格，不能為空
    price = db.Column(db.Float, nullable=False)
    # 書籍描述，可選
    description = db.Column(db.Text, nullable=True)
    # 是否已售出，預設為False
    is_sold = db.Column(db.Boolean, default=False)
    # 銷售狀態：available（可購買）、pending（待確認）、sold（已售出）
    sale_status = db.Column(db.String(20), default='available')
    # 所在校區，必須與用戶校區匹配
    campus = db.Column(db.String(50), nullable=False)
    # 書籍圖片檔案名，可選
    image_filename = db.Column(db.String(200), nullable=True)
    # 書籍擁有者ID，外鍵關聯到User表
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    
    # 書籍詳細分類信息
    category = db.Column(db.String(50), nullable=True)  # 書籍分類（教科書、參考書等）
    subject = db.Column(db.String(100), nullable=True)  # 學科（資訊工程、企業管理等）
    grade_level = db.Column(db.String(20), nullable=True)  # 年級（大一、大二等）
    isbn = db.Column(db.String(20), nullable=True)  # 國際標準書號
    publisher = db.Column(db.String(100), nullable=True)  # 出版社
    condition = db.Column(db.String(50), nullable=True)  # 書籍狀況（全新、良好、普通等）
    
    # 與Comment模型的一對多關係，支援級聯刪除
    comments = db.relationship('Comment', backref='book', lazy=True, cascade='all, delete-orphan')
    # 與BookImage模型的一對多關係，支援級聯刪除（多圖）
    images = db.relationship('BookImage', backref='book', lazy=True, cascade='all, delete-orphan')

    def __repr__(self):
        """書籍對象的字符串表示"""
        return f'<Book {self.title}>'

class Comment(db.Model):
    """
    留言模型類
    
    管理書籍頁面的留言和回覆功能，支援樹狀結構的留言系統。
    
    屬性:
        id (int): 留言唯一識別碼，主鍵
        content (str): 留言內容
        timestamp (datetime): 留言時間
        user_id (int): 留言者ID，外鍵
        book_id (int): 書籍ID，外鍵
        parent_id (int): 父留言ID，用於回覆功能
    """
    __tablename__ = 'comment'
    
    # 留言ID，主鍵
    id = db.Column(db.Integer, primary_key=True)
    # 留言內容，不能為空
    content = db.Column(db.Text, nullable=False)
    # 留言時間戳，自動設置為當前時間
    timestamp = db.Column(db.DateTime, default=db.func.current_timestamp())
    # 留言者ID，外鍵關聯到User表
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    # 書籍ID，外鍵關聯到Book表
    book_id = db.Column(db.Integer, db.ForeignKey('book.id'), nullable=False)
    # 父留言ID，用於實現回覆功能，可選
    parent_id = db.Column(db.Integer, db.ForeignKey('comment.id'), nullable=True)
    
    # 與User模型的關係
    user = db.relationship('User', backref='comments')
    # 自關聯關係，實現留言回覆功能
    replies = db.relationship('Comment', backref=db.backref('parent', remote_side=[id]), lazy=True)

    def __repr__(self):
        """留言對象的字符串表示"""
        return f'<Comment {self.id}: {self.content[:50]}...>'

class Favorite(db.Model):
    """
    收藏模型類
    
    管理用戶對書籍的收藏功能，每個用戶對每本書只能收藏一次。
    
    屬性:
        id (int): 收藏記錄唯一識別碼，主鍵
        user_id (int): 用戶ID，外鍵
        book_id (int): 書籍ID，外鍵
        timestamp (datetime): 收藏時間
    """
    __tablename__ = 'favorite'
    
    # 收藏記錄ID，主鍵
    id = db.Column(db.Integer, primary_key=True)
    # 用戶ID，外鍵關聯到User表
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    # 書籍ID，外鍵關聯到Book表
    book_id = db.Column(db.Integer, db.ForeignKey('book.id'), nullable=False)
    # 收藏時間戳
    timestamp = db.Column(db.DateTime, default=db.func.current_timestamp())
    
    # 關係定義
    user = db.relationship('User', backref='favorites')
    book = db.relationship('Book', backref='favorited_by')
    
    # 唯一約束：每個用戶對每本書只能收藏一次
    __table_args__ = (db.UniqueConstraint('user_id', 'book_id', name='unique_user_book_favorite'),)

    def __repr__(self):
        """收藏對象的字符串表示"""
        return f'<Favorite User:{self.user_id} Book:{self.book_id}>'

class BookList(db.Model):
    """
    書單模型類
    
    管理用戶創建的書單，可以是公開或私人的書籍收集。
    
    屬性:
        id (int): 書單唯一識別碼，主鍵
        name (str): 書單名稱
        description (str): 書單描述
        user_id (int): 創建者ID，外鍵
        is_public (bool): 是否公開
        timestamp (datetime): 創建時間
    """
    __tablename__ = 'book_list'
    
    # 書單ID，主鍵
    id = db.Column(db.Integer, primary_key=True)
    # 書單名稱，不能為空
    name = db.Column(db.String(100), nullable=False)
    # 書單描述，可選
    description = db.Column(db.Text, nullable=True)
    # 創建者ID，外鍵關聯到User表
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    # 是否公開，預設為私人
    is_public = db.Column(db.Boolean, default=False)
    # 創建時間戳
    timestamp = db.Column(db.DateTime, default=db.func.current_timestamp())
    
    # 與User模型的關係
    user = db.relationship('User', backref='book_lists')

    def __repr__(self):
        """書單對象的字符串表示"""
        return f'<BookList {self.name}>'

class BookListItem(db.Model):
    """
    書單項目模型類
    
    管理書單中的具體書籍項目，建立書單與書籍的多對多關係。
    
    屬性:
        id (int): 項目唯一識別碼，主鍵
        book_list_id (int): 書單ID，外鍵
        book_id (int): 書籍ID，外鍵
        timestamp (datetime): 添加時間
        note (str): 備註
    """
    __tablename__ = 'book_list_item'
    
    # 項目ID，主鍵
    id = db.Column(db.Integer, primary_key=True)
    # 書單ID，外鍵關聯到BookList表
    book_list_id = db.Column(db.Integer, db.ForeignKey('book_list.id'), nullable=False)
    # 書籍ID，外鍵關聯到Book表
    book_id = db.Column(db.Integer, db.ForeignKey('book.id'), nullable=False)
    # 添加時間戳
    timestamp = db.Column(db.DateTime, default=db.func.current_timestamp())
    # 個人備註，可選
    note = db.Column(db.Text, nullable=True)
    
    # 關係定義
    book_list = db.relationship('BookList', backref='items')
    book = db.relationship('Book', backref='in_lists')
    
    # 唯一約束：每個書單中每本書只能添加一次
    __table_args__ = (db.UniqueConstraint('book_list_id', 'book_id', name='unique_list_book'),)

    def __repr__(self):
        """書單項目對象的字符串表示"""
        return f'<BookListItem List:{self.book_list_id} Book:{self.book_id}>'

class Notification(db.Model):
    """
    通知模型類
    
    管理系統通知功能，包括交易通知、系統消息等。
    
    屬性:
        id (int): 通知唯一識別碼，主鍵
        user_id (int): 接收者ID，外鍵
        message (str): 通知消息
        type (str): 通知類型
        related_id (int): 相關對象ID
        is_read (bool): 是否已讀
        timestamp (datetime): 通知時間
    """
    __tablename__ = 'notification'
    
    # 通知ID，主鍵
    id = db.Column(db.Integer, primary_key=True)
    # 接收者ID，外鍵關聯到User表
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    # 通知消息內容
    message = db.Column(db.String(255), nullable=False)
    # 通知類型（purchase、exchange、system等）
    type = db.Column(db.String(50), nullable=False)
    # 相關對象ID（如書籍ID、交易ID等）
    related_id = db.Column(db.Integer, nullable=True)
    # 是否已讀，預設為未讀
    is_read = db.Column(db.Boolean, default=False)
    # 通知時間戳
    timestamp = db.Column(db.DateTime, default=db.func.current_timestamp())
    
    # 與User模型的關係
    user = db.relationship('User', backref='notifications')

    def __repr__(self):
        """通知對象的字符串表示"""
        return f'<Notification {self.id}: {self.message[:30]}...>'

class ExchangeProposal(db.Model):
    """
    交換提議模型類
    
    管理用戶之間的書籍交換提議，包括提議狀態和相關信息。
    
    屬性:
        id (int): 提議唯一識別碼，主鍵
        proposer_id (int): 提議者ID，外鍵
        owner_id (int): 書籍擁有者ID，外鍵
        wanted_book_id (int): 想要的書籍ID，外鍵
        offered_book_id (int): 提供的書籍ID，外鍵
        message (str): 交換留言
        status (str): 提議狀態（pending/accepted/rejected/completed）
        timestamp (datetime): 提議時間
        response_timestamp (datetime): 回應時間
    """
    __tablename__ = 'exchange_proposal'
    
    id = db.Column(db.Integer, primary_key=True)
    proposer_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)  # 提議者
    owner_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)     # 書籍擁有者
    wanted_book_id = db.Column(db.Integer, db.ForeignKey('book.id'), nullable=False)  # 想要的書籍
    offered_book_id = db.Column(db.Integer, db.ForeignKey('book.id'), nullable=False) # 提供的書籍
    message = db.Column(db.Text)  # 交換留言
    status = db.Column(db.String(20), default='pending')  # pending, accepted, rejected, completed
    timestamp = db.Column(db.DateTime, default=db.func.current_timestamp())
    response_timestamp = db.Column(db.DateTime)  # 回應時間
    
    # 關係定義，使用foreign_keys明確指定外鍵
    proposer = db.relationship('User', foreign_keys=[proposer_id], backref='sent_proposals')
    owner = db.relationship('User', foreign_keys=[owner_id], backref='received_proposals')
    wanted_book = db.relationship('Book', foreign_keys=[wanted_book_id], backref='exchange_requests')
    offered_book = db.relationship('Book', foreign_keys=[offered_book_id], backref='exchange_offers')

    def __repr__(self):
        """交換提議對象的字符串表示"""
        return f'<ExchangeProposal {self.id}: {self.status}>'

class ExchangeHistory(db.Model):
    """
    交換歷史模型類
    
    記錄已完成的書籍交換歷史，包括雙方評價。
    
    屬性:
        id (int): 歷史記錄唯一識別碼，主鍵
        proposal_id (int): 原提議ID，外鍵
        user1_id (int): 用戶1 ID，外鍵
        user2_id (int): 用戶2 ID，外鍵
        book1_id (int): 書籍1 ID，外鍵
        book2_id (int): 書籍2 ID，外鍵
        exchange_date (datetime): 交換日期
        rating1 (int): 用戶1對用戶2的評分
        rating2 (int): 用戶2對用戶1的評分
        comment1 (str): 用戶1的評價
        comment2 (str): 用戶2的評價
    """
    __tablename__ = 'exchange_history'
    
    id = db.Column(db.Integer, primary_key=True)
    proposal_id = db.Column(db.Integer, db.ForeignKey('exchange_proposal.id'), nullable=False)
    user1_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    user2_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    book1_id = db.Column(db.Integer, db.ForeignKey('book.id'), nullable=False)
    book2_id = db.Column(db.Integer, db.ForeignKey('book.id'), nullable=False)
    exchange_date = db.Column(db.DateTime, default=db.func.current_timestamp())
    rating1 = db.Column(db.Integer)  # user1對user2的評分（1-5星）
    rating2 = db.Column(db.Integer)  # user2對user1的評分（1-5星）
    comment1 = db.Column(db.Text)    # user1的評價
    comment2 = db.Column(db.Text)    # user2的評價
    
    # 關係定義
    proposal = db.relationship('ExchangeProposal', backref='history')
    user1 = db.relationship('User', foreign_keys=[user1_id])
    user2 = db.relationship('User', foreign_keys=[user2_id])
    book1 = db.relationship('Book', foreign_keys=[book1_id])
    book2 = db.relationship('Book', foreign_keys=[book2_id])

    def __repr__(self):
        """交換歷史對象的字符串表示"""
        return f'<ExchangeHistory {self.id}: Users {self.user1_id}<->{self.user2_id}>'


# 定義拍賣模型
class BookAuction(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    book_id = db.Column(db.Integer, db.ForeignKey('book.id'), nullable=False)
    seller_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    starting_price = db.Column(db.Float, nullable=False)
    current_price = db.Column(db.Float, nullable=False)
    reserve_price = db.Column(db.Float, nullable=True)  # 保留價
    start_time = db.Column(db.DateTime, default=db.func.current_timestamp())
    end_time = db.Column(db.DateTime, nullable=False)
    status = db.Column(db.String(20), default='active')  # 'active', 'ended', 'cancelled'
    winner_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True)
    
    # 與User模型的一對一關係
    book = db.relationship('Book', backref='auctions')
    seller = db.relationship('User', foreign_keys=[seller_id], backref='auction_books')
    winner = db.relationship('User', foreign_keys=[winner_id], backref='won_auctions')


# 定義競標記錄模型
class AuctionBid(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    auction_id = db.Column(db.Integer, db.ForeignKey('book_auction.id'), nullable=False)
    bidder_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    bid_amount = db.Column(db.Float, nullable=False)
    timestamp = db.Column(db.DateTime, default=db.func.current_timestamp())
    is_winning = db.Column(db.Boolean, default=False)  # 是否為當前最高出價
    
    # 與User模型的一對一關係
    auction = db.relationship('BookAuction', backref='bids')
    bidder = db.relationship('User', backref='bids')


# 書籍多圖模型
class BookImage(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    book_id = db.Column(db.Integer, db.ForeignKey('book.id'), nullable=False)
    filename = db.Column(db.String(200), nullable=False)
    uploaded_at = db.Column(db.DateTime, default=db.func.current_timestamp())

    def __repr__(self):
        return f'<BookImage {self.filename} for Book {self.book_id}>'


# 定義購買請求模型
class PurchaseRequest(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    book_id = db.Column(db.Integer, db.ForeignKey('book.id'), nullable=False)
    buyer_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    seller_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    status = db.Column(db.String(20), default='pending')  # pending, confirmed, rejected, completed
    request_time = db.Column(db.DateTime, default=db.func.current_timestamp())
    response_time = db.Column(db.DateTime, nullable=True)
    message = db.Column(db.Text, nullable=True)  # 買家留言
    seller_note = db.Column(db.Text, nullable=True)  # 賣家備註
    
    # 與User模型的一對一關係
    book = db.relationship('Book', backref='purchase_requests')
    buyer = db.relationship('User', foreign_keys=[buyer_id], backref='sent_purchase_requests')
    seller = db.relationship('User', foreign_keys=[seller_id], backref='received_purchase_requests')
    
    def __repr__(self):
        return f'<PurchaseRequest {self.id}: Book {self.book_id} by User {self.buyer_id}>'