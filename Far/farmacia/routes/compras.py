from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from models.compra import Compra, DetalleCompra
from models.medicamento import Medicamento
from models.proveedor import Proveedor
from app import db
from datetime import datetime

compras_bp = Blueprint('compras', __name__, url_prefix='/compras')

def gen_numero():
    from sqlalchemy import func
    count = db.session.query(func.count(Compra.id)).scalar() or 0
    return f'C{datetime.utcnow().strftime("%Y%m")}{count+1:04d}'

@compras_bp.route('/')
@login_required
def index():
    compras = Compra.query.order_by(Compra.created_at.desc()).all()
    return render_template('compras/index.html', compras=compras)

@compras_bp.route('/nueva', methods=['GET', 'POST'])
@login_required
def nueva():
    if current_user.rol not in ['administrador', 'farmaceutico']:
        flash('Sin permisos.', 'danger')
        return redirect(url_for('compras.index'))
    proveedores = Proveedor.query.filter_by(activo=True).order_by(Proveedor.nombre).all()
    medicamentos = Medicamento.query.filter_by(activo=True).order_by(Medicamento.nombre).all()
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
            return render_template('compras/nueva.html', proveedores=proveedores, medicamentos=medicamentos)

        total = sum(it['cantidad'] * it['precio'] for it in items)
        compra = Compra(
            numero=gen_numero(),
            proveedor_id=int(f['proveedor_id']),
            usuario_id=current_user.id,
            subtotal=total,
            total=total,
            estado=f.get('estado', 'recibida'),
            observaciones=f.get('observaciones'),
        )
        db.session.add(compra)
        db.session.flush()

        for it in items:
            dc = DetalleCompra(
                compra_id=compra.id,
                medicamento_id=it['med_id'],
                cantidad=it['cantidad'],
                precio_unitario=it['precio'],
                subtotal=it['cantidad'] * it['precio']
            )
            db.session.add(dc)
            if compra.estado == 'recibida':
                med = Medicamento.query.get(it['med_id'])
                med.stock += it['cantidad']
                med.precio_compra = it['precio']

        db.session.commit()
        flash(f'Compra {compra.numero} registrada.', 'success')
        return redirect(url_for('compras.index'))
    return render_template('compras/nueva.html', proveedores=proveedores, medicamentos=medicamentos)

@compras_bp.route('/ver/<int:id>')
@login_required
def ver(id):
    compra = Compra.query.get_or_404(id)
    return render_template('compras/ver.html', compra=compra)
