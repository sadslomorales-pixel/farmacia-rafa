from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_bcrypt import Bcrypt
from flask_wtf.csrf import CSRFProtect
import os

db = SQLAlchemy()
login_manager = LoginManager()
bcrypt = Bcrypt()
csrf = CSRFProtect()

def create_app():
    app = Flask(__name__)

    app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'farmacia-rafa-secret-2024')
    database_url = os.environ.get('DATABASE_URL', 'sqlite:///farmacia.db')
    if database_url.startswith('postgres://'):
        database_url = database_url.replace('postgres://', 'postgresql://', 1)
    app.config['SQLALCHEMY_DATABASE_URI'] = database_url
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['WTF_CSRF_ENABLED'] = True

    db.init_app(app)
    login_manager.init_app(app)
    bcrypt.init_app(app)
    csrf.init_app(app)

    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Por favor inicia sesión para acceder.'
    login_manager.login_message_category = 'warning'

    from models.usuario import Usuario

    @login_manager.user_loader
    def load_user(user_id):
        return Usuario.query.get(int(user_id))

    from routes.auth import auth_bp
    from routes.dashboard import dashboard_bp
    from routes.medicamentos import medicamentos_bp
    from routes.categorias import categorias_bp
    from routes.inventario import inventario_bp
    from routes.clientes import clientes_bp
    from routes.proveedores import proveedores_bp
    from routes.compras import compras_bp
    from routes.ventas import ventas_bp
    from routes.reportes import reportes_bp
    from routes.usuarios import usuarios_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(medicamentos_bp)
    app.register_blueprint(categorias_bp)
    app.register_blueprint(inventario_bp)
    app.register_blueprint(clientes_bp)
    app.register_blueprint(proveedores_bp)
    app.register_blueprint(compras_bp)
    app.register_blueprint(ventas_bp)
    app.register_blueprint(reportes_bp)
    app.register_blueprint(usuarios_bp)

    return app

app = create_app()

def init_db():
    with app.app_context():
        db.create_all()
        from models.usuario import Usuario
        from models.categoria import Categoria
        if not Usuario.query.filter_by(email='admin@farmacia.com').first():
            from flask_bcrypt import Bcrypt
            bc = Bcrypt(app)
            admin = Usuario(
                nombre='Administrador',
                email='admin@farmacia.com',
                password=bc.generate_password_hash('admin123').decode('utf-8'),
                rol='administrador',
                activo=True
            )
            db.session.add(admin)
        if Categoria.query.count() == 0:
            categorias = ['Analgésicos', 'Antibióticos', 'Antiinflamatorios',
                          'Vitaminas', 'Antihistamínicos', 'Cardiovascular',
                          'Gastrointestinal', 'Dermatológicos', 'Otros']
            for nombre in categorias:
                db.session.add(Categoria(nombre=nombre))
        db.session.commit()
        print("✅ Base de datos inicializada correctamente")

init_db()

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)
