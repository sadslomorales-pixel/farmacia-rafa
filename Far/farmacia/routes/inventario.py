from flask import Blueprint, render_template, request
from flask_login import login_required
from models.medicamento import Medicamento
from models.categoria import Categoria
from datetime import date, timedelta

inventario_bp = Blueprint('inventario', __name__, url_prefix='/inventario')

@inventario_bp.route('/')
@login_required
def index():
    filtro = request.args.get('filtro', 'todos')
    q = request.args.get('q', '')
    query = Medicamento.query.filter_by(activo=True)
    if q:
        query = query.filter(Medicamento.nombre.ilike(f'%{q}%'))
    if filtro == 'stock_bajo':
        meds = [m for m in query.all() if m.stock_bajo]
    elif filtro == 'sin_stock':
        meds = [m for m in query.all() if m.stock == 0]
    elif filtro == 'vencidos':
        meds = [m for m in query.all() if m.vencido]
    elif filtro == 'proximos_vencer':
        limite = date.today() + timedelta(days=30)
        meds = [m for m in query.all() if m.fecha_vencimiento and date.today() <= m.fecha_vencimiento <= limite]
    else:
        meds = query.order_by(Medicamento.nombre).all()

    valor_total = sum(m.stock * m.precio_venta for m in Medicamento.query.filter_by(activo=True).all())
    return render_template('inventario/index.html', medicamentos=meds, filtro=filtro, q=q, valor_total=valor_total)
