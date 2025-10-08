# 銘傳二手書交易平台

## 📚 項目簡介

銘傳二手書交易平台是一個專為銘傳大學學生設計的二手書交易系統，支援五個校區（桃園、台北、基河、金門、美國）的學生進行便捷的二手書買賣交易。

### 🎯 主要功能

- **用戶管理**：註冊、登入、個人資料管理
- **書籍管理**：新增、編輯、刪除、搜尋書籍
- **交易功能**：購買請求、價格協商、交易記錄
- **互動功能**：留言評論、收藏書籍、書單管理
- **校區支援**：支援五個校區的獨立交易
- **分類系統**：按學院、系所、年級分類書籍

### 🏫 支援校區

- **桃園校區**：主校區，位於桃園市中壢區
- **台北校區**：位於台北市中正區，鄰近台北車站
- **基河校區**：位於台北市士林區，靠近士林夜市
- **金門校區**：位於金門縣金沙鎮
- **美國校區**：位於美國加州

## 🛠️ 技術架構

### 後端技術
- **Flask 2.3.3**：Python Web框架
- **SQLAlchemy**：ORM資料庫操作
- **Flask-Login**：用戶認證管理
- **Flask-WTF**：表單處理和CSRF保護
- **SQLite**：輕量級資料庫（開發環境）

### 前端技術
- **Bootstrap 5**：響應式UI框架
- **HTML5/CSS3**：現代網頁標準
- **JavaScript**：互動功能
- **Font Awesome**：圖標庫

### 開發工具
- **Python 3.8+**：程式語言
- **Pillow**：圖片處理
- **Werkzeug**：WSGI工具庫

## 📦 安裝指南

### 環境需求
- Python 3.8 或更高版本
- pip 套件管理器

### 安裝步驟

1. **克隆專案**
   ```bash
   git clone https://github.com/your-username/secondhand_books2.git
   cd secondhand_books2
   ```

2. **創建虛擬環境**
   ```bash
   python -m venv venv
   
   # Windows
   venv\Scripts\activate
   
   # macOS/Linux
   source venv/bin/activate
   ```

3. **安裝依賴套件**
   ```bash
   pip install -r requirements.txt
   ```

4. **初始化資料庫**
   ```bash
   python app.py
   ```
   首次運行會自動創建資料庫表格

5. **啟動應用程式**
   ```bash
   python app.py
   ```
   應用程式將在 `http://localhost:5000` 啟動

## 🚀 使用說明

### 用戶註冊與登入
1. 訪問首頁，點擊「註冊」按鈕
2. 填寫用戶名、電子郵件、密碼和校區資訊
3. 註冊成功後使用電子郵件和密碼登入

### 發布書籍
1. 登入後點擊「新增書籍」
2. 填寫書籍資訊：
   - 書名、作者、價格
   - 書籍狀況（全新到六成新以下）
   - 適用系所和年級
   - 書籍描述和圖片上傳
3. 選擇交易校區
4. 提交發布

### 搜尋與購買
1. 使用搜尋欄輸入關鍵字
2. 使用進階篩選功能縮小搜尋範圍
3. 瀏覽書籍詳情頁面
4. 發送購買請求或留言詢問

### 個人資料管理
1. 點擊右上角用戶名進入個人資料頁面
2. 查看個人統計資訊
3. 管理已發布的書籍
4. 查看交易記錄

## 📁 專案結構

```
secondhand_books2/
├── app.py                 # 主應用程式入口
├── config.py             # 應用程式配置
├── model.py              # 資料庫模型定義
├── routes.py             # 路由處理函數
├── forms.py              # 表單定義
├── requirements.txt      # Python依賴套件
├── static/               # 靜態資源
│   ├── css/
│   │   └── style.css    # 主要樣式文件
│   ├── js/              # JavaScript文件
│   └── uploads/         # 上傳圖片儲存
├── templates/           # HTML模板
│   ├── base.html       # 基礎模板
│   ├── index.html      # 首頁模板
│   ├── profile.html    # 個人資料頁面
│   └── ...             # 其他頁面模板
└── README.md           # 專案說明文件
```

## 🎨 設計特色

### 視覺設計
- **現代化UI**：採用Bootstrap 5響應式設計
- **品牌色彩**：藍紫色漸層主題，符合學術氛圍
- **卡片式佈局**：清晰的資訊層次和視覺焦點
- **動畫效果**：流暢的懸停和過渡動畫

### 用戶體驗
- **直觀導航**：清晰的導航結構和麵包屑
- **快速搜尋**：即時搜尋建議和進階篩選
- **響應式設計**：支援桌面、平板和手機設備
- **無障礙設計**：符合網頁無障礙標準

## 🔧 開發指南

### 資料庫模型
- **User**：用戶資訊管理
- **Book**：書籍資訊儲存
- **Comment**：留言評論系統
- **Favorite**：收藏功能
- **BookList**：書單管理
- **PurchaseRequest**：購買請求

### API端點
- `/`：首頁
- `/login`：用戶登入
- `/register`：用戶註冊
- `/profile`：個人資料
- `/add_book`：新增書籍
- `/search`：搜尋書籍
- `/book/<id>`：書籍詳情

### 配置說明
- 開發環境使用SQLite資料庫
- 生產環境建議使用PostgreSQL或MySQL
- 圖片上傳儲存在`static/uploads/`目錄
- 會話密鑰需要在生產環境中更換

## 🚀 部署指南

### 生產環境部署
1. 設定環境變數
2. 更換資料庫為PostgreSQL或MySQL
3. 配置反向代理（Nginx）
4. 使用WSGI伺服器（Gunicorn）
5. 設定SSL憑證

### Docker部署
```dockerfile
FROM python:3.9-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
EXPOSE 5000
CMD ["python", "app.py"]
```

## 🤝 貢獻指南

歡迎提交Issue和Pull Request來改善這個專案！

### 開發流程
1. Fork專案
2. 創建功能分支
3. 提交變更
4. 發送Pull Request

### 程式碼規範
- 遵循PEP 8 Python編碼規範
- 添加適當的註解和文檔
- 確保程式碼品質

## 📄 授權條款

本專案採用MIT授權條款，詳見LICENSE文件。

## 📞 聯絡資訊

- **開發團隊**：銘傳大學資訊工程學系
- **專案維護**：[GitHub Issues](https://github.com/your-username/secondhand_books2/issues)
- **技術支援**：請透過GitHub Issues回報問題

## 🔄 版本歷史

### v1.0.0 (2025/01/21)
- 初始版本發布
- 基本交易功能完成
- 支援五個校區
- 用戶認證系統
- 書籍管理功能
- 搜尋和篩選功能

---

**銘傳二手書交易平台** - 讓知識傳承，讓學習更經濟！ 📚✨