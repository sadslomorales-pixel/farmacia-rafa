from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from models.categoria import Categoria
from app import db

categorias_bp = Blueprint('categorias', __name__, url_prefix='/categorias')

@categorias_bp.route('/')
@login_required
def index():
    categorias = Categoria.query.order_by(Categoria.nombre).all()
    return render_template('categorias/index.html', categorias=categorias)

@categorias_bp.route('/nueva', methods=['GET', 'POST'])
@login_required
def nueva():
    if current_user.rol not in ['administrador', 'farmaceutico']:
        flash('Sin permisos.', 'danger')
        return redirect(url_for('categorias.index'))
    if request.method == 'POST':
        nombre = request.form['nombre'].strip()
        if Categoria.query.filter_by(nombre=nombre).first():
            flash('Ya existe esa categoría.', 'warning')
        else:
            db.session.add(Categoria(nombre=nombre, descripcion=request.form.get('descripcion')))
            db.session.commit()
            flash('Categoría creada.', 'success')
        return redirect(url_for('categorias.index'))
    return render_template('categorias/form.html', cat=None)

@categorias_bp.route('/editar/<int:id>', methods=['GET', 'POST'])
@login_required
def editar(id):
    if current_user.rol not in ['administrador', 'farmaceutico']:
        flash('Sin permisos.', 'danger')
        return redirect(url_for('categorias.index'))
    cat = Categoria.query.get_or_404(id)
    if request.method == 'POST':
        cat.nombre = request.form['nombre'].strip()
        cat.descripcion = request.form.get('descripcion')
        db.session.commit()
        flash('Categoría actualizada.', 'success')
        return redirect(url_for('categorias.index'))
    return render_template('categorias/form.html', cat=cat)

@categorias_bp.route('/eliminar/<int:id>', methods=['POST'])
@login_required
def eliminar(id):
    if current_user.rol != 'administrador':
        flash('Sin permisos.', 'danger')
        return redirect(url_for('categorias.index'))
    cat = Categoria.query.get_or_404(id)
    if cat.medicamentos:
        flash('No se puede eliminar: tiene medicamentos asociados.', 'warning')
    else:
        db.session.delete(cat)
        db.session.commit()
        flash('Categoría eliminada.', 'success')
    return redirect(url_for('categorias.index'))
