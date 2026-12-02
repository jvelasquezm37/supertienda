#!/usr/bin/env bash
set -o errexit

pip install -r requirements.txt

cd mi_proyecto
python manage.py collectstatic --no-input
python manage.py migrate --no-input
python manage.py configurar_supertienda

# Carga los datos iniciales solo si la base de datos está vacía
python manage.py shell -c "import sys; from inventario.models import Producto; sys.exit(0 if Producto.objects.exists() else 1)" || python manage.py loaddata datos_iniciales.json

# Superusuario (solo si se definen las variables DJANGO_SUPERUSER_*)
if [[ -n "${DJANGO_SUPERUSER_USERNAME:-}" ]]; then
  python manage.py createsuperuser --noinput || true
fi
