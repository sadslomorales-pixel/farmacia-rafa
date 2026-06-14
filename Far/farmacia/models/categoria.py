from app import db
from datetime import datetime

class Categoria(db.Model):
    __tablename__ = 'categorias'
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(80), unique=True, nullable=False)
    descripcion = db.Column(db.String(200))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    medicamentos = db.relationship('Medicamento', backref='categoria', lazy=True)

    def __repr__(self):
        return f'<Categoria {self.nombre}>'
