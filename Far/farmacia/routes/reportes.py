from flask import Blueprint, render_template, request, make_response, send_file
from flask_login import login_required
from models.venta import Venta, DetalleVenta
from models.medicamento import Medicamento
from models.compra import Compra
from app import db
from sqlalchemy import func
from datetime import datetime, timedelta
import io

reportes_bp = Blueprint('reportes', __name__, url_prefix='/reportes')

@reportes_bp.route('/')
@login_required
def index():
    return render_template('reportes/index.html')

@reportes_bp.route('/ventas')
@login_required
def ventas():
    fecha_desde = request.args.get('fecha_desde', (datetime.utcnow() - timedelta(days=30)).strftime('%Y-%m-%d'))
    fecha_hasta = request.args.get('fecha_hasta', datetime.utcnow().strftime('%Y-%m-%d'))
    ventas = Venta.query.filter(
        Venta.created_at >= fecha_desde,
        Venta.created_at <= fecha_hasta + ' 23:59:59',
        Venta.estado == 'completada'
    ).order_by(Venta.created_at.desc()).all()
    total = sum(v.total for v in ventas)
    return render_template('reportes/ventas.html', ventas=ventas, total=total,
                           fecha_desde=fecha_desde, fecha_hasta=fecha_hasta)

@reportes_bp.route('/inventario')
@login_required
def inventario():
    medicamentos = Medicamento.query.filter_by(activo=True).order_by(Medicamento.nombre).all()
    valor_total = sum(m.stock * m.precio_venta for m in medicamentos)
    return render_template('reportes/inventario.html', medicamentos=medicamentos, valor_total=valor_total)

