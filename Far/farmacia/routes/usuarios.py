from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from models.usuario import Usuario
from app import db, bcrypt

usuarios_bp = Blueprint('usuarios', __name__, url_prefix='/usuarios')

def admin_required(f):
    from functools import wraps
    @wraps(f)
    def decorated(*args, **kwargs):
        if current_user.rol != 'administrador':
            flash('Acceso solo para administradores.', 'danger')
            return redirect(url_for('dashboard.index'))
        return f(*args, **kwargs)
    return decorated

@usuarios_bp.route('/')
@login_required
@admin_required
def index():
    usuarios = Usuario.query.order_by(Usuario.nombre).all()
    return render_template('usuarios/index.html', usuarios=usuarios)

@usuarios_bp.route('/nuevo', methods=['GET', 'POST'])
@login_required
@admin_required
def nuevo():
    if request.method == 'POST':
        f = request.form
        if Usuario.query.filter_by(email=f['email']).first():
            flash('El correo ya está registrado.', 'warning')
            return render_template('usuarios/form.html', u=None, roles=Usuario.ROLES)
        u = Usuario(
            nombre=f['nombre'],
            email=f['email'],
            password=bcrypt.generate_password_hash(f['password']).decode('utf-8'),
            rol=f['rol'],
            activo='activo' in f
        )
        db.session.add(u)
        db.session.commit()
        flash('Usuario creado.', 'success')
        return redirect(url_for('usuarios.index'))
    return render_template('usuarios/form.html', u=None, roles=Usuario.ROLES)

@usuarios_bp.route('/editar/<int:id>', methods=['GET', 'POST'])
@login_required
@admin_required
def editar(id):
    u = Usuario.query.get_or_404(id)
    if request.method == 'POST':
        f = request.form
        u.nombre = f['nombre']
        u.email = f['email']
        u.rol = f['rol']
        u.activo = 'activo' in f
        if f.get('password'):
            u.password = bcrypt.generate_password_hash(f['password']).decode('utf-8')
        db.session.commit()
        flash('Usuario actualizado.', 'success')
        return redirect(url_for('usuarios.index'))
    return render_template('usuarios/form.html', u=u, roles=Usuario.ROLES)

@usuarios_bp.route('/eliminar/<int:id>', methods=['POST'])
@login_required
@admin_required
def eliminar(id):
    u = Usuario.query.get_or_404(id)
    if u.id == current_user.id:
        flash('No puedes eliminarte a ti mismo.', 'warning')
        return redirect(url_for('usuarios.index'))
    u.activo = False
    db.session.commit()
    flash('Usuario desactivado.', 'success')
    return redirect(url_for('usuarios.index'))
