import os

import psycopg
from fastapi import FastAPI, HTTPException

app = FastAPI()


def connect_db():
    return psycopg.connect(
        host=os.environ["DB_HOST"],
        port=int(os.getenv("DB_PORT", "5432")),
        dbname=os.environ["DB_NAME"],
        user=os.getenv("DB_USER", "postgres"),
        password=os.environ["DB_ADMIN_PASSWORD"],
        connect_timeout=5,
    )


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/db")
def db():
    try:
        with connect_db() as connection:
            version = connection.execute("SELECT version()").fetchone()[0]
        return {"version": version}
    except (psycopg.Error, KeyError, ValueError) as error:
        raise HTTPException(status_code=503, detail="Database unavailable") from error


@app.get("/visitas")
def visitas():
    try:
        with connect_db() as connection:
            connection.execute("CREATE TABLE IF NOT EXISTS visitas (id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY)")
            connection.execute("INSERT INTO visitas DEFAULT VALUES")
            total = connection.execute("SELECT COUNT(*) FROM visitas").fetchone()[0]
        return {"total": total}
    except (psycopg.Error, KeyError, ValueError) as error:
        raise HTTPException(status_code=503, detail="Database unavailable") from error
