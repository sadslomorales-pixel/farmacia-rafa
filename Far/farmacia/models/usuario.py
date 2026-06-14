from app import db
from flask_login import UserMixin
from datetime import datetime

class Usuario(UserMixin, db.Model):
    __tablename__ = 'usuarios'
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    rol = db.Column(db.String(30), nullable=False, default='cajero')  # administrador, farmaceutico, cajero, recepcionista
    activo = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    ventas = db.relationship('Venta', backref='usuario', lazy=True)
    compras = db.relationship('Compra', backref='usuario', lazy=True)

    def __repr__(self):
        return f'<Usuario {self.email}>'

    ROLES = {
        'administrador': 'Administrador',
        'farmaceutico': 'Farmacéutico',
        'cajero': 'Cajero',
        'recepcionista': 'Recepcionista'
    }

    def rol_display(self):
        return self.ROLES.get(self.rol, self.rol)
