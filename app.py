from flask import Flask, render_template, request
from flask_restx import Api, Resource, fields
from flask_models import Base, engine, SessionLocal, User, Post
from sqlalchemy.exc import IntegrityError, OperationalError
import time

app = Flask(__name__)
api = Api(
    app,
    version='1.0',
    title='Users and Posts API',
    doc='/swagger/',
    prefix='/api'
)


def init_db():
    max_retries = 10
    for attempt in range(max_retries):
        try:
            Base.metadata.create_all(bind=engine, checkfirst=True)
            break
        except OperationalError:
            if attempt < max_retries - 1:
                time.sleep(2)
                continue
            raise
        except Exception:
            pass


init_db()

ns_users = api.namespace('users')
ns_posts = api.namespace('posts')

user_model = api.model('User', {
    'id': fields.Integer(readonly=True),
    'name': fields.String(required=True),
    'username': fields.String(required=True),
    'email': fields.String(required=True)
})

post_model = api.model('Post', {
    'id': fields.Integer(readonly=True),
    'user_id': fields.Integer(required=True),
    'title': fields.String(required=True),
    'body': fields.String(required=True)
})

post_create_model = api.model('PostCreate', {
    'user_id': fields.Integer(required=True),
    'title': fields.String(required=True),
    'body': fields.String(required=True)
})


@ns_users.route('')
class UsersList(Resource):
    @ns_users.doc('list_users')
    @ns_users.marshal_list_with(user_model)
    def get(self):
        db = SessionLocal()
        try:
            users = db.query(User).all()
            return users
        finally:
            db.close()
    
    @ns_users.doc('create_user')
    @ns_users.expect(user_model)
    @ns_users.marshal_with(user_model)
    def post(self):
        db = SessionLocal()
        try:
            data = request.json
            if not data:
                return {'message': 'Необходимо передать данные'}, 400
            user = User(
                name=data.get('name'),
                username=data.get('username'),
                email=data.get('email')
            )
            if not all([user.name, user.username, user.email]):
                return {'message': 'Не все обязательные поля заполнены'}, 400
            db.add(user)
            db.commit()
            db.refresh(user)
            return user, 201
        except (KeyError, TypeError):
            db.rollback()
            return {'message': 'Неверный формат данных'}, 400
        except IntegrityError:
            db.rollback()
            return {'message': 'Пользователь уже существует'}, 400
        finally:
            db.close()


@ns_users.route('/<int:user_id>')
@ns_users.param('user_id', 'ID пользователя')
class UserItem(Resource):
    @ns_users.doc('get_user')
    @ns_users.marshal_with(user_model)
    def get(self, user_id):
        db = SessionLocal()
        try:
            user = db.query(User).filter(User.id == user_id).first()
            if not user:
                return {'message': 'Пользователь не найден'}, 404
            return user
        finally:
            db.close()


@ns_posts.route('')
class PostsList(Resource):
    @ns_posts.doc('list_posts')
    @ns_posts.marshal_list_with(post_model)
    def get(self):
        db = SessionLocal()
        try:
            posts = db.query(Post).all()
            return posts
        finally:
            db.close()
    
    @ns_posts.doc('create_post')
    @ns_posts.expect(post_create_model)
    @ns_posts.marshal_with(post_model)
    def post(self):
        db = SessionLocal()
        try:
            data = request.json
            if not data:
                return {'message': 'Необходимо передать данные'}, 400
            post = Post(
                user_id=data.get('user_id'),
                title=data.get('title'),
                body=data.get('body')
            )
            if not all([post.user_id, post.title, post.body]):
                return {'message': 'Не все обязательные поля заполнены'}, 400
            db.add(post)
            db.commit()
            db.refresh(post)
            return post, 201
        except (KeyError, TypeError):
            db.rollback()
            return {'message': 'Неверный формат данных'}, 400
        except IntegrityError:
            db.rollback()
            return {'message': 'Ошибка при создании поста. Проверьте существование пользователя'}, 400
        finally:
            db.close()


@ns_posts.route('/<int:post_id>')
@ns_posts.param('post_id', 'ID поста')
class PostItem(Resource):
    @ns_posts.doc('get_post')
    @ns_posts.marshal_with(post_model)
    def get(self, post_id):
        db = SessionLocal()
        try:
            post = db.query(Post).filter(Post.id == post_id).first()
            if not post:
                return {'message': 'Пост не найден'}, 404
            return post
        finally:
            db.close()


@app.route('/')
def index():
    db = SessionLocal()
    try:
        users = db.query(User).all()
        posts = db.query(Post).all()
        return render_template('index.html', users=users, posts=posts)
    finally:
        db.close()


@app.route('/create_post', methods=['GET', 'POST'])
def create_post():
    if request.method == 'POST':
        db = SessionLocal()
        try:
            post = Post(
                user_id=int(request.form['user_id']),
                title=request.form['title'],
                body=request.form['body']
            )
            db.add(post)
            db.commit()
            return render_template('success.html', message='Пост успешно создан!')
        except Exception as e:
            db.rollback()
            return render_template('error.html', message=f'Ошибка: {str(e)}')
        finally:
            db.close()
    
    db = SessionLocal()
    try:
        users = db.query(User).all()
        return render_template('create_post.html', users=users)
    finally:
        db.close()


@app.route('/create_user', methods=['GET', 'POST'])
def create_user():
    if request.method == 'POST':
        db = SessionLocal()
        try:
            user = User(
                name=request.form['name'],
                username=request.form['username'],
                email=request.form['email']
            )
            db.add(user)
            db.commit()
            return render_template('success.html', message='Пользователь успешно создан!')
        except Exception as e:
            db.rollback()
            return render_template('error.html', message=f'Ошибка: {str(e)}')
        finally:
            db.close()
    
    return render_template('create_user.html')


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)

