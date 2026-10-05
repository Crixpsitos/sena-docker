import os

import psycopg
from fastapi import FastAPI, HTTPException

app = FastAPI()


def conexion():
    return psycopg.connect(
        host=os.environ["DB_HOST"],
        port=os.environ.get("DB_PORT", "5432"),
        dbname=os.environ["DB_NAME"],
        user=os.environ.get("DB_USER", "postgres"),
        password=os.environ["DB_ADMIN_PASSWORD"],
        connect_timeout=3,
    )


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/db")
def db():
    try:
        with conexion() as conn:
            version = conn.execute("SELECT version()").fetchone()[0]
        return {"database": "ok", "version": version}
    except Exception:
        raise HTTPException(status_code=503, detail="database unavailable")


@app.get("/visitas")
def visitas():
    try:
        with conexion() as conn:
            conn.execute(
                "CREATE TABLE IF NOT EXISTS visitas ("
                "id SERIAL PRIMARY KEY, creada TIMESTAMPTZ DEFAULT now())"
            )
            conn.execute("INSERT INTO visitas DEFAULT VALUES")
            total = conn.execute("SELECT count(*) FROM visitas").fetchone()[0]
        return {"visitas": total}
    except Exception:
        raise HTTPException(status_code=503, detail="database unavailable")
