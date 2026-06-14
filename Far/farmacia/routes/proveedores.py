from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from models.proveedor import Proveedor
from app import db

proveedores_bp = Blueprint('proveedores', __name__, url_prefix='/proveedores')

def gen_codigo():
    last = Proveedor.query.order_by(Proveedor.id.desc()).first()
    num = (last.id + 1) if last else 1
    return f'PROV{num:04d}'

@proveedores_bp.route('/')
@login_required
def index():
    q = request.args.get('q', '')
    query = Proveedor.query.filter_by(activo=True)
    if q:
        query = query.filter(Proveedor.nombre.ilike(f'%{q}%'))
    proveedores = query.order_by(Proveedor.nombre).all()
    return render_template('proveedores/index.html', proveedores=proveedores, q=q)

@proveedores_bp.route('/nuevo', methods=['GET', 'POST'])
@login_required
def nuevo():
    if current_user.rol not in ['administrador', 'farmaceutico']:
        flash('Sin permisos.', 'danger')
        return redirect(url_for('proveedores.index'))
    if request.method == 'POST':
        f = request.form
        prov = Proveedor(
            codigo=gen_codigo(),
            nombre=f['nombre'],
            contacto=f.get('contacto'),
            telefono=f.get('telefono'),
            email=f.get('email'),
            direccion=f.get('direccion'),
            nit=f.get('nit'),
        )
        db.session.add(prov)
        db.session.commit()
        flash('Proveedor registrado.', 'success')
        return redirect(url_for('proveedores.index'))
    return render_template('proveedores/form.html', prov=None, codigo=gen_codigo())

@proveedores_bp.route('/editar/<int:id>', methods=['GET', 'POST'])
@login_required
def editar(id):
    if current_user.rol not in ['administrador', 'farmaceutico']:
        flash('Sin permisos.', 'danger')
        return redirect(url_for('proveedores.index'))
    prov = Proveedor.query.get_or_404(id)
    if request.method == 'POST':
        f = request.form
        prov.nombre = f['nombre']
        prov.contacto = f.get('contacto')
        prov.telefono = f.get('telefono')
        prov.email = f.get('email')
        prov.direccion = f.get('direccion')
        prov.nit = f.get('nit')
        db.session.commit()
        flash('Proveedor actualizado.', 'success')
        return redirect(url_for('proveedores.index'))
    return render_template('proveedores/form.html', prov=prov, codigo=prov.codigo)

@proveedores_bp.route('/eliminar/<int:id>', methods=['POST'])
@login_required
def eliminar(id):
    if current_user.rol != 'administrador':
        flash('Sin permisos.', 'danger')
        return redirect(url_for('proveedores.index'))
    prov = Proveedor.query.get_or_404(id)
    prov.activo = False
    db.session.commit()
    flash('Proveedor eliminado.', 'success')
    return redirect(url_for('proveedores.index'))
