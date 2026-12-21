#!/bin/bash
set -euo pipefail
umask 077
export TZ=Asia/Shanghai
export PGDATA=/var/lib/postgresql/data/db
install -d -o postgres -g postgres -m 700 "$PGDATA" /var/run/postgresql
pwfile=/var/lib/postgresql/data/dbpass
if [[ ! -s "$PGDATA/PG_VERSION" && ! -s "$pwfile" ]]; then
    od -An -N32 -tx1 /dev/urandom | tr -d ' \n' > "$pwfile"
    printf '\n' >> "$pwfile"
fi
test -s "$pwfile"
chown postgres:postgres "$pwfile"
chmod 600 "$pwfile"
if [[ ! -s "$PGDATA/PG_VERSION" ]]; then
    gosu postgres initdb --no-locale --encoding=UTF8 --auth-host=scram-sha-256 --auth-local=peer --pwfile="$pwfile"
fi
pids=()
shutdown() {
    trap - EXIT TERM INT
    for pid in "${pids[@]}"; do if kill -0 "$pid" 2>/dev/null; then kill -TERM "$pid"; fi; done
    wait
    if gosu postgres pg_ctl status >/dev/null; then gosu postgres pg_ctl stop -m fast -w; fi
}
trap shutdown EXIT
trap 'exit 0' TERM INT
gosu postgres pg_ctl -o "-c listen_addresses=127.0.0.1 -c port=55439 -c shared_buffers=96MB -c max_connections=60" -w start
for db in fineract_tenants fineract_default; do
    if [[ "$(gosu postgres psql -p 55439 -d postgres -Atc "SELECT 1 FROM pg_database WHERE datname='$db'")" != "1" ]]; then
        gosu postgres createdb -p 55439 "$db"
    fi
done
gosu nobody node web.mjs &
pids+=($!)
(
export FINERACT_SERVER_PORT=18443 SERVER_ADDRESS=127.0.0.1
export FINERACT_SERVER_SSL_ENABLED=false FINERACT_NODE_ID=1
export FINERACT_SECURITY_CORS_ALLOWED_ORIGIN_PATTERNS="http://127.0.0.1:$APP_PORT"
export FINERACT_HIKARI_JDBC_URL=jdbc:postgresql://127.0.0.1:55439/fineract_tenants
export FINERACT_HIKARI_USERNAME=postgres
FINERACT_HIKARI_PASSWORD="$(cat "$pwfile")"
export FINERACT_HIKARI_PASSWORD
export FINERACT_DEFAULT_TENANTDB_HOSTNAME=127.0.0.1 FINERACT_DEFAULT_TENANTDB_PORT=55439
export FINERACT_DEFAULT_TENANTDB_UID=postgres FINERACT_DEFAULT_TENANTDB_PWD="$FINERACT_HIKARI_PASSWORD"
export FINERACT_DEFAULT_TENANTDB_NAME=fineract_default FINERACT_DEFAULT_TENANTDB_TIMEZONE=Asia/Shanghai
export FINERACT_HIKARI_MINIMUM_IDLE=1 FINERACT_HIKARI_MAXIMUM_POOL_SIZE=8
export FINERACT_CONFIG_MIN_POOL_SIZE=1 FINERACT_CONFIG_MAX_POOL_SIZE=10
export FINERACT_SERVER_TOMCAT_THREADS_MAX=24 FINERACT_SERVER_TOMCAT_THREADS_MIN_SPARE=3
export HOME=/srv/fineract
exec gosu bank /opt/java/openjdk/bin/java -XX:ActiveProcessorCount=2 -Xms192m -Xmx896m -XX:+UseG1GC -Duser.timezone=Asia/Shanghai -jar fineract.jar --server.address=127.0.0.1
) &
pids+=($!)
while kill -0 "${pids[0]}" && kill -0 "${pids[1]}" && gosu postgres pg_ctl status >/dev/null; do sleep 5; done
exit 1
