from flask import Flask, request, jsonify, send_from_directory, Response, stream_with_context
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager, create_access_token, jwt_required, get_jwt_identity, decode_token
from flask_jwt_extended.exceptions import JWTExtendedException
from werkzeug.security import generate_password_hash, check_password_hash
import os
from datetime import datetime, timedelta
import requests
import sys

# 初始化Flask应用
app = Flask(__name__)

# MySQL数据库配置
MYSQL_HOST = os.getenv("MYSQL_HOST", "localhost")
MYSQL_PORT = int(os.getenv("MYSQL_PORT", 3306))
MYSQL_USER = os.getenv("MYSQL_USER", "acng")
MYSQL_PASSWORD = os.getenv("MYSQL_PASSWORD", "729467")
MYSQL_DATABASE = os.getenv("MYSQL_DATABASE", "campus_system")

# 配置
app.config['SECRET_KEY'] = 'your-secret-key-here'
app.config['SQLALCHEMY_DATABASE_URI'] = f'mysql+pymysql://{MYSQL_USER}:{MYSQL_PASSWORD}@{MYSQL_HOST}:{MYSQL_PORT}/{MYSQL_DATABASE}?charset=utf8mb4'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SQLALCHEMY_ENGINE_OPTIONS'] = {
    'pool_size': 10,
    'pool_recycle': 3600,
    'pool_pre_ping': True
}
# JWT配置
app.config['JWT_SECRET_KEY'] = 'your-secret-key-here'  # 明确设置JWT密钥
app.config['JWT_ACCESS_TOKEN_EXPIRES'] = timedelta(hours=24)

# 初始化扩展
CORS(app, supports_credentials=True, resources={
    r"/api/*": {
        "origins": "*",
        "methods": ["GET", "POST", "PUT", "DELETE", "OPTIONS"],
        "allow_headers": ["Content-Type", "Authorization", "X-Requested-With"],
        "expose_headers": ["Content-Type", "Authorization"]
    }
})
db = SQLAlchemy(app)
jwt = JWTManager(app)

# 数据模型
class User(db.Model):
    """用户模型"""
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    nickname = db.Column(db.String(50), nullable=False)
    username = db.Column(db.String(50), unique=True, nullable=False)  # 学号或工号
    password_hash = db.Column(db.String(200), nullable=False)
    role = db.Column(db.String(20), nullable=False)  # 'student' 或 'admin'
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def set_password(self, password):
        """设置密码哈希"""
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """验证密码"""
        return check_password_hash(self.password_hash, password)

class Bulletin(db.Model):
    """公示栏模型"""
    __tablename__ = 'bulletins'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    user = db.relationship('User', backref='bulletins')
    title = db.Column(db.String(200), nullable=False)
    content = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_accessed_at = db.Column(db.DateTime, default=datetime.utcnow)

