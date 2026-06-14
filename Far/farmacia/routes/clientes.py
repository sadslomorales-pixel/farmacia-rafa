from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from models.cliente import Cliente
from app import db

clientes_bp = Blueprint('clientes', __name__, url_prefix='/clientes')

def gen_codigo():
    last = Cliente.query.order_by(Cliente.id.desc()).first()
    num = (last.id + 1) if last else 1
    return f'CLI{num:04d}'

@clientes_bp.route('/')
@login_required
def index():
    q = request.args.get('q', '')
    query = Cliente.query.filter_by(activo=True)
    if q:
        query = query.filter(Cliente.nombre.ilike(f'%{q}%') | Cliente.telefono.ilike(f'%{q}%'))
    clientes = query.order_by(Cliente.nombre).all()
    return render_template('clientes/index.html', clientes=clientes, q=q)

@clientes_bp.route('/nuevo', methods=['GET', 'POST'])
@login_required
def nuevo():
    if request.method == 'POST':
        f = request.form
        cli = Cliente(
            codigo=gen_codigo(),
            nombre=f['nombre'],
            telefono=f.get('telefono'),
            email=f.get('email'),
            direccion=f.get('direccion'),
            nit=f.get('nit'),
        )
        db.session.add(cli)
        db.session.commit()
        flash('Cliente registrado.', 'success')
        return redirect(url_for('clientes.index'))
    return render_template('clientes/form.html', cli=None, codigo=gen_codigo())

@clientes_bp.route('/editar/<int:id>', methods=['GET', 'POST'])
@login_required
def editar(id):
    cli = Cliente.query.get_or_404(id)
    if request.method == 'POST':
        f = request.form
        cli.nombre = f['nombre']
        cli.telefono = f.get('telefono')
        cli.email = f.get('email')
        cli.direccion = f.get('direccion')
        cli.nit = f.get('nit')
        db.session.commit()
        flash('Cliente actualizado.', 'success')
        return redirect(url_for('clientes.index'))
    return render_template('clientes/form.html', cli=cli, codigo=cli.codigo)

@clientes_bp.route('/eliminar/<int:id>', methods=['POST'])
@login_required
def eliminar(id):
    if current_user.rol not in ['administrador']:
        flash('Sin permisos.', 'danger')
        return redirect(url_for('clientes.index'))
    cli = Cliente.query.get_or_404(id)
    cli.activo = False
    db.session.commit()
    flash('Cliente eliminado.', 'success')
    return redirect(url_for('clientes.index'))
