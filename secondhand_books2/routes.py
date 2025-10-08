# -*- coding: utf-8 -*-
"""
銘傳二手書交易平台 - 路由處理
============================

定義所有網頁路由和業務邏輯處理

作者：銘傳大學資訊管理學系
版本：1.0
創建日期：2025/10/4
"""

# 導入Flask核心功能
from flask import render_template, redirect, url_for, flash, request, jsonify
# 導入用戶認證相關功能
from flask_login import login_user, current_user, logout_user, login_required
# 導入密碼加密工具
from werkzeug.security import generate_password_hash, check_password_hash
# 導入安全檔案名處理工具
from werkzeug.utils import secure_filename
# 導入資料庫模型
from model import db, User, Book, Comment, Notification, Favorite, BookList, BookListItem, ExchangeProposal, ExchangeHistory, BookAuction, AuctionBid, PurchaseRequest, BookImage
# 導入表單類
from forms import LoginForm, RegisterForm, AddBookForm, SearchForm, CommentForm
# 導入操作系統相關功能
import os
# 導入日期時間處理
from datetime import datetime

def init_routes(app):
    """初始化所有路由"""
    
    @app.route('/', methods=['GET', 'POST'])
    @app.route('/index', methods=['GET', 'POST'])
    def index():
        """
        首頁路由處理函數
        
        顯示所有可用的二手書籍，支持搜尋和篩選功能
        
        Returns:
            str: 渲染後的首頁HTML模板
        """
        try:
            # 創建搜尋表單實例
            form = SearchForm()
            
            # 獲取篩選參數
            search_query = request.args.get('search', '')
            category_filter = request.args.get('category', '')
            subject_filter = request.args.get('subject', '')
            condition_filter = request.args.get('condition', '')
            campus_filter = request.args.get('campus', '')
            sort_by = request.args.get('sort', 'newest')
            
            # 基礎查詢：獲取所有未售出的書籍
            query = Book.query.filter(Book.is_sold == False)
            
            # 搜尋功能
            if search_query:
                query = query.filter(
                    db.or_(
                        Book.title.contains(search_query),
                        Book.author.contains(search_query),
                        Book.description.contains(search_query)
                    )
                )
            
            # 分類篩選
            if category_filter:
                query = query.filter(Book.category == category_filter)
            
            # 科目篩選
            if subject_filter:
                query = query.filter(Book.subject == subject_filter)
            
            # 狀況篩選
            if condition_filter:
                query = query.filter(Book.condition == condition_filter)
            
            # 校區篩選
            if campus_filter:
                query = query.filter(Book.campus == campus_filter)
            
            # 排序功能
            if sort_by == 'price_low':
                query = query.order_by(Book.price.asc())
            elif sort_by == 'price_high':
                query = query.order_by(Book.price.desc())
            elif sort_by == 'oldest':
                query = query.order_by(Book.id.asc())
            else:  # newest (default)
                query = query.order_by(Book.id.desc())
            
            # 執行查詢
            books = query.all()
            
            return render_template('index.html', books=books, form=form)
        except Exception as e:
            # 如果出錯，返回空列表
            form = SearchForm()
            books = []
            return render_template('index.html', books=books, form=form)
        
    @app.route('/toggle_role')
    @login_required
    def toggle_role():
        """
        切換用戶角色路由
        
        允許用戶在買家和賣家角色之間切換
        
        Returns:
            redirect: 重定向到首頁
        """
        # 切換當前用戶的角色
        new_role = current_user.toggle_role()
        # 提交數據庫變更
        db.session.commit()
        # 顯示角色切換成功消息
        if new_role == 'buyer':
            flash('您的角色已切換為：買家')
        else:
            flash('您的角色已切換為：賣家')
        # 重定向到首頁
        return redirect(url_for('index'))
    
    @app.route('/purchase_requests')
    @login_required
    def purchase_requests():
        """
        購買請求管理路由
        
        賣家查看收到的購買請求，支持狀態篩選和分頁
        
        Returns:
            str: 渲染後的購買請求管理頁面
        """
        page = request.args.get('page', 1, type=int)
        status_filter = request.args.get('status', 'pending')
        
        # 基礎查詢：當前用戶作為賣家收到的購買請求
        query = PurchaseRequest.query.filter_by(seller_id=current_user.id)
        
        # 狀態篩選
        if status_filter and status_filter != 'all':
            query = query.filter_by(status=status_filter)
        
        # 按時間倒序排列
        query = query.order_by(PurchaseRequest.request_time.desc())
        
        # 分頁
        requests = query.paginate(
            page=page, per_page=10, error_out=False
        )
        
        return render_template('purchase_requests.html', 
                             requests=requests, 
                             current_status=status_filter)
    
    @app.route('/confirm_purchase/<int:request_id>', methods=['POST'])
    @login_required
    def confirm_purchase(request_id):
        """
        確認購買請求路由
        
        賣家確認買家的購買請求，更新書籍狀態並通知相關用戶
        
        Args:
            request_id (int): 購買請求ID
            
        Returns:
            redirect: 重定向到購買請求管理頁面
        """
        purchase_request = PurchaseRequest.query.get_or_404(request_id)
        
        # 檢查權限
        if purchase_request.seller_id != current_user.id:
            flash('您沒有權限操作此購買請求！')
            return redirect(url_for('purchase_requests'))
        
        # 檢查請求狀態
        if purchase_request.status != 'pending':
            flash('此購買請求已被處理！')
            return redirect(url_for('purchase_requests'))
        
        # 確認購買
        purchase_request.status = 'confirmed'
        purchase_request.response_time = datetime.utcnow()
        
        # 更新書籍狀態為已售出
        book = purchase_request.book
        book.is_sold = True
        book.sale_status = 'sold'
        
        # 拒絕其他待處理的購買請求
        other_requests = PurchaseRequest.query.filter_by(
            book_id=book.id,
            status='pending'
        ).filter(PurchaseRequest.id != request_id).all()
        
        for req in other_requests:
            req.status = 'rejected'
            req.response_time = datetime.utcnow()
            # 通知被拒絕的買家
            create_notification(
                user_id=req.buyer_id,
                message=f'很抱歉，您對書籍「{book.title}」的購買請求已被拒絕，因為書籍已售給其他買家。',
                book_id=book.id,
                notification_type='purchase_rejected',
                related_id=req.id
            )
        
        db.session.commit()
        
        # 通知買家購買成功
        create_notification(
            user_id=purchase_request.buyer_id,
            message=f'恭喜！您對書籍「{book.title}」的購買請求已被確認！請聯繫賣家安排取書事宜。',
            book_id=book.id,
            notification_type='purchase_confirmed',
            related_id=purchase_request.id
        )
        
        flash(f'已確認 {purchase_request.buyer.username} 的購買請求！')
        return redirect(url_for('purchase_requests'))
    
    @app.route('/reject_purchase/<int:request_id>', methods=['POST'])
    @login_required
    def reject_purchase(request_id):
        """
        拒絕購買請求路由
        
        賣家拒絕買家的購買請求並通知買家
        
        Args:
            request_id (int): 購買請求ID
            
        Returns:
            redirect: 重定向到購買請求管理頁面
        """
        purchase_request = PurchaseRequest.query.get_or_404(request_id)
        
        # 檢查權限
        if purchase_request.seller_id != current_user.id:
            flash('您沒有權限操作此購買請求！')
            return redirect(url_for('purchase_requests'))
        
        # 檢查請求狀態
        if purchase_request.status != 'pending':
            flash('此購買請求已被處理！')
            return redirect(url_for('purchase_requests'))
        
        # 拒絕購買
        purchase_request.status = 'rejected'
        purchase_request.response_time = datetime.utcnow()
        
        # 檢查是否還有其他待處理的請求
        book = purchase_request.book
        other_pending = PurchaseRequest.query.filter_by(
            book_id=book.id,
            status='pending'
        ).filter(PurchaseRequest.id != request_id).count()
        
        # 如果沒有其他待處理請求，恢復書籍為可售狀態
        if other_pending == 0:
            book.sale_status = 'available'
        
        db.session.commit()
        
        # 通知買家請求被拒絕
        create_notification(
            user_id=purchase_request.buyer_id,
            message=f'很抱歉，您對書籍「{book.title}」的購買請求已被拒絕。',
            book_id=book.id,
            notification_type='purchase_rejected',
            related_id=purchase_request.id
        )
        
        flash(f'已拒絕 {purchase_request.buyer.username} 的購買請求！')
        return redirect(url_for('purchase_requests'))

    # 拍賣功能路由
    # 創建拍賣
    @app.route('/create_auction/<int:book_id>', methods=['GET', 'POST'])
    @login_required
    def create_auction(book_id):
        book = Book.query.get_or_404(book_id)
        
        # 檢查書籍是否屬於當前用戶
        if book.user_id != current_user.id:
            flash('您只能為自己的書籍創建拍賣！')
            return redirect(url_for('book_detail', book_id=book_id))
        
        # 檢查書籍是否已售出
        if book.is_sold:
            flash('此書籍已售出，無法創建拍賣！')
            return redirect(url_for('book_detail', book_id=book_id))
        
        # 檢查是否已有進行中的拍賣
        existing_auction = BookAuction.query.filter_by(book_id=book_id, status='active').first()
        if existing_auction:
            flash('此書籍已有進行中的拍賣！')
            return redirect(url_for('auction_detail', auction_id=existing_auction.id))
        
        if request.method == 'POST':
            starting_price = float(request.form.get('starting_price', 0))
            reserve_price = request.form.get('reserve_price')
            duration_hours = int(request.form.get('duration_hours', 24))
            
            if starting_price <= 0:
                flash('起標價格必須大於0！')
                return render_template('create_auction.html', book=book)
            
            # 計算結束時間
            from datetime import timedelta
            end_time = datetime.utcnow() + timedelta(hours=duration_hours)
            
            # 創建拍賣
            auction = BookAuction(
                book_id=book_id,
                seller_id=current_user.id,
                starting_price=starting_price,
                current_price=starting_price,
                reserve_price=float(reserve_price) if reserve_price else None,
                end_time=end_time
            )
            
            db.session.add(auction)
            db.session.commit()
            
            flash(f'拍賣「{book.title}」創建成功！')
            return redirect(url_for('auction_detail', auction_id=auction.id))
        
        return render_template('create_auction.html', book=book)
    
    # 拍賣詳情
    @app.route('/auction/<int:auction_id>')
    @login_required
    def auction_detail(auction_id):
        auction = BookAuction.query.get_or_404(auction_id)
        
        # 檢查拍賣是否已結束
        if auction.status == 'active' and datetime.utcnow() > auction.end_time:
            auction.status = 'ended'
            
            # 找出最高出價者
            highest_bid = AuctionBid.query.filter_by(auction_id=auction_id).order_by(AuctionBid.bid_amount.desc()).first()
            if highest_bid and (not auction.reserve_price or highest_bid.bid_amount >= auction.reserve_price):
                auction.winner_id = highest_bid.bidder_id
                auction.book.is_sold = True
                
                # 發送通知給獲勝者
                create_notification(
                    user_id=highest_bid.bidder_id,
                    message=f'恭喜！您贏得了「{auction.book.title}」的拍賣！成交價格：${highest_bid.bid_amount}',
                    book_id=auction.book_id,
                    notification_type='auction_won',
                    related_id=auction.id
                )
                
                # 發送通知給賣家
                create_notification(
                    user_id=auction.seller_id,
                    message=f'您的書籍「{auction.book.title}」拍賣已結束，成交價格：${highest_bid.bid_amount}',
                    book_id=auction.book_id,
                    notification_type='auction_sold',
                    related_id=auction.id
                )
                
                # 通知所有未獲勝的競標者
                losing_bidders = db.session.query(AuctionBid.bidder_id).filter(
                    AuctionBid.auction_id == auction_id,
                    AuctionBid.bidder_id != highest_bid.bidder_id
                ).distinct().all()
                
                for bidder_tuple in losing_bidders:
                    bidder_id = bidder_tuple[0]
                    create_notification(
                        user_id=bidder_id,
                        message=f'您參與的拍賣「{auction.book.title}」已結束，成交價格：${highest_bid.bid_amount}',
                        book_id=auction.book_id,
                        notification_type='auction_ended',
                        related_id=auction.id
                    )
            
            db.session.commit()
        
        # 獲取所有出價記錄
        bids = AuctionBid.query.filter_by(auction_id=auction_id).order_by(AuctionBid.timestamp.desc()).all()
        
        # 檢查是否為AJAX請求
        if request.args.get('ajax') == '1':
            # 防止 AJAX 回應被快取
            response = jsonify({
                'current_price': auction.current_price,
                'bid_count': len(bids),
                'status': auction.status,
                'end_time': auction.end_time.isoformat()
            })
            response.headers['Cache-Control'] = 'no-store, no-cache, must-revalidate, max-age=0'
            response.headers['Pragma'] = 'no-cache'
            response.headers['Expires'] = '0'
            return response
        
        return render_template('auction_detail.html', auction=auction, bids=bids)
    
    # 出價
    @app.route('/place_bid/<int:auction_id>', methods=['POST'])
    @login_required
    def place_bid(auction_id):
        auction = BookAuction.query.get_or_404(auction_id)
        
        # 檢查拍賣狀態
        if auction.status != 'active':
            flash('此拍賣已結束！')
            return redirect(url_for('auction_detail', auction_id=auction_id))
        
        # 檢查拍賣是否已過期
        if datetime.utcnow() > auction.end_time:
            flash('拍賣時間已結束！')
            return redirect(url_for('auction_detail', auction_id=auction_id))
        
        # 檢查是否為自己的拍賣
        if auction.seller_id == current_user.id:
            flash('不能對自己的拍賣出價！')
            return redirect(url_for('auction_detail', auction_id=auction_id))
        
        bid_amount = float(request.form.get('bid_amount', 0))
        
        # 設定最小加價幅度（當前價格的5%，最少$1）
        min_increment = max(auction.current_price * 0.05, 1.0)
        min_required_bid = auction.current_price + min_increment
        
        # 檢查出價是否符合最小加價幅度
        if bid_amount < min_required_bid:
            flash(f'出價必須至少為 ${min_required_bid:.2f}（當前價格 + ${min_increment:.2f} 最小加價）！')
            return redirect(url_for('auction_detail', auction_id=auction_id))
        
        # 創建出價記錄
        bid = AuctionBid(
            auction_id=auction_id,
            bidder_id=current_user.id,
            bid_amount=bid_amount
        )
        
        # 更新拍賣當前價格
        auction.current_price = bid_amount
        
        # 自動延時功能：如果拍賣在最後5分鐘內有新出價，延長5分鐘
        from datetime import timedelta
        time_remaining = auction.end_time - datetime.utcnow()
        if time_remaining <= timedelta(minutes=5):
            auction.end_time = datetime.utcnow() + timedelta(minutes=5)
            flash(f'出價成功！由於在最後5分鐘內出價，拍賣時間已延長5分鐘。當前價格：${bid_amount}')
        else:
            flash(f'出價成功！當前價格：${bid_amount}')
        
        db.session.add(bid)
        db.session.commit()
        
        # 發送通知給賣家
        create_notification(
            user_id=auction.seller_id,
            message=f'有人對您的書籍「{auction.book.title}」出價 ${bid_amount}！',
            book_id=auction.book_id,
            notification_type='auction_bid',
            related_id=auction.id
        )
        
        # 通知其他競標者（除了當前出價者）
        previous_bidders = db.session.query(AuctionBid.bidder_id).filter(
            AuctionBid.auction_id == auction_id,
            AuctionBid.bidder_id != current_user.id
        ).distinct().all()
        
        for bidder_tuple in previous_bidders:
            bidder_id = bidder_tuple[0]
            create_notification(
                user_id=bidder_id,
                message=f'您參與的拍賣「{auction.book.title}」有新的出價 ${bid_amount}，您已被超越！',
                book_id=auction.book_id,
                notification_type='auction_outbid',
                related_id=auction.id
            )
        
        return redirect(url_for('auction_detail', auction_id=auction_id))
    
    # 拍賣列表
    @app.route('/auctions')
    @login_required
    def auction_list():
        page = request.args.get('page', 1, type=int)
        status_filter = request.args.get('status', '')
        campus_filter = request.args.get('campus', '')
        search_query = request.args.get('search', '')
        sort_by = request.args.get('sort', 'end_time')
        
        # 基礎查詢
        query = BookAuction.query.join(Book)
        
        # 狀態篩選
        if status_filter == 'active':
            query = query.filter(BookAuction.status == 'active', BookAuction.end_time > datetime.utcnow())
        elif status_filter == 'ended':
            query = query.filter(BookAuction.status == 'ended')
        elif status_filter == 'all':
            pass  # 顯示所有狀態
        else:
            # 預設只顯示進行中的拍賣
            query = query.filter(BookAuction.status == 'active', BookAuction.end_time > datetime.utcnow())
        
        # 校區篩選功能
        # 允許用戶根據校區篩選拍賣書籍，支援五個校區：桃園、台北、基河、金門、美國
        if campus_filter:
            query = query.filter(Book.campus == campus_filter)
        
        # 搜索功能
        if search_query:
            query = query.filter(
                db.or_(
                    Book.title.contains(search_query),
                    Book.author.contains(search_query),
                    Book.subject.contains(search_query)
                )
            )
        
        # 排序
        if sort_by == 'price_asc':
            query = query.order_by(BookAuction.current_price.asc())
        elif sort_by == 'price_desc':
            query = query.order_by(BookAuction.current_price.desc())
        elif sort_by == 'end_time':
            query = query.order_by(BookAuction.end_time.asc())
        elif sort_by == 'start_time':
            query = query.order_by(BookAuction.start_time.desc())
        else:
            query = query.order_by(BookAuction.end_time.asc())
        
        # 分頁
        auctions = query.paginate(
            page=page, per_page=12, error_out=False
        )
        
        # 獲取校區選項，從資料庫中取得所有不重複的校區名稱
        # 用於拍賣列表頁面的校區篩選下拉選單
        campus_options = db.session.query(Book.campus).distinct().filter(Book.campus.isnot(None)).all()
        campus_list = [campus[0] for campus in campus_options]
        
        return render_template('auction_list.html', 
                             auctions=auctions, 
                             campus_list=campus_list,
                             current_status=status_filter,
                             current_campus=campus_filter,
                             current_search=search_query,
                             current_sort=sort_by)
    
    # 我的拍賣
    @app.route('/my_auctions')
    @login_required
    def my_auctions():
        page = request.args.get('page', 1, type=int)
        tab = request.args.get('tab', 'my_auctions')  # 'my_auctions' 或 'participated'
        
        if tab == 'participated':
            # 獲取當前用戶參與的拍賣（通過出價記錄）
            participated_auction_ids = db.session.query(AuctionBid.auction_id).filter_by(bidder_id=current_user.id).distinct().subquery()
            auctions_query = BookAuction.query.filter(BookAuction.id.in_(participated_auction_ids)).order_by(BookAuction.start_time.desc())
            auctions = auctions_query.paginate(page=page, per_page=10, error_out=False)
            
            # 統計參與的拍賣
            active_participated = BookAuction.query.filter(
                BookAuction.id.in_(participated_auction_ids),
                BookAuction.status == 'active',
                BookAuction.end_time > datetime.utcnow()
            ).count()
            
            won_auctions = BookAuction.query.filter(
                BookAuction.winner_id == current_user.id
            ).count()
            
            total_participated = auctions_query.count()
            
            stats = {
                'active_count': active_participated,
                'won_count': won_auctions,
                'total_count': total_participated,
                'lost_count': total_participated - won_auctions - active_participated
            }
        else:
            # 獲取當前用戶創建的拍賣
            auctions_query = BookAuction.query.filter_by(seller_id=current_user.id).order_by(BookAuction.start_time.desc())
            auctions = auctions_query.paginate(page=page, per_page=10, error_out=False)
            
            # 統計我的拍賣
            active_count = BookAuction.query.filter_by(
                seller_id=current_user.id,
                status='active'
            ).filter(BookAuction.end_time > datetime.utcnow()).count()
            
            sold_count = BookAuction.query.filter_by(
                seller_id=current_user.id,
                status='ended'
            ).filter(BookAuction.winner_id.isnot(None)).count()
            
            unsold_count = BookAuction.query.filter_by(
                seller_id=current_user.id,
                status='ended'
            ).filter(BookAuction.winner_id.is_(None)).count()
            
            total_count = auctions_query.count()
            
            stats = {
                'active_count': active_count,
                'sold_count': sold_count,
                'unsold_count': unsold_count,
                'total_count': total_count
            }
        
        return render_template('my_auctions.html', 
                             auctions=auctions, 
                             stats=stats,
                             current_tab=tab)
    
    # 書籍交換相關路由
    
    # 提議交換書籍
    @app.route('/propose_exchange/<int:wanted_book_id>')
    @login_required
    def propose_exchange(wanted_book_id):
        wanted_book = Book.query.get_or_404(wanted_book_id)
        
        # 不能與自己交換
        if wanted_book.user_id == current_user.id:
            flash('不能與自己交換書籍！')
            return redirect(url_for('book_detail', book_id=wanted_book_id))
        
        # 獲取當前用戶可用於交換的書籍（未售出的）
        available_books = Book.query.filter_by(user_id=current_user.id, is_sold=False).all()
        
        if not available_books:
            flash('您沒有可用於交換的書籍，請先上架一些書籍！')
            return redirect(url_for('add_book'))
        
        return render_template('propose_exchange.html', wanted_book=wanted_book, available_books=available_books)
    
    # 處理交換提議
    @app.route('/submit_exchange_proposal', methods=['POST'])
    @login_required
    def submit_exchange_proposal():
        wanted_book_id = request.form.get('wanted_book_id')
        offered_book_id = request.form.get('offered_book_id')
        message = request.form.get('message', '').strip()
        
        wanted_book = Book.query.get_or_404(wanted_book_id)
        offered_book = Book.query.get_or_404(offered_book_id)
        
        # 驗證書籍所有權
        if offered_book.user_id != current_user.id:
            flash('您只能用自己的書籍進行交換！')
            return redirect(url_for('index'))
        
        if wanted_book.user_id == current_user.id:
            flash('不能與自己交換書籍！')
            return redirect(url_for('index'))
        
        # 檢查是否已有相同的交換提議
        existing_proposal = ExchangeProposal.query.filter_by(
            proposer_id=current_user.id,
            wanted_book_id=wanted_book_id,
            offered_book_id=offered_book_id,
            status='pending'
        ).first()
        
        if existing_proposal:
            flash('您已經對這本書提出過交換提議，請等待回覆！')
            return redirect(url_for('book_detail', book_id=wanted_book_id))
        
        # 創建交換提議
        proposal = ExchangeProposal(
            proposer_id=current_user.id,
            owner_id=wanted_book.user_id,
            wanted_book_id=wanted_book_id,
            offered_book_id=offered_book_id,
            message=message
        )
        
        db.session.add(proposal)
        db.session.commit()
        
        # 發送通知給書籍擁有者
        create_notification(
            user_id=wanted_book.user_id,
            message=f'{current_user.username} 想用「{offered_book.title}」交換您的「{wanted_book.title}」',
            book_id=wanted_book_id
        )
        
        flash(f'交換提議已發送！等待「{wanted_book.title}」的擁有者回覆。')
        return redirect(url_for('book_detail', book_id=wanted_book_id))
    
    # 查看交換提議列表
    @app.route('/exchange_proposals')
    @login_required
    def exchange_proposals():
        # 獲取收到的提議
        received_proposals = ExchangeProposal.query.filter_by(owner_id=current_user.id).order_by(ExchangeProposal.timestamp.desc()).all()
        
        # 獲取發出的提議
        sent_proposals = ExchangeProposal.query.filter_by(proposer_id=current_user.id).order_by(ExchangeProposal.timestamp.desc()).all()
        
        return render_template('exchange_proposals.html', received_proposals=received_proposals, sent_proposals=sent_proposals)
    
    # 回應交換提議
    @app.route('/respond_exchange/<int:proposal_id>/<action>')
    @login_required
    def respond_exchange(proposal_id, action):
        proposal = ExchangeProposal.query.get_or_404(proposal_id)
        
        # 檢查權限
        if proposal.owner_id != current_user.id:
            flash('您只能回應發給您的交換提議！')
            return redirect(url_for('exchange_proposals'))
        
        if proposal.status != 'pending':
            flash('此提議已經被處理過了！')
            return redirect(url_for('exchange_proposals'))
        
        if action == 'accept':
            proposal.status = 'accepted'
            proposal.response_timestamp = datetime.utcnow()
            
            # 標記兩本書為已售出（交換中）
            proposal.wanted_book.is_sold = True
            proposal.offered_book.is_sold = True
            
            # 創建交換歷史記錄
            exchange_history = ExchangeHistory(
                proposal_id=proposal.id,
                user1_id=proposal.proposer_id,
                user2_id=proposal.owner_id,
                book1_id=proposal.offered_book_id,
                book2_id=proposal.wanted_book_id
            )
            db.session.add(exchange_history)
            
            # 發送通知給提議者
            create_notification(
                user_id=proposal.proposer_id,
                message=f'您的交換提議被接受了！「{proposal.wanted_book.title}」的擁有者同意與您交換。',
                book_id=proposal.wanted_book_id
            )
            
            flash('交換提議已接受！請聯繫對方安排交換事宜。')
            
        elif action == 'reject':
            proposal.status = 'rejected'
            proposal.response_timestamp = datetime.utcnow()
            
            # 發送通知給提議者
            create_notification(
                user_id=proposal.proposer_id,
                message=f'很抱歉，您的交換提議被拒絕了。「{proposal.wanted_book.title}」的擁有者不同意交換。',
                book_id=proposal.wanted_book_id
            )
            
            flash('交換提議已拒絕。')
        
        db.session.commit()
        return redirect(url_for('exchange_proposals'))
    
    # 交換歷史記錄
    @app.route('/exchange_history')
    @login_required
    def exchange_history():
        # 獲取用戶參與的所有交換記錄
        exchanges = ExchangeHistory.query.filter(
            (ExchangeHistory.user1_id == current_user.id) | 
            (ExchangeHistory.user2_id == current_user.id)
        ).order_by(ExchangeHistory.exchange_date.desc()).all()
        
        return render_template('exchange_history.html', exchanges=exchanges)

    # 添加收藏路由
    @app.route('/add_favorite/<int:book_id>')
    @login_required
    def add_favorite(book_id):
        # 根據ID查詢書籍，如果不存在則返回404錯誤
        book = Book.query.get_or_404(book_id)
        
        # 檢查是否已經收藏過
        existing_favorite = Favorite.query.filter_by(user_id=current_user.id, book_id=book_id).first()
        if existing_favorite:
            flash('您已經收藏過這本書了！')
        elif book.user_id == current_user.id:
            flash('不能收藏自己的書籍！')
        else:
            # 創建新的收藏記錄
            favorite = Favorite(user_id=current_user.id, book_id=book_id)
            db.session.add(favorite)
            db.session.commit()
            flash(f'已成功收藏「{book.title}」！')
        
        return redirect(request.referrer or url_for('book_detail', book_id=book_id))

    # 取消收藏路由
    @app.route('/remove_favorite/<int:book_id>')
    @login_required
    def remove_favorite(book_id):
        # 查詢收藏記錄
        favorite = Favorite.query.filter_by(user_id=current_user.id, book_id=book_id).first()
        if favorite:
            book_title = favorite.book.title
            db.session.delete(favorite)
            db.session.commit()
            flash(f'已取消收藏「{book_title}」！')
        else:
            flash('您還沒有收藏這本書！')
        
        return redirect(request.referrer or url_for('book_detail', book_id=book_id))

    # 查看收藏列表路由
    @app.route('/favorites')
    @login_required
    def favorites():
        # 獲取當前用戶的所有收藏，按收藏時間倒序排列
        user_favorites = Favorite.query.filter_by(user_id=current_user.id).order_by(Favorite.timestamp.desc()).all()
        return render_template('favorites.html', favorites=user_favorites)

    # 創建書單路由
    @app.route('/create_book_list', methods=['GET', 'POST'])
    @login_required
    def create_book_list():
        if request.method == 'POST':
            name = request.form.get('name')
            description = request.form.get('description', '')
            is_public = request.form.get('is_public') == 'on'
            
            if name and name.strip():
                book_list = BookList(
                    name=name.strip(),
                    description=description.strip(),
                    user_id=current_user.id,
                    is_public=is_public
                )
                db.session.add(book_list)
                db.session.commit()
                flash(f'書單「{name}」創建成功！')
                return redirect(url_for('my_book_lists'))
            else:
                flash('書單名稱不能為空！')
        
        return render_template('create_book_list.html')

    # 查看我的書單路由
    @app.route('/my_book_lists')
    @login_required
    def my_book_lists():
        # 獲取當前用戶的所有書單
        user_book_lists = BookList.query.filter_by(user_id=current_user.id).order_by(BookList.timestamp.desc()).all()
        return render_template('my_book_lists.html', book_lists=user_book_lists)

    # 查看書單詳情路由
    @app.route('/book_list/<int:list_id>')
    @login_required
    def book_list_detail(list_id):
        book_list = BookList.query.get_or_404(list_id)
        
        # 檢查權限：只有創建者或公開書單才能查看
        if book_list.user_id != current_user.id and not book_list.is_public:
            flash('您沒有權限查看這個書單！')
            return redirect(url_for('index'))
        
        # 獲取書單中的所有書籍
        book_items = BookListItem.query.filter_by(book_list_id=list_id).order_by(BookListItem.timestamp.desc()).all()
        return render_template('book_list_detail.html', book_list=book_list, book_items=book_items)

    # 添加書籍到書單路由
    @app.route('/add_to_book_list/<int:book_id>', methods=['POST'])
    @login_required
    def add_to_book_list(book_id):
        book = Book.query.get_or_404(book_id)
        list_id = request.form.get('list_id')
        note = request.form.get('note', '')
        
        if not list_id:
            flash('請選擇一個書單！')
            return redirect(url_for('book_detail', book_id=book_id))
        
        book_list = BookList.query.get_or_404(list_id)
        
        # 檢查書單是否屬於當前用戶
        if book_list.user_id != current_user.id:
            flash('您只能添加書籍到自己的書單！')
            return redirect(url_for('book_detail', book_id=book_id))
        
        # 檢查是否已經在書單中
        existing_item = BookListItem.query.filter_by(book_list_id=list_id, book_id=book_id).first()
        if existing_item:
            flash(f'「{book.title}」已經在書單「{book_list.name}」中了！')
        else:
            # 添加到書單
            book_item = BookListItem(
                book_list_id=list_id,
                book_id=book_id,
                note=note.strip()
            )
            db.session.add(book_item)
            db.session.commit()
            flash(f'已將「{book.title}」添加到書單「{book_list.name}」！')
        
        return redirect(url_for('book_detail', book_id=book_id))

    # 從書單中移除書籍路由
    @app.route('/remove_from_book_list/<int:item_id>')
    @login_required
    def remove_from_book_list(item_id):
        book_item = BookListItem.query.get_or_404(item_id)
        
        # 檢查權限
        if book_item.book_list.user_id != current_user.id:
            flash('您只能從自己的書單中移除書籍！')
            return redirect(url_for('index'))
        
        book_title = book_item.book.title
        list_name = book_item.book_list.name
        list_id = book_item.book_list_id
        
        db.session.delete(book_item)
        db.session.commit()
        flash(f'已從書單「{list_name}」中移除「{book_title}」！')
        
        return redirect(url_for('book_list_detail', list_id=list_id))

    # 編輯書單路由
    @app.route('/edit_book_list/<int:list_id>', methods=['GET', 'POST'])
    @login_required
    def edit_book_list(list_id):
        book_list = BookList.query.get_or_404(list_id)
        
        # 檢查權限：只有書單創建者才能編輯
        if book_list.user_id != current_user.id:
            flash('您只能編輯自己創建的書單！')
            return redirect(url_for('my_book_lists'))
        
        if request.method == 'POST':
            name = request.form.get('name')
            description = request.form.get('description', '')
            is_public = request.form.get('is_public') == 'on'
            
            if name and name.strip():
                book_list.name = name.strip()
                book_list.description = description.strip()
                book_list.is_public = is_public
                db.session.commit()
                flash(f'書單「{name}」更新成功！')
                return redirect(url_for('book_list_detail', list_id=list_id))
            else:
                flash('書單名稱不能為空！')
        
        return render_template('edit_book_list.html', book_list=book_list)

    # 刪除書單路由
    @app.route('/delete_book_list/<int:list_id>', methods=['POST'])
    @login_required
    def delete_book_list(list_id):
        book_list = BookList.query.get_or_404(list_id)
        
        # 檢查權限：只有書單創建者才能刪除
        if book_list.user_id != current_user.id:
            flash('您只能刪除自己創建的書單！')
            return redirect(url_for('my_book_lists'))
        
        # 刪除書單中的所有項目
        BookListItem.query.filter_by(book_list_id=list_id).delete()
        
        # 保存書單名稱用於顯示消息
        list_name = book_list.name
        
        # 刪除書單
        db.session.delete(book_list)
        db.session.commit()
        
        flash(f'書單「{list_name}」已成功刪除！')
        return redirect(url_for('my_book_lists'))

    # 創建通知的輔助函數
    def create_notification(user_id, message, book_id=None, notification_type='general', related_id=None):
        notification = Notification(
            user_id=user_id,
            message=message,
            type=notification_type,
            related_id=related_id or book_id
        )
        db.session.add(notification)
        db.session.commit()
    
    # 獲取通知路由
    @app.route('/notifications')
    @login_required
    def notifications():
        # 獲取當前用戶的所有通知，按時間倒序排列
        user_notifications = Notification.query.filter_by(user_id=current_user.id).order_by(Notification.timestamp.desc()).all()
        return render_template('notifications.html', notifications=user_notifications)
    
    # 標記通知為已讀路由
    @app.route('/mark_notification_read/<int:notification_id>')
    @login_required
    def mark_notification_read(notification_id):
        notification = Notification.query.get_or_404(notification_id)
        if notification.user_id == current_user.id:
            notification.is_read = True
            db.session.commit()
        return redirect(url_for('notifications'))
    
    # 標記所有通知為已讀路由
    @app.route('/mark_all_notifications_read')
    @login_required
    def mark_all_notifications_read():
        Notification.query.filter_by(user_id=current_user.id, is_read=False).update({'is_read': True})
        db.session.commit()
        flash('所有通知已標記為已讀！')
        return redirect(url_for('notifications'))
    
    # 刪除單個通知路由
    @app.route('/delete_notification/<int:notification_id>')
    @login_required
    def delete_notification(notification_id):
        notification = Notification.query.get_or_404(notification_id)
        if notification.user_id == current_user.id:
            db.session.delete(notification)
            db.session.commit()
            flash('通知已刪除！')
        return redirect(url_for('notifications'))
    
    # 清除所有通知路由
    @app.route('/clear_all_notifications')
    @login_required
    def clear_all_notifications():
        Notification.query.filter_by(user_id=current_user.id).delete()
        db.session.commit()
        flash('所有通知已清除！')
        return redirect(url_for('notifications'))
    
    # 回覆留言路由，處理/reply_comment/<comment_id>路徑
    @app.route('/reply_comment/<int:comment_id>', methods=['POST'])
    # 要求用戶必須登入才能訪問
    @login_required
    def reply_comment(comment_id):
        # 根據ID查詢父留言，如果不存在則返回404錯誤
        parent_comment = Comment.query.get_or_404(comment_id)
        # 獲取回覆內容
        content = request.form.get('content')
        
        if content and content.strip():
            # 創建回覆留言對象
            reply = Comment(
                content=content.strip(),
                user_id=current_user.id,
                book_id=parent_comment.book_id,
                parent_id=comment_id
            )
            # 將回覆添加到資料庫會話
            db.session.add(reply)
            # 提交資料庫變更
            db.session.commit()
            
            # 獲取所有曾經在此書籍留言過的用戶（包括書籍擁有者和原留言者）
            # 排除當前回覆者，避免自己通知自己
            commented_users = db.session.query(Comment.user_id).filter(
                Comment.book_id == parent_comment.book_id,
                Comment.user_id != current_user.id
            ).distinct().all()
            
            # 獲取書籍信息
            book = Book.query.get(parent_comment.book_id)
            
            # 將書籍擁有者也加入通知列表（如果不是當前用戶）
            notification_user_ids = set([user_id[0] for user_id in commented_users])
            if book.user_id != current_user.id:
                notification_user_ids.add(book.user_id)
            
            # 發送通知給所有相關用戶
            for user_id in notification_user_ids:
                # 如果是原留言者，發送特殊的回覆通知
                if user_id == parent_comment.user_id:
                    create_notification(
                        user_id=user_id,
                        message=f'{current_user.username} 回覆了您在「{book.title}」的留言',
                        book_id=parent_comment.book_id,
                        notification_type='reply'
                    )
                else:
                    # 其他用戶收到一般的新回覆通知
                    create_notification(
                        user_id=user_id,
                        message=f'{current_user.username} 在書籍「{book.title}」上發表了新回覆',
                        book_id=parent_comment.book_id,
                        notification_type='comment'
                    )
            
            # 顯示成功消息
            flash('回覆發送成功！')
        else:
            flash('回覆內容不能為空！')
        
        # 重定向到書籍詳情頁面
        return redirect(url_for('book_detail', book_id=parent_comment.book_id))

    # 刪除留言路由
    @app.route('/delete_comment/<int:comment_id>', methods=['POST'])
    @login_required
    def delete_comment(comment_id):
        # 根據ID查詢留言，如果不存在則返回404錯誤
        comment = Comment.query.get_or_404(comment_id)
        
        # 檢查權限：只有留言作者才能刪除
        if comment.user_id != current_user.id:
            flash('您只能刪除自己的留言！')
            return redirect(url_for('book_detail', book_id=comment.book_id))
        
        # 獲取書籍ID和書籍信息用於重定向和通知
        book_id = comment.book_id
        book = Book.query.get(book_id)
        
        # 如果有回覆，通知回覆者留言已被刪除
        replies = Comment.query.filter_by(parent_id=comment_id).all()
        for reply in replies:
            if reply.user_id != current_user.id:
                create_notification(
                    user_id=reply.user_id,
                    message=f'您回覆的留言在書籍「{book.title}」中已被原作者刪除',
                    book_id=book_id,
                    notification_type='comment_deleted'
                )
        
        # 如果是回覆留言，通知原留言者
        if comment.parent_id:
            parent_comment = Comment.query.get(comment.parent_id)
            if parent_comment and parent_comment.user_id != current_user.id:
                create_notification(
                    user_id=parent_comment.user_id,
                    message=f'有用戶刪除了對您留言的回覆（書籍：{book.title}）',
                    book_id=book_id,
                    notification_type='reply_deleted'
                )
        
        # 刪除該留言的所有回覆
        Comment.query.filter_by(parent_id=comment_id).delete()
        
        # 刪除相關通知
        Notification.query.filter_by(related_id=comment_id, type='reply').delete()
        
        # 刪除留言
        db.session.delete(comment)
        db.session.commit()
        
        flash('留言已成功刪除！')
        return redirect(url_for('book_detail', book_id=book_id))

    # 用戶個人資料頁面路由，處理/profile路徑
    @app.route('/profile')
    # 要求用戶必須登入才能訪問
    @login_required
    def profile():
        # 查詢當前用戶發布的所有書籍
        user_books = Book.query.filter_by(user_id=current_user.id).order_by(Book.id.desc()).all()
        # 查詢當前用戶的留言統計
        user_comments_count = Comment.query.filter_by(user_id=current_user.id).count()
        # 渲染個人資料頁面
        return render_template('profile.html', user_books=user_books, user_comments_count=user_comments_count)
    
    # 切換用戶角色路由，處理/switch_role路徑
    @app.route('/switch_role')
    # 要求用戶必須登入才能訪問
    @login_required
    def switch_role():
        # 切換用戶角色
        if current_user.role == 'buyer':
            current_user.role = 'seller'
            flash('已切換為賣家身份！')
        else:
            current_user.role = 'buyer'
            flash('已切換為買家身份！')
        # 提交資料庫變更
        db.session.commit()
        # 重定向到個人資料頁面
        return redirect(url_for('profile'))

    # 登入路由，處理/login路徑，支持GET和POST請求
    @app.route('/login', methods=['GET', 'POST'])
    def login():
        # 如果用戶已經登入，重定向到首頁
        if current_user.is_authenticated:
            return redirect(url_for('index'))
        # 創建登入表單實例
        form = LoginForm()
        # 如果表單提交且驗證通過
        if form.validate_on_submit():
            # 根據提供的電子郵件查詢用戶
            user = User.query.filter_by(email=form.email.data).first()
            # 如果用戶存在且密碼正確
            if user and user.check_password(form.password.data):
                # 登入用戶
                login_user(user)
                # 重定向到首頁
                return redirect(url_for('index'))
            # 登入失敗，顯示錯誤消息
            flash('登入失敗，請檢查email或密碼。')
        # 渲染登入頁面，傳入表單
        return render_template('login.html', form=form)

    # 註冊路由，處理/register路徑，支持GET和POST請求
    @app.route('/register', methods=['GET', 'POST'])
    def register():
        # 如果用戶已經登入，重定向到首頁
        if current_user.is_authenticated:
            return redirect(url_for('index'))
        # 創建註冊表單實例
        form = RegisterForm()
        # 如果表單提交且驗證通過
        if form.validate_on_submit():
            # 檢查信箱是否已被註冊
            existing_email = User.query.filter_by(email=form.email.data).first()
            if existing_email:
                flash('信箱已被註冊', 'error')
                return render_template('register.html', form=form)
            
            # 檢查用戶名是否已被使用
            existing_username = User.query.filter_by(username=form.username.data).first()
            if existing_username:
                flash('用戶名已被使用', 'error')
                return render_template('register.html', form=form)
            
            # 創建新用戶對象
            user = User(
                username=form.username.data,  # 設置用戶名
                email=form.email.data,  # 設置電子郵件
                campus=form.campus.data  # 設置用戶所屬校區（Taipei 或 Taoyuan）
            )
            # 設置加密後的密碼
            user.set_password(form.password.data)
            
            try:
                # 將用戶添加到資料庫會話
                db.session.add(user)
                # 提交資料庫變更
                db.session.commit()
                # 顯示成功消息
                flash('註冊成功！請登入。', 'success')
                # 重定向到登入頁面
                return redirect(url_for('login'))
            except Exception as e:
                db.session.rollback()
                flash('註冊失敗，請稍後再試。', 'error')
        # 渲染註冊頁面，傳入表單
        return render_template('register.html', form=form)

    # 登出路由，處理/logout路徑
    @app.route('/logout')
    # 要求用戶必須登入才能訪問
    @login_required
    def logout():
        # 登出當前用戶
        logout_user()
        # 重定向到首頁
        return redirect(url_for('index'))

    # 添加書籍路由，處理/add_book路徑，支持GET和POST請求
    @app.route('/add_book', methods=['GET', 'POST'])
    # 要求用戶必須登入才能訪問
    @login_required
    def add_book():
        # 檢查用戶是否為賣家
        if current_user.role != 'seller':
            # 如果不是賣家，顯示提示消息
            flash('只有賣家才能添加書籍，請切換為賣家角色。')
            return redirect(url_for('index'))
            
        # 創建添加書籍表單實例
        form = AddBookForm()
        # 如果表單提交且驗證通過
        if form.validate_on_submit():
            # 處理圖片上傳，儲存到 static/uploads/ 目錄
            filename = None
            if form.image.data:
                # 確保檔案名安全
                filename = secure_filename(form.image.data.filename)
                # 保存上傳的圖片到指定目錄
                form.image.data.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
            
            # 創建新書籍對象
            book = Book(
                title=form.title.data,  # 設置書名
                author=form.author.data,  # 設置作者
                price=form.price.data,  # 設置參考價值
                condition=form.condition.data if hasattr(form, 'condition') and form.condition.data else None,  # 設置書籍狀況
                description=form.description.data,  # 設置書籍描述
                campus=form.campus.data,  # 設置書籍所在校區（Taipei 或 Taoyuan）
                user_id=current_user.id,  # 設置書籍擁有者ID為當前用戶
                image_filename=filename,  # 設置圖片檔名
                # category字段已移除
                subject=form.subject.data if hasattr(form, 'subject') and form.subject.data else None,  # 設置科目
                grade_level=form.grade_level.data if hasattr(form, 'grade_level') and form.grade_level.data else None,  # 設置年級
                isbn=form.isbn.data if hasattr(form, 'isbn') and form.isbn.data else None,  # 設置ISBN
                publisher=form.publisher.data if hasattr(form, 'publisher') and form.publisher.data else None  # 設置出版社
            )
            # 將書籍添加到資料庫會話
            db.session.add(book)
            # 提交資料庫變更以獲得 book.id
            db.session.commit()

            # 額外圖片（最多5張）
            extra_files = request.files.getlist('images')
            allowed_ext = {'jpg', 'jpeg', 'png'}
            if extra_files:
                count = 0
                for f in extra_files:
                    if not f or not getattr(f, 'filename', None):
                        continue
                    if f.filename.strip() == '':
                        continue
                    ext = f.filename.rsplit('.', 1)[-1].lower()
                    if ext not in allowed_ext:
                        continue
                    if count >= 5:
                        break
                    fname = secure_filename(f.filename)
                    f.save(os.path.join(app.config['UPLOAD_FOLDER'], fname))
                    db.session.add(BookImage(book_id=book.id, filename=fname))
                    count += 1
                db.session.commit()
            # 顯示成功消息
            flash('書籍上架成功！')
            # 重定向到首頁
            return redirect(url_for('index'))
        # 渲染添加書籍頁面，傳入表單
        return render_template('add_book.html', form=form)

    # 編輯書籍路由，處理/edit_book/<book_id>路徑，支持GET和POST請求
    @app.route('/edit_book/<int:book_id>', methods=['GET', 'POST'])
    # 要求用戶必須登入才能訪問
    @login_required
    def edit_book(book_id):
        # 根據ID查詢書籍，如果不存在則返回404錯誤
        book = Book.query.get_or_404(book_id)
        
        # 檢查權限：只有書籍擁有者才能編輯
        if book.user_id != current_user.id:
            flash('您只能編輯自己發布的書籍！')
            return redirect(url_for('book_detail', book_id=book_id))
        
        # 創建編輯書籍表單實例，並預填現有數據
        form = AddBookForm(obj=book)
        
        # 如果表單提交且驗證通過
        if form.validate_on_submit():
            # 處理圖片上傳
            if form.image.data:
                # 刪除舊圖片（如果存在）
                if book.image_filename:
                    old_image_path = os.path.join(app.config['UPLOAD_FOLDER'], book.image_filename)
                    if os.path.exists(old_image_path):
                        os.remove(old_image_path)
                
                # 保存新圖片
                filename = secure_filename(form.image.data.filename)
                form.image.data.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
                book.image_filename = filename
            
            # 更新書籍信息
            book.title = form.title.data
            book.author = form.author.data
            book.price = form.price.data
            book.condition = form.condition.data if hasattr(form, 'condition') and form.condition.data else book.condition
            book.description = form.description.data
            book.campus = form.campus.data
            book.subject = form.subject.data if hasattr(form, 'subject') and form.subject.data else book.subject
            book.grade_level = form.grade_level.data if hasattr(form, 'grade_level') and form.grade_level.data else book.grade_level
            book.isbn = form.isbn.data if hasattr(form, 'isbn') and form.isbn.data else book.isbn
            book.publisher = form.publisher.data if hasattr(form, 'publisher') and form.publisher.data else book.publisher
            
            # 提交資料庫變更
            db.session.commit()

            # 額外圖片（最多5張累計）
            extra_files = request.files.getlist('images')
            allowed_ext = {'jpg', 'jpeg', 'png'}
            if extra_files:
                existing_count = BookImage.query.filter_by(book_id=book.id).count()
                allowed_slots = max(0, 5 - existing_count)
                added = 0
                for f in extra_files:
                    if allowed_slots <= 0 or added >= allowed_slots:
                        break
                    if not f or not getattr(f, 'filename', None):
                        continue
                    if f.filename.strip() == '':
                        continue
                    ext = f.filename.rsplit('.', 1)[-1].lower()
                    if ext not in allowed_ext:
                        continue
                    fname = secure_filename(f.filename)
                    f.save(os.path.join(app.config['UPLOAD_FOLDER'], fname))
                    db.session.add(BookImage(book_id=book.id, filename=fname))
                    added += 1
                db.session.commit()
            
            # 發送通知給所有收藏此書籍的用戶
            favorited_users = db.session.query(Favorite.user_id).filter(
                Favorite.book_id == book.id,
                Favorite.user_id != current_user.id
            ).distinct().all()
            
            for user_id_tuple in favorited_users:
                create_notification(
                    user_id=user_id_tuple[0],
                    message=f'您收藏的書籍「{book.title}」信息已更新',
                    book_id=book.id,
                    notification_type='book_update'
                )
            
            # 發送通知給所有留言過的用戶
            commented_users = db.session.query(Comment.user_id).filter(
                Comment.book_id == book.id,
                Comment.user_id != current_user.id
            ).distinct().all()
            
            for user_id_tuple in commented_users:
                create_notification(
                    user_id=user_id_tuple[0],
                    message=f'您留言過的書籍「{book.title}」信息已更新',
                    book_id=book.id,
                    notification_type='book_update'
                )
            
            # 顯示成功消息
            flash('書籍信息更新成功！')
            # 重定向到書籍詳情頁面
            return redirect(url_for('book_detail', book_id=book.id))
        
        # 渲染編輯書籍頁面，傳入表單和書籍對象
        return render_template('edit_book.html', form=form, book=book)

    # 刪除書籍路由，處理/delete_book/<book_id>路徑
    @app.route('/delete_book/<int:book_id>', methods=['POST'])
    # 要求用戶必須登入才能訪問
    @login_required
    def delete_book(book_id):
        # 根據ID查詢書籍，如果不存在則返回404錯誤
        book = Book.query.get_or_404(book_id)
        
        # 檢查權限：只有書籍擁有者才能刪除
        if book.user_id != current_user.id:
            flash('您只能刪除自己發布的書籍！')
            return redirect(url_for('book_detail', book_id=book_id))
        
        # 刪除相關的收藏記錄
        Favorite.query.filter_by(book_id=book_id).delete()
        
        # 刪除相關的書單項目
        BookListItem.query.filter_by(book_id=book_id).delete()
        
        # 刪除相關的留言
        Comment.query.filter_by(book_id=book_id).delete()
        
        # 刪除相關的通知
        Notification.query.filter_by(related_id=book_id).delete()
        
        # 刪除書籍圖片文件（如果存在）
        if book.image_filename:
            image_path = os.path.join(app.config['UPLOAD_FOLDER'], book.image_filename)
            if os.path.exists(image_path):
                os.remove(image_path)
        
        # 保存書籍標題用於顯示消息
        book_title = book.title
        
        # 發送通知給所有收藏此書籍的用戶
        favorited_users = db.session.query(Favorite.user_id).filter(
            Favorite.book_id == book.id,
            Favorite.user_id != current_user.id
        ).distinct().all()
        
        for user_id_tuple in favorited_users:
            create_notification(
                user_id=user_id_tuple[0],
                message=f'您收藏的書籍「{book_title}」已被賣家刪除',
                notification_type='book_deleted'
            )
        
        # 發送通知給所有留言過的用戶
        commented_users = db.session.query(Comment.user_id).filter(
            Comment.book_id == book.id,
            Comment.user_id != current_user.id
        ).distinct().all()
        
        for user_id_tuple in commented_users:
            create_notification(
                user_id=user_id_tuple[0],
                message=f'您留言過的書籍「{book_title}」已被賣家刪除',
                notification_type='book_deleted'
            )
        
        # 刪除書籍記錄
        db.session.delete(book)
        # 提交資料庫變更
        db.session.commit()
        
        # 顯示成功消息
        flash(f'書籍「{book_title}」已成功刪除！')
        # 重定向到個人資料頁面
        return redirect(url_for('profile'))

    # 書籍詳情路由，處理/book/<book_id>路徑
    @app.route('/book/<int:book_id>', methods=['GET', 'POST'])
    # 要求用戶必須登入才能訪問
    @login_required
    def book_detail(book_id):
        # 根據ID查詢書籍，如果不存在則返回404錯誤
        book = Book.query.get_or_404(book_id)
        # 創建留言表單實例
        form = CommentForm()
        
        # 如果表單提交且驗證通過
        if form.validate_on_submit():
            # 創建新留言對象
            comment = Comment(
                content=form.content.data,
                user_id=current_user.id,
                book_id=book.id
            )
            # 將留言添加到資料庫會話
            db.session.add(comment)
            # 提交資料庫變更
            db.session.commit()
            
            # 獲取所有曾經在此書籍留言過的用戶（包括書籍擁有者）
            # 排除當前留言者，避免自己通知自己
            commented_users = db.session.query(Comment.user_id).filter(
                Comment.book_id == book.id,
                Comment.user_id != current_user.id
            ).distinct().all()
            
            # 將書籍擁有者也加入通知列表（如果不是當前用戶）
            notification_user_ids = set([user_id[0] for user_id in commented_users])
            if book.user_id != current_user.id:
                notification_user_ids.add(book.user_id)
            
            # 發送通知給所有相關用戶
            for user_id in notification_user_ids:
                create_notification(
                    user_id=user_id,
                    message=f'{current_user.username} 在書籍「{book.title}」上發表了新留言',
                    book_id=book.id,
                    notification_type='comment'
                )
            
            # 顯示成功消息
            flash('留言發送成功！')
            # 重定向到書籍詳情頁面
            return redirect(url_for('book_detail', book_id=book.id))
        
        # 查詢該書籍的所有留言，按時間倒序排列
        comments = Comment.query.filter_by(book_id=book.id, parent_id=None).order_by(Comment.timestamp.desc()).all()
        
        # 檢查當前用戶是否已收藏此書籍
        is_favorited = Favorite.query.filter_by(user_id=current_user.id, book_id=book.id).first() is not None
        
        # 獲取當前用戶的所有書單
        user_book_lists = BookList.query.filter_by(user_id=current_user.id).all()
        
        # 計算當前書籍是否有進行中的拍賣（避免在模板對關聯集合呼叫 filter_by）
        active_auction = BookAuction.query.filter_by(book_id=book.id, status='active').first()

        # 渲染書籍詳情頁面，傳入書籍對象、留言列表、表單、收藏狀態、用戶書單與進行中的拍賣
        return render_template(
            'book_detail.html',
            book=book,
            comments=comments,
            form=form,
            is_favorited=is_favorited,
            user_book_lists=user_book_lists,
            active_auction=active_auction
        )

    # 購買書籍路由，處理/buy_book/<book_id>路徑
    @app.route('/buy_book/<int:book_id>')
    # 要求用戶必須登入才能訪問
    @login_required
    def buy_book(book_id):
        # 根據ID查詢書籍，如果不存在則返回404錯誤
        book = Book.query.get_or_404(book_id)
        # 檢查用戶是否為買家
        if current_user.role != 'buyer':
            # 如果不是買家，顯示提示消息
            flash('只有買家才能購買書籍，請切換為買家角色。')
            return redirect(url_for('book_detail', book_id=book.id))
        # 檢查書籍是否已被售出
        if book.is_sold or book.sale_status == 'sold':
            # 如果已被售出，顯示提示消息
            flash('此書籍已被售出。')
        # 檢查是否嘗試購買自己的書籍
        elif book.user_id == current_user.id:
            # 不允許購買自己的書籍，顯示提示消息
            flash('不能購買自己的書籍。')
        # 檢查書籍是否與用戶在同一校區
        # 系統限制：基於地理位置考量，用戶只能購買同校區的書籍
        # 這確保了書籍交易的便利性和實際可行性
        elif book.campus != current_user.campus:
            # 限制：用戶只能購買同校區的書籍，顯示提示消息
            flash('只能購買您所在校區（{}）的書籍。'.format(current_user.campus))
        else:
            # 檢查是否已有待處理的購買請求
            existing_request = PurchaseRequest.query.filter_by(
                book_id=book.id,
                buyer_id=current_user.id,
                status='pending'
            ).first()
            
            if existing_request:
                flash('您已經對此書籍提出購買請求，請等待賣家回應。')
            else:
                # 創建購買請求
                purchase_request = PurchaseRequest(
                    book_id=book.id,
                    buyer_id=current_user.id,
                    seller_id=book.user_id
                )
                db.session.add(purchase_request)
                
                # 設置書籍狀態為暫售（如果還沒有其他請求）
                if book.sale_status == 'available':
                    book.sale_status = 'pending'
                
                db.session.commit()
                
                # 發送通知給賣家
                create_notification(
                    user_id=book.user_id,
                    message=f'{current_user.username} 想要購買您的書籍「{book.title}」！請到購買請求管理頁面查看詳情。',
                    book_id=book.id,
                    notification_type='purchase_request',
                    related_id=purchase_request.id
                )
                
                # 顯示購買請求成功消息
                flash('購買請求已提交！書籍現在顯示為暫售狀態，請等待賣家確認。')
        # 重定向到首頁
        return redirect(url_for('index'))