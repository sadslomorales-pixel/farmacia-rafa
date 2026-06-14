from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from models.medicamento import Medicamento
from models.categoria import Categoria
from app import db
from datetime import datetime

medicamentos_bp = Blueprint('medicamentos', __name__, url_prefix='/medicamentos')

def gen_codigo():
    last = Medicamento.query.order_by(Medicamento.id.desc()).first()
    num = (last.id + 1) if last else 1
    return f'MED{num:04d}'

@medicamentos_bp.route('/')
@login_required
def index():
    q = request.args.get('q', '')
    cat_id = request.args.get('categoria', '')
    query = Medicamento.query.filter_by(activo=True)
    if q:
        query = query.filter(Medicamento.nombre.ilike(f'%{q}%') | Medicamento.codigo.ilike(f'%{q}%'))
    if cat_id:
        query = query.filter_by(categoria_id=cat_id)
    medicamentos = query.order_by(Medicamento.nombre).all()
    categorias = Categoria.query.order_by(Categoria.nombre).all()
    return render_template('medicamentos/index.html', medicamentos=medicamentos, categorias=categorias, q=q, cat_id=cat_id)

@medicamentos_bp.route('/nuevo', methods=['GET', 'POST'])
@login_required
def nuevo():
    if current_user.rol not in ['administrador', 'farmaceutico']:
        flash('Sin permisos.', 'danger')
        return redirect(url_for('medicamentos.index'))
    categorias = Categoria.query.order_by(Categoria.nombre).all()
    if request.method == 'POST':
        f = request.form
        fecha_venc = None
        if f.get('fecha_vencimiento'):
            try:
                fecha_venc = datetime.strptime(f['fecha_vencimiento'], '%Y-%m-%d').date()
            except:
                pass
        med = Medicamento(
            codigo=f.get('codigo') or gen_codigo(),
            nombre=f['nombre'],
            descripcion=f.get('descripcion'),
            categoria_id=int(f['categoria_id']),
            laboratorio=f.get('laboratorio'),
            presentacion=f.get('presentacion'),
            precio_compra=float(f.get('precio_compra') or 0),
            precio_venta=float(f.get('precio_venta') or 0),
            stock=int(f.get('stock') or 0),
            stock_minimo=int(f.get('stock_minimo') or 5),
            fecha_vencimiento=fecha_venc,
            requiere_receta='requiere_receta' in f
        )
        db.session.add(med)
        db.session.commit()
        flash('Medicamento registrado correctamente.', 'success')
        return redirect(url_for('medicamentos.index'))
    return render_template('medicamentos/form.html', categorias=categorias, med=None, codigo=gen_codigo())

@medicamentos_bp.route('/editar/<int:id>', methods=['GET', 'POST'])
@login_required
def editar(id):
    if current_user.rol not in ['administrador', 'farmaceutico']:
        flash('Sin permisos.', 'danger')
        return redirect(url_for('medicamentos.index'))
    med = Medicamento.query.get_or_404(id)
    categorias = Categoria.query.order_by(Categoria.nombre).all()
    if request.method == 'POST':
        f = request.form
        fecha_venc = None
        if f.get('fecha_vencimiento'):
            try:
                fecha_venc = datetime.strptime(f['fecha_vencimiento'], '%Y-%m-%d').date()
            except:
                pass
        med.nombre = f['nombre']
        med.descripcion = f.get('descripcion')
        med.categoria_id = int(f['categoria_id'])
        med.laboratorio = f.get('laboratorio')
        med.presentacion = f.get('presentacion')
        med.precio_compra = float(f.get('precio_compra') or 0)
        med.precio_venta = float(f.get('precio_venta') or 0)
        med.stock = int(f.get('stock') or 0)
        med.stock_minimo = int(f.get('stock_minimo') or 5)
        med.fecha_vencimiento = fecha_venc
        med.requiere_receta = 'requiere_receta' in f
        db.session.commit()
        flash('Medicamento actualizado.', 'success')
        return redirect(url_for('medicamentos.index'))
    return render_template('medicamentos/form.html', categorias=categorias, med=med, codigo=med.codigo)

@medicamentos_bp.route('/eliminar/<int:id>', methods=['POST'])
@login_required
def eliminar(id):
    if current_user.rol != 'administrador':
        flash('Sin permisos.', 'danger')
        return redirect(url_for('medicamentos.index'))
    med = Medicamento.query.get_or_404(id)
    med.activo = False
    db.session.commit()
    flash('Medicamento eliminado.', 'success')
    return redirect(url_for('medicamentos.index'))

@medicamentos_bp.route('/buscar_json')
@login_required
def buscar_json():
    q = request.args.get('q', '')
    meds = Medicamento.query.filter(
        Medicamento.nombre.ilike(f'%{q}%'),
        Medicamento.activo == True,
        Medicamento.stock > 0
    ).limit(10).all()
    return jsonify([{
        'id': m.id, 'nombre': m.nombre, 'codigo': m.codigo,
        'precio': m.precio_venta, 'stock': m.stock
    } for m in meds])
