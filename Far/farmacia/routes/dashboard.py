from flask import Blueprint, render_template
from flask_login import login_required
from models.medicamento import Medicamento
from models.venta import Venta
from models.cliente import Cliente
from models.proveedor import Proveedor
from models.compra import Compra
from app import db
from datetime import datetime, timedelta
from sqlalchemy import func

dashboard_bp = Blueprint('dashboard', __name__)

@dashboard_bp.route('/dashboard')
@login_required
def index():
    total_medicamentos = Medicamento.query.filter_by(activo=True).count()
    total_clientes = Cliente.query.filter_by(activo=True).count()
    total_proveedores = Proveedor.query.filter_by(activo=True).count()
    stock_bajo = Medicamento.query.filter(
        Medicamento.stock <= Medicamento.stock_minimo,
        Medicamento.activo == True
    ).count()

    hoy = datetime.utcnow().date()
    inicio_mes = hoy.replace(day=1)
    ventas_mes = db.session.query(func.sum(Venta.total)).filter(
        func.date(Venta.created_at) >= inicio_mes,
        Venta.estado == 'completada'
    ).scalar() or 0

    ventas_hoy = db.session.query(func.sum(Venta.total)).filter(
        func.date(Venta.created_at) == hoy,
        Venta.estado == 'completada'
    ).scalar() or 0

    # Ventas de los últimos 7 días para gráfica
    ventas_semana = []
    for i in range(6, -1, -1):
        dia = hoy - timedelta(days=i)
        total_dia = db.session.query(func.sum(Venta.total)).filter(
            func.date(Venta.created_at) == dia,
            Venta.estado == 'completada'
        ).scalar() or 0
        ventas_semana.append({'fecha': dia.strftime('%d/%m'), 'total': float(total_dia)})

    ultimas_ventas = Venta.query.order_by(Venta.created_at.desc()).limit(5).all()

    from datetime import date
    proximos_vencer = Medicamento.query.filter(
        Medicamento.activo == True,
        Medicamento.fecha_vencimiento != None,
        Medicamento.fecha_vencimiento <= date.today() + timedelta(days=30),
        Medicamento.fecha_vencimiento >= date.today()
    ).order_by(Medicamento.fecha_vencimiento).limit(5).all()

    return render_template('dashboard/index.html',
        total_medicamentos=total_medicamentos,
        total_clientes=total_clientes,
        total_proveedores=total_proveedores,
        stock_bajo=stock_bajo,
        ventas_mes=ventas_mes,
        ventas_hoy=ventas_hoy,
        ventas_semana=ventas_semana,
        ultimas_ventas=ultimas_ventas,
        proximos_vencer=proximos_vencer,
    )
