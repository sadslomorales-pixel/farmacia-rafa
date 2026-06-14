from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from models.venta import Venta, DetalleVenta
from models.medicamento import Medicamento
from models.cliente import Cliente
from app import db
from datetime import datetime

ventas_bp = Blueprint('ventas', __name__, url_prefix='/ventas')

def gen_numero():
    from sqlalchemy import func
    count = db.session.query(func.count(Venta.id)).scalar() or 0
    return f'V{datetime.utcnow().strftime("%Y%m")}{count+1:04d}'

@ventas_bp.route('/')
@login_required
def index():
    q = request.args.get('q', '')
    fecha_desde = request.args.get('fecha_desde', '')
    fecha_hasta = request.args.get('fecha_hasta', '')
    query = Venta.query
    if q:
        query = query.filter(Venta.numero.ilike(f'%{q}%'))
    if fecha_desde:
        query = query.filter(Venta.created_at >= fecha_desde)
    if fecha_hasta:
        query = query.filter(Venta.created_at <= fecha_hasta + ' 23:59:59')
    ventas = query.order_by(Venta.created_at.desc()).all()
    return render_template('ventas/index.html', ventas=ventas, q=q, fecha_desde=fecha_desde, fecha_hasta=fecha_hasta)

@ventas_bp.route('/nueva', methods=['GET', 'POST'])
@login_required
def nueva():
    if current_user.rol == 'recepcionista':
        flash('Sin permisos para ventas.', 'danger')
        return redirect(url_for('ventas.index'))
    clientes = Cliente.query.filter_by(activo=True).order_by(Cliente.nombre).all()
    if request.method == 'POST':
        f = request.form
        items = []
        i = 0
        while f.get(f'med_id_{i}'):
            med_id = int(f[f'med_id_{i}'])
            cant = int(f[f'cantidad_{i}'])
            precio = float(f[f'precio_{i}'])
            items.append({'med_id': med_id, 'cantidad': cant, 'precio': precio})
            i += 1
        if not items:
            flash('Agrega al menos un producto.', 'warning')
            return render_template('ventas/nueva.html', clientes=clientes)

        subtotal = sum(it['cantidad'] * it['precio'] for it in items)
        descuento = float(f.get('descuento') or 0)
        total = subtotal - descuento

        venta = Venta(
            numero=gen_numero(),
            cliente_id=int(f['cliente_id']) if f.get('cliente_id') else None,
            usuario_id=current_user.id,
            subtotal=subtotal,
            descuento=descuento,
            total=total,
            metodo_pago=f.get('metodo_pago', 'efectivo'),
            observaciones=f.get('observaciones'),
        )
        db.session.add(venta)
        db.session.flush()

        for it in items:
            med = Medicamento.query.get(it['med_id'])
            if med.stock < it['cantidad']:
                db.session.rollback()
                flash(f'Stock insuficiente para {med.nombre}.', 'danger')
                return render_template('ventas/nueva.html', clientes=clientes)
            med.stock -= it['cantidad']
            dv = DetalleVenta(
                venta_id=venta.id,
                medicamento_id=it['med_id'],
                cantidad=it['cantidad'],
                precio_unitario=it['precio'],
                subtotal=it['cantidad'] * it['precio']
            )
            db.session.add(dv)
        db.session.commit()
        flash(f'Venta {venta.numero} registrada. Total: Q{total:.2f}', 'success')
        return redirect(url_for('ventas.factura', id=venta.id))
    return render_template('ventas/nueva.html', clientes=clientes)

@ventas_bp.route('/factura/<int:id>')
@login_required
def factura(id):
    venta = Venta.query.get_or_404(id)
    return render_template('ventas/factura.html', venta=venta)

@ventas_bp.route('/anular/<int:id>', methods=['POST'])
@login_required
def anular(id):
    if current_user.rol not in ['administrador']:
        flash('Sin permisos.', 'danger')
        return redirect(url_for('ventas.index'))
    venta = Venta.query.get_or_404(id)
    if venta.estado == 'anulada':
        flash('Ya está anulada.', 'warning')
        return redirect(url_for('ventas.index'))
    for d in venta.detalles:
        d.medicamento.stock += d.cantidad
    venta.estado = 'anulada'
    db.session.commit()
    flash(f'Venta {venta.numero} anulada y stock restaurado.', 'success')
    return redirect(url_for('ventas.index'))
