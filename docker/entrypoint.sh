#!/bin/bash
set -e

echo "Esperando a que la base de datos este disponible..."
until python3 -c "
import socket, os
host = os.environ.get('POSTGRES_HOST', 'postgres')
port = int(os.environ.get('POSTGRES_PORT', '5432'))
s = socket.create_connection((host, port), timeout=2)
s.close()
" 2>/dev/null; do
    sleep 1
done

echo "Base de datos disponible. Ejecutando migraciones de Alembic..."
alembic -c migrations/alembic.ini upgrade head

echo "Migraciones aplicadas. Iniciando aplicacion..."
exec "$@"
