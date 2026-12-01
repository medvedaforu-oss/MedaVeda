#!/usr/bin/env bash
# Source before ANY psql operation in a mutating test runner. No connection or SQL.
# CI uses its explicitly mounted /tmp socket; TCP/service/URI targets fail closed.
medveda_guard_dir=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
medveda_pg_host=${PGHOST:-}
medveda_pg_port=${PGPORT:-5432}
medveda_pg_user=${PGUSER:-postgres}
medveda_pg_database=${1:-}
if ! python3 - "$medveda_guard_dir" "$medveda_pg_host" "$medveda_pg_database" "$medveda_pg_port" "$medveda_pg_user" <<'PY'
import runpy, sys
try:
    runner = runpy.run_path(sys.argv[1] + '/run-play-lane-checks.py')
    runner['local_environment'](sys.argv[2], sys.argv[3], int(sys.argv[4]), sys.argv[5])
except (ValueError, OSError):
    print('BLOCKED: explicit disposable database and real canonical /tmp Unix socket required; no SQL executed', file=sys.stderr)
    raise SystemExit(2)
PY
then return 2; fi
# Remove every inherited libpq option, including service/hostaddr/startup options
# and implicit credential files, before the first create/drop or fixture write.
for medveda_pg_key in ${!PG@}; do unset "$medveda_pg_key"; done
export PGHOST="$medveda_pg_host" PGPORT="$medveda_pg_port" PGUSER="$medveda_pg_user"
export PGDATABASE="$medveda_pg_database" PGPASSFILE=/dev/null PGCONNECT_TIMEOUT=2
export PGAPPNAME=medveda-disposable-play-tests
export PGOPTIONS='-c search_path=public,extensions -c statement_timeout=30000 -c lock_timeout=5000'
