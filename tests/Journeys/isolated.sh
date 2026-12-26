#!/bin/bash
# From the repository root. New disposable PostgreSQL cluster, loopback only, random credentials.
set -euo pipefail
umask 077
unset PGHOSTADDR PGDATABASE PGSERVICE PGSERVICEFILE PGOPTIONS PGUSER PGPASSWORD
LAB_DIR="$(mktemp -d /tmp/journeys677.XXXXXXXX)"
export LAB_DIR PGHOST=127.0.0.1 POSTGRES_USER=fixture677 POSTGRES_DB=imagine_crm_private_homologation
PGPORT=$(python3 -c 'import socket; s=socket.socket(); s.bind(("127.0.0.1",0)); print(s.getsockname()[1])')
PGPASSWORD=$(openssl rand -hex 32)
export PGPORT PGPASSWORD
trap 'pg_ctl -D "$LAB_DIR/data" -m fast stop >/dev/null 2>&1 || true; rm -rf -- "$LAB_DIR"' EXIT
printf '%s\n' "$PGPASSWORD" > "$LAB_DIR/once"
initdb --pwfile="$LAB_DIR/once" -A scram-sha-256 -U "$POSTGRES_USER" --encoding=UTF8 --locale=C -D "$LAB_DIR/data" >/dev/null
pg_ctl -D "$LAB_DIR/data" -l "$LAB_DIR/server.log" -o "-k '' -h 127.0.0.1 -p $PGPORT" start >/dev/null || { cat "$LAB_DIR/server.log"; exit 1; }
test "$(psql -XAt -U "$POSTGRES_USER" -d postgres -c 'SHOW data_directory')" = "$LAB_DIR/data"
createdb -U "$POSTGRES_USER" "$POSTGRES_DB"
psql -X -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d "$POSTGRES_DB" -f infra/homologation/schema.sql >/dev/null
for role in APP IAM ENROLLMENT OPERATOR; do
    export "CRM_PRIVATE_${role}_PASSWORD=$(openssl rand -hex 24)"
done
sh infra/homologation/20-runtime-roles.sh >/dev/null
"${PHP_BIN:-php}" tests/Journeys/catalog.php
"${PHP_BIN:-php}" tests/Journeys/flow.php
