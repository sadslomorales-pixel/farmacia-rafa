from app import db
from datetime import datetime

class Medicamento(db.Model):
    __tablename__ = 'medicamentos'
    id = db.Column(db.Integer, primary_key=True)
    codigo = db.Column(db.String(20), unique=True, nullable=False)
    nombre = db.Column(db.String(150), nullable=False)
    descripcion = db.Column(db.Text)
    categoria_id = db.Column(db.Integer, db.ForeignKey('categorias.id'), nullable=False)
    laboratorio = db.Column(db.String(100))
    presentacion = db.Column(db.String(80))  # tabletas, jarabe, inyectable, etc.
    precio_compra = db.Column(db.Float, nullable=False, default=0)
    precio_venta = db.Column(db.Float, nullable=False, default=0)
    stock = db.Column(db.Integer, default=0)
    stock_minimo = db.Column(db.Integer, default=5)
    fecha_vencimiento = db.Column(db.Date)
    requiere_receta = db.Column(db.Boolean, default=False)
    activo = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    detalle_ventas = db.relationship('DetalleVenta', backref='medicamento', lazy=True)
    detalle_compras = db.relationship('DetalleCompra', backref='medicamento', lazy=True)

    def __repr__(self):
        return f'<Medicamento {self.nombre}>'

    @property
    def stock_bajo(self):
        return self.stock <= self.stock_minimo

    @property
    def vencido(self):
        if self.fecha_vencimiento:
            from datetime import date
            return self.fecha_vencimiento < date.today()
        return False