class News(db.Model):
    """新闻公告模型"""
    __tablename__ = 'news'
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    title = db.Column(db.String(200), nullable=False)
    content = db.Column(db.Text, nullable=False)
    author_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    author = db.relationship('User', backref='news')
    category = db.Column(db.String(50), default='general')  # 分类
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class ChatHistory(db.Model):
    """聊天历史模型"""
    __tablename__ = 'chat_history'
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    user = db.relationship('User', backref='chat_history')
    question = db.Column(db.Text, nullable=False)
    answer = db.Column(db.Text, nullable=False)
    category = db.Column(db.String(50), default='general')  # 咨询类别
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Comment(db.Model):
    """评论模型"""
    __tablename__ = 'comments'
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    news_id = db.Column(db.Integer, db.ForeignKey('news.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    content = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # 关联关系
    news = db.relationship('News', backref='comments')
    user = db.relationship('User', backref='comments')

@app.route('/api/bulletin', methods=['POST'])
@jwt_required()
def post_bulletin():
    """发布公示信息"""
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        title = data.get('title')
        content = data.get('content')
        if not title or not content:
            return jsonify({'error': '标题和内容不能为空'}), 400

        # 超过100条时，删除最旧一条
        count = Bulletin.query.count()
        if count >= 100:
            oldest = Bulletin.query.order_by(Bulletin.created_at.asc()).first()
            db.session.delete(oldest)
            db.session.commit()

        bulletin = Bulletin(
            user_id=user_id,
            title=title,
            content=content
        )
        db.session.add(bulletin)
        db.session.commit()
        return jsonify({'message': '发布成功', 'bulletin_id': bulletin.id}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500
    
@app.route('/api/bulletin', methods=['GET'])
def get_bulletins():
    """获取公示栏信息，按发布时间和访问时间排序"""
    try:
        bulletins = Bulletin.query.order_by(
            Bulletin.last_accessed_at.desc(),
            Bulletin.created_at.desc()
        ).limit(100).all()

        # 更新访问时间
        for bulletin in bulletins:
            bulletin.last_accessed_at = datetime.utcnow()
        db.session.commit()

        return jsonify([{
            'id': b.id,
            'user_id': b.user_id,
            'username': b.user.username,
            'title': b.title,
            'content': b.content,
            'created_at': b.created_at.isoformat(),
            'last_accessed_at': b.last_accessed_at.isoformat()
        } for b in bulletins]), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

# JWT错误处理
@jwt.expired_token_loader
def expired_token_callback(jwt_header, jwt_payload):
    print(f"Token过期 - Header: {jwt_header}, Payload: {jwt_payload}")
    return jsonify({
        'error': 'Token已过期',
        'code': 'token_expired'
    }), 401

@jwt.invalid_token_loader
def invalid_token_callback(error):
    print(f"无效Token - Error: {error}")
    return jsonify({
        'error': '无效的Token',
        'code': 'invalid_token'
    }), 401

@jwt.unauthorized_loader
def missing_token_callback(error):
    print(f"缺少Token - Error: {error}")
    auth_header = request.headers.get('Authorization')
    print(f"请求头中的Authorization: {auth_header}")
    return jsonify({
        'error': '缺少Token',
        'code': 'missing_token'
    }), 401

# 路由定义
@app.route('/api/register', methods=['POST'])
def register():
    """用户注册"""
    try:
        data = request.get_json()
        nickname = data.get('nickname')
        username = data.get('username')  # 学号或工号
        password = data.get('password')
        role = data.get('role')  # 'student' 或 'admin'
        
        # 验证必填字段
        if not all([nickname, username, password, role]):
            return jsonify({'error': '所有字段都是必填的'}), 400
        
        # 检查用户是否已存在
        if User.query.filter_by(username=username).first():
            return jsonify({'error': '用户名已存在'}), 400
        
        # 创建新用户
        user = User(nickname=nickname, username=username, role=role)
        user.set_password(password)
        
        db.session.add(user)
        db.session.commit()
        
        return jsonify({'message': '注册成功', 'user_id': user.id}), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@app.route('/api/login', methods=['POST'])
def login():
    """用户登录"""
    try:
        data = request.get_json()
        username = data.get('username')
        password = data.get('password')
        
        if not username or not password:
            return jsonify({'error': '用户名和密码都是必填的'}), 400
        
        # 查找用户
        user = User.query.filter_by(username=username).first()
        if not user or not user.check_password(password):
            return jsonify({'error': '用户名或密码错误'}), 401
        
        # 生成JWT令牌
        access_token = create_access_token(identity=str(user.id))  # 确保identity是字符串
        print(f"生成的JWT Token: {access_token}")
        print(f"JWT配置 - SECRET_KEY: {app.config['SECRET_KEY']}")
        print(f"JWT配置 - JWT_SECRET_KEY: {app.config['JWT_SECRET_KEY']}")
        print(f"用户ID (字符串): {str(user.id)}")
        
        return jsonify({
            'message': '登录成功',
            'access_token': access_token,
            'user': {
                'id': user.id,
                'nickname': user.nickname,
                'username': user.username,
                'role': user.role
            }
        }), 200
        
    except Exception as e:
        print(f"登录错误: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/user/profile', methods=['GET'])
@jwt_required()
def get_user_profile():
    """获取用户信息"""
    try:
        # 调试信息
        auth_header = request.headers.get('Authorization')
        print(f"收到的认证头: {auth_header}")
        
        user_id = get_jwt_identity()
        print(f"JWT解析的用户ID: {user_id}, 类型: {type(user_id)}")
        
        # 确保user_id是整数
        if isinstance(user_id, str):
            user_id = int(user_id)
        
        user = User.query.get(user_id)
        
        if not user:
            return jsonify({'error': '用户不存在'}), 404
        
        return jsonify({
            'id': user.id,
            'nickname': user.nickname,
            'username': user.username,
            'role': user.role,
            'created_at': user.created_at.isoformat()
        }), 200
        
    except Exception as e:
        print(f"获取用户信息错误: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/news', methods=['GET'])
def get_news():
    """获取新闻列表"""
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 10, type=int)
        category = request.args.get('category', '')
        
        query = News.query
        
        if category:
            query = query.filter_by(category=category)
        
        news_list = query.order_by(News.created_at.desc()).paginate(
            page=page, per_page=per_page, error_out=False
        )
        
        return jsonify({
            'news': [{
                'id': news.id,
                'title': news.title,
                'content': news.content,
                'author': news.author.nickname,
                'category': news.category,
                'created_at': news.created_at.isoformat()
            } for news in news_list.items],
            'total': news_list.total,
            'pages': news_list.pages,
            'current_page': page
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/news', methods=['POST'])
@jwt_required()
def create_news():
    """创建新闻公告"""
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        
        # 调试信息
        print(f"用户ID: {user_id}")
        print(f"请求数据: {data}")
        
        title = data.get('title')
        content = data.get('content')
        category = data.get('category', 'general')
        
        if not title or not content:
            return jsonify({'error': '标题和内容都是必填的'}), 400
        
        news = News(
            title=title,
            content=content,
            category=category,
            author_id=user_id
        )
        
        db.session.add(news)
        db.session.commit()
        
        return jsonify({'message': '发布成功', 'news_id': news.id}), 201
        
    except Exception as e:
        db.session.rollback()
        print(f"发布新闻错误: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/news/<int:news_id>', methods=['GET'])
def get_news_detail(news_id):
    """获取新闻详情"""
    try:
        news = News.query.get(news_id)
        if not news:
            return jsonify({'error': '新闻不存在'}), 404
        
        # 获取评论
        comments = Comment.query.filter_by(news_id=news_id).order_by(Comment.created_at.desc()).all()
        
        return jsonify({
            'id': news.id,
            'title': news.title,
            'content': news.content,
            'author': news.author.nickname,
            'category': news.category,
            'created_at': news.created_at.isoformat(),
            'comments': [{
                'id': comment.id,
                'content': comment.content,
                'author': comment.user.nickname,
                'created_at': comment.created_at.isoformat()
            } for comment in comments]
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/news/<int:news_id>/comments', methods=['POST'])
@jwt_required()
def add_comment(news_id):
    """添加评论"""
    try:
        user_id = get_jwt_identity()
        if isinstance(user_id, str):
            user_id = int(user_id)
        
        data = request.get_json()
        content = data.get('content')
        
        if not content:
            return jsonify({'error': '评论内容不能为空'}), 400
        
        # 检查新闻是否存在
        news = News.query.get(news_id)
        if not news:
            return jsonify({'error': '新闻不存在'}), 404
        
        comment = Comment(
            news_id=news_id,
            user_id=user_id,
            content=content
        )
        
        db.session.add(comment)
        db.session.commit()
        
        return jsonify({
            'message': '评论成功',
            'comment': {
                'id': comment.id,
                'content': comment.content,
                'author': comment.user.nickname,
                'created_at': comment.created_at.isoformat()
            }
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@app.route('/api/chat', methods=['POST'])
@jwt_required()
def chat_with_ai():
    """与大模型对话（流式转发）"""
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        question = data.get('question')
        category = data.get('category', 'general')
        categories = {
            'office': '各学院各部门办公室上班信息',
            'course': '学科期末考试问答',
            'party': '入团入党信息咨询',
            'general': '其他问题'
        }
        category_name = categories.get(category, '其他问题')
        full_question = f"用户当前的提问是:类型:{category_name},问题{question}"
        print(full_question)
        if not question:
            return jsonify({'error': '问题不能为空'}), 400

        # 流式请求大模型API
        def generate():
            try:
                url = "http://127.0.0.1:6767/api/agent"
                payload = {"question": full_question, "image_path": None}
                print(full_question)
                with requests.post(url, json=payload, stream=True, timeout=120) as r:
                    r.raise_for_status()
                    answer = ''
                    for chunk in r.iter_content(chunk_size=32):  # 更小的chunk
                        if chunk:
                            text = chunk.decode('utf-8')
                            answer += text
                            yield text.encode('utf-8')
                    # 聊天历史保存（流式结束后）
                    with app.app_context():
                        chat_record = ChatHistory(
                            user_id=user_id,
                            question=full_question,
                            answer=answer,
                            category=category_name
                        )
                        db.session.add(chat_record)
                        db.session.commit()
            except Exception as e:
                db.session.rollback()
                yield f"[流式转发错误]: {str(e)}".encode('utf-8')
        return Response(generate(), content_type='text/event-stream', direct_passthrough=True)
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@app.route('/api/chat/history', methods=['GET'])
@jwt_required()
def get_chat_history():
    """获取聊天历史"""
    try:
        user_id = get_jwt_identity()
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        
        chat_history = ChatHistory.query.filter_by(user_id=user_id)\
            .order_by(ChatHistory.created_at.desc())\
            .paginate(page=page, per_page=per_page, error_out=False)
        
        return jsonify({
            'history': [{
                'id': chat.id,
                'question': chat.question,
                'answer': chat.answer,
                'category': chat.category,
                'created_at': chat.created_at.isoformat()
            } for chat in chat_history.items],
            'total': chat_history.total,
            'pages': chat_history.pages,
            'current_page': page
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/categories', methods=['GET'])
def get_categories():
    """获取咨询类别"""
    return jsonify({
        'categories': [
            {'id': 'office', 'name': '各学院各部门办公室上班信息'},
            {'id': 'course', 'name': '选课的课程评价'},
            {'id': 'party', 'name': '入团入党信息咨询'},
            {'id': 'food', 'name': '美食资讯'},
            {'id': 'shetuan', 'name': '学校社团信息资讯'},
            {'id': 'xueke', 'name': '学科竞赛相关资讯'},
            {'id': 'general', 'name': '其他问题'},
        ]
    }), 200

@app.route('/api/debug-token', methods=['POST'])
def debug_token():
    """调试JWT令牌"""
    try:
        data = request.get_json()
        token = data.get('token')
        
        if not token:
            return jsonify({'error': '没有提供token'}), 400
        
        print(f"调试Token: {token}")
        print(f"Token长度: {len(token)}")
        print(f"Token格式: {token[:20]}...{token[-20:]}")
        
        # 尝试解析token
        try:
            decoded = decode_token(token)
            print(f"Token解析成功: {decoded}")
            print(f"Decoded payload: {decoded}")
            return jsonify(decoded), 200
        except Exception as e:
            print(f"Token解析失败: {str(e)}")
            return jsonify({
                'error': 'Token解析失败',
                'details': str(e)
            }), 400
        
    except Exception as e:
        print(f"调试Token错误: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/', defaults={'path': ''})
@app.route('/<path:path>')
def serve(path):
    if path != "" and os.path.exists(os.path.join(app.static_folder, path)):
        return send_from_directory(app.static_folder, path)
    else:
        return send_from_directory('templates', 'index.html')

@app.route('/api/test-auth', methods=['GET'])
@jwt_required()
def test_auth():
    """测试JWT认证"""
    try:
        auth_header = request.headers.get('Authorization')
        print(f"测试端点 - 收到的认证头: {auth_header}")
        
        user_id = get_jwt_identity()
        print(f"测试端点 - JWT解析的用户ID: {user_id}")
        
        return jsonify({
            'message': '认证成功',
            'user_id': user_id,
            'auth_header': auth_header
        }), 200
        
    except Exception as e:
        print(f"测试端点错误: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/chat_sse', methods=['GET'])
def chat_with_ai_sse():
    """SSE流式对话接口（GET）"""
    question = request.args.get('question')
    category = request.args.get('category', 'general')
    token = request.args.get('token')  # 可选，暂不做校验
    categories = {
        'office': '各学院各部门办公室上班信息',
        'course': '考试试卷咨询',
        'party': '入团入党信息咨询',
        'food':'学校附近美食资讯',
        'shetuan':'学校社团信息资讯',
        'xueke':'学科竞赛相关资讯',
        'general': '其他问题',

    }
    category_name = categories.get(category, '其他问题')
    full_question = f"用户当前的提问是:类型:{category_name},问题{question}"
    print(full_question)
    def generate():
        try:
            url = "http://127.0.0.1:6767/api/agent"
            payload = {"question": full_question, "image_path": None}
            with requests.post(url, json=payload, stream=True, timeout=120) as r:
                r.raise_for_status()
                for chunk in r.iter_content(chunk_size=32):
                    if chunk:
                        text = chunk.decode('utf-8')
                        yield f"data: {text}\n\n".encode('utf-8')
                # 流结束后发送[DONE]标记
                yield f"data: [DONE]\n\n".encode('utf-8')
        except Exception as e:
            yield f"data: [SSE流式转发错误]: {str(e)}\n\n".encode('utf-8')
            yield f"data: [DONE]\n\n".encode('utf-8')
    return Response(generate(), content_type='text/event-stream', direct_passthrough=True)

# 错误处理
@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': '资源不存在'}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': '服务器内部错误'}), 500

if __name__ == '__main__':
    # 创建数据库表
    with app.app_context():
        db.create_all()
        print("数据库表创建完成！")
    
    # 启动应用
    app.run(debug=True, host='0.0.0.0', port=5000) 