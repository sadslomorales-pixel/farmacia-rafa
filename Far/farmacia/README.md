# 💊 Farmacia Rafá — Sistema de Gestión

Sistema web profesional de farmacia desarrollado con Flask, SQLAlchemy y Bootstrap 5.

## 🚀 Inicio Rápido

```bash
pip install -r requirements.txt
python app.py
```

Abre tu navegador en: `http://localhost:5000`

## 🔑 Credenciales por Defecto

| Campo | Valor |
|-------|-------|
| Correo | `admin@farmacia.com` |
| Contraseña | `admin123` |

## 📦 Módulos

- ✅ Login con roles
- ✅ Dashboard con gráficas
- ✅ Medicamentos (CRUD completo)
- ✅ Categorías
- ✅ Inventario con filtros
- ✅ Clientes
- ✅ Proveedores
- ✅ Compras (actualiza stock automáticamente)
- ✅ Ventas (descuento, factura imprimible)
- ✅ Reportes en Excel y PDF
- ✅ Gestión de usuarios y roles

## 👤 Roles del Sistema

| Rol | Acceso |
|-----|--------|
| Administrador | Acceso total |
| Farmacéutico | Sin gestión de usuarios |
| Cajero | Ventas, clientes, consultas |
| Recepcionista | Solo consultas y clientes |

## 🚂 Deploy en Railway

1. Sube el proyecto a GitHub
2. Crea un nuevo proyecto en [Railway](https://railway.app)
3. Conecta el repositorio
4. Railway detecta el `Procfile` automáticamente
5. Agrega la variable de entorno `SECRET_KEY` con un valor seguro
6. (Opcional) Agrega un plugin de PostgreSQL y Railway configurará `DATABASE_URL` automáticamente

## 🗄️ Variables de Entorno

| Variable | Descripción | Default |
|----------|-------------|---------|
| `SECRET_KEY` | Clave secreta Flask | `farmacia-rafa-secret-2024` |
| `DATABASE_URL` | URL de base de datos | SQLite local |
| `PORT` | Puerto del servidor | `5000` |

## 🛠️ Tecnologías

- **Backend:** Flask 3.0, SQLAlchemy 2.0, Flask-Login, Flask-Bcrypt
- **Frontend:** Bootstrap 5.3, Bootstrap Icons, Chart.js
- **Reportes:** openpyxl (Excel), ReportLab (PDF)
- **DB:** SQLite (desarrollo) / PostgreSQL (producción)
- **Deploy:** Gunicorn + Railway/Heroku
