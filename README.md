# Gestor de Fechas (Tkinter)

Sistema de escritorio en Python con Tkinter para visualizar meses, años dinámicos y administrar fechas.

## Instalación

```bash
python -m venv .venv
# Activar entorno (Linux/macOS): source .venv/bin/activate
# Activar entorno (Windows PowerShell): .venv\Scripts\Activate.ps1

pip install -e .
```

## Configuración de Supabase

Creá un archivo `.env` en la raíz de `Agenda/` con:

```dotenv
SUPABASE_URL=https://tu-proyecto.supabase.co
SUPABASE_KEY=tu_clave_publica
```

La estructura inicial de Supabase está documentada en
[`estructura_tabla_supabase.txt`](./estructura_tabla_supabase.txt). Antes de
ejecutar la aplicación con el esquema normalizado:

1. Hacé un respaldo de la tabla `turnos`.
2. Abrí el SQL Editor de Supabase y ejecutá una sola vez
   [`migrations/001_normalizar_turnos.sql`](./migrations/001_normalizar_turnos.sql).
   La migración crea `clientes` y `tipos_trenzas`, relaciona los turnos
   existentes y luego elimina de `turnos` los campos reemplazados por claves
   foráneas. Conserva clientes separados si solo coincide el teléfono, para no
   unir personas distintas.
3. La migración habilita RLS y aplica políticas por usuario en las tres tablas.

## Ejecución

```bash
python -m gestor_fechas.main
```