@reportes_bp.route('/ventas/excel')
@login_required
def ventas_excel():
    try:
        import openpyxl
        from openpyxl.styles import Font, PatternFill, Alignment
    except ImportError:
        from flask import flash
        flash('openpyxl no disponible.', 'danger')
        return redirect(url_for('reportes.ventas'))

    fecha_desde = request.args.get('fecha_desde', (datetime.utcnow() - timedelta(days=30)).strftime('%Y-%m-%d'))
    fecha_hasta = request.args.get('fecha_hasta', datetime.utcnow().strftime('%Y-%m-%d'))
    ventas = Venta.query.filter(
        Venta.created_at >= fecha_desde,
        Venta.created_at <= fecha_hasta + ' 23:59:59',
        Venta.estado == 'completada'
    ).order_by(Venta.created_at.desc()).all()

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = 'Ventas'
    headers = ['Número', 'Fecha', 'Cliente', 'Subtotal', 'Descuento', 'Total', 'Método Pago']
    header_font = Font(bold=True, color='FFFFFF')
    header_fill = PatternFill(start_color='1565C0', end_color='1565C0', fill_type='solid')
    for col, h in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col, value=h)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal='center')

    for row, v in enumerate(ventas, 2):
        ws.cell(row=row, column=1, value=v.numero)
        ws.cell(row=row, column=2, value=v.created_at.strftime('%d/%m/%Y %H:%M'))
        ws.cell(row=row, column=3, value=v.cliente.nombre if v.cliente else 'Consumidor Final')
        ws.cell(row=row, column=4, value=v.subtotal)
        ws.cell(row=row, column=5, value=v.descuento)
        ws.cell(row=row, column=6, value=v.total)
        ws.cell(row=row, column=7, value=v.metodo_pago)

    for col in ws.columns:
        max_len = max(len(str(cell.value or '')) for cell in col)
        ws.column_dimensions[col[0].column_letter].width = max_len + 4

    output = io.BytesIO()
    wb.save(output)
    output.seek(0)
    return send_file(output, download_name=f'ventas_{fecha_desde}_{fecha_hasta}.xlsx',
                     as_attachment=True, mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')

@reportes_bp.route('/inventario/excel')
@login_required
def inventario_excel():
    try:
        import openpyxl
        from openpyxl.styles import Font, PatternFill, Alignment
    except ImportError:
        from flask import flash
        flash('openpyxl no disponible.', 'danger')
        return redirect(url_for('reportes.inventario'))

    medicamentos = Medicamento.query.filter_by(activo=True).order_by(Medicamento.nombre).all()
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = 'Inventario'
    headers = ['Código', 'Nombre', 'Categoría', 'Stock', 'Stock Mín.', 'P. Compra', 'P. Venta', 'Valor Total']
    header_font = Font(bold=True, color='FFFFFF')
    header_fill = PatternFill(start_color='1565C0', end_color='1565C0', fill_type='solid')
    for col, h in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col, value=h)
        cell.font = header_font
        cell.fill = header_fill

    for row, m in enumerate(medicamentos, 2):
        ws.cell(row=row, column=1, value=m.codigo)
        ws.cell(row=row, column=2, value=m.nombre)
        ws.cell(row=row, column=3, value=m.categoria.nombre)
        ws.cell(row=row, column=4, value=m.stock)
        ws.cell(row=row, column=5, value=m.stock_minimo)
        ws.cell(row=row, column=6, value=m.precio_compra)
        ws.cell(row=row, column=7, value=m.precio_venta)
        ws.cell(row=row, column=8, value=round(m.stock * m.precio_venta, 2))

    for col in ws.columns:
        max_len = max(len(str(cell.value or '')) for cell in col)
        ws.column_dimensions[col[0].column_letter].width = max_len + 4

    output = io.BytesIO()
    wb.save(output)
    output.seek(0)
    return send_file(output, download_name='inventario.xlsx',
                     as_attachment=True, mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')

@reportes_bp.route('/ventas/pdf')
@login_required
def ventas_pdf():
    try:
        from reportlab.lib.pagesizes import letter
        from reportlab.lib import colors
        from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
        from reportlab.lib.styles import getSampleStyleSheet
    except ImportError:
        from flask import flash
        flash('reportlab no disponible.', 'danger')
        return redirect(url_for('reportes.ventas'))

    fecha_desde = request.args.get('fecha_desde', (datetime.utcnow() - timedelta(days=30)).strftime('%Y-%m-%d'))
    fecha_hasta = request.args.get('fecha_hasta', datetime.utcnow().strftime('%Y-%m-%d'))
    ventas = Venta.query.filter(
        Venta.created_at >= fecha_desde,
        Venta.created_at <= fecha_hasta + ' 23:59:59',
        Venta.estado == 'completada'
    ).order_by(Venta.created_at.desc()).all()

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter)
    styles = getSampleStyleSheet()
    elements = []

    elements.append(Paragraph('FARMACIA RAFÁ - Reporte de Ventas', styles['Title']))
    elements.append(Paragraph(f'Período: {fecha_desde} al {fecha_hasta}', styles['Normal']))
    elements.append(Spacer(1, 12))

    data = [['Número', 'Fecha', 'Cliente', 'Total']]
    for v in ventas:
        data.append([v.numero, v.created_at.strftime('%d/%m/%Y'),
                     v.cliente.nombre if v.cliente else 'Consumidor Final', f'Q{v.total:.2f}'])
    data.append(['', '', 'TOTAL', f'Q{sum(v.total for v in ventas):.2f}'])

    t = Table(data)
    t.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#1565C0')),
        ('TEXTCOLOR', (0,0), (-1,0), colors.white),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('GRID', (0,0), (-1,-1), 0.5, colors.grey),
        ('BACKGROUND', (0,-1), (-1,-1), colors.HexColor('#E3F2FD')),
        ('FONTNAME', (0,-1), (-1,-1), 'Helvetica-Bold'),
        ('ROWBACKGROUNDS', (0,1), (-1,-2), [colors.white, colors.HexColor('#F5F5F5')]),
    ]))
    elements.append(t)
    doc.build(elements)
    buffer.seek(0)
    return send_file(buffer, download_name=f'ventas_{fecha_desde}_{fecha_hasta}.pdf',
                     as_attachment=True, mimetype='application/pdf')
