#!/bin/bash
set -e

export PGDATA=/var/lib/postgresql/data
export POSTGRES_USER=postgres
export POSTGRES_PASSWORD=postgres
export POSTGRES_DB=opportunity_db
export LC_ALL=C.UTF-8
export LANG=C.UTF-8

mkdir -p /var/lib/postgresql/data
chown -R postgres:postgres /var/lib/postgresql/data

if [ -d "$PGDATA/base" ]; then
    rm -rf /var/lib/postgresql/data/*
fi

su - postgres -c "/usr/lib/postgresql/15/bin/initdb -D $PGDATA -E UTF8 --locale=C.UTF-8"

su - postgres -c "/usr/lib/postgresql/15/bin/pg_ctl -D $PGDATA -o '-p 5432' start"
sleep 3

su - postgres -c "/usr/lib/postgresql/15/bin/createdb -U postgres -E UTF8 $POSTGRES_DB"

export DATABASE_URL="postgresql://postgres:postgres@localhost:5432/opportunity_db"

alembic upgrade head

python seed.py

uvicorn app.main:app --host 0.0.0.0 --port 8000