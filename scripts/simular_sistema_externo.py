"""
Simula un sistema externo (ej: una base operacional o una API de ventas)
que va insertando filas nuevas en una tabla cruda, fuera del control de dbt.

dbt nunca ejecuta este script. Se corre a mano, aparte, cada vez que
querramos simular que "llegaron ventas nuevas" a la fuente.

Uso:
    python3 scripts/simular_sistema_externo.py              # usa dev.duckdb
    python3 scripts/simular_sistema_externo.py prod.duckdb   # usa el archivo indicado
"""

import duckdb
import random
import sys
from datetime import datetime

DB_PATH = sys.argv[1] if len(sys.argv) > 1 else "dev.duckdb"
RAW_SCHEMA = "raw"
RAW_TABLE = "raw_ventas"

PRODUCTOS = [
    ("Notebook", 1, 500000),
    ("Mouse", 1, 8000),
    ("Teclado", 1, 15000),
    ("Monitor", 1, 120000),
    ("Silla", 2, 55000),
    ("Escritorio", 2, 90000),
    ("Lampara", 2, 20000),
    ("Cuaderno", 3, 1500),
    ("Lapiz", 3, 500),
    ("Carpeta", 3, 2000),
]

N_FILAS_NUEVAS = 5


def main():
    con = duckdb.connect(DB_PATH)

    con.execute(f"CREATE SCHEMA IF NOT EXISTS {RAW_SCHEMA}")
    con.execute(f"""
        CREATE TABLE IF NOT EXISTS {RAW_SCHEMA}.{RAW_TABLE} (
            id INTEGER,
            producto VARCHAR,
            categoria_id INTEGER,
            precio INTEGER,
            cantidad INTEGER,
            fecha_venta DATE,
            fecha_carga TIMESTAMP
        )
    """)

    max_id = con.execute(
        f"SELECT COALESCE(MAX(id), 0) FROM {RAW_SCHEMA}.{RAW_TABLE}"
    ).fetchone()[0]

    ahora = datetime.now()
    nuevas_filas = []
    for i in range(1, N_FILAS_NUEVAS + 1):
        producto, categoria_id, precio = random.choice(PRODUCTOS)
        cantidad = random.randint(1, 8)
        nuevas_filas.append((
            max_id + i,
            producto,
            categoria_id,
            precio,
            cantidad,
            ahora.date(),
            ahora,
        ))

    con.executemany(
        f"INSERT INTO {RAW_SCHEMA}.{RAW_TABLE} VALUES (?, ?, ?, ?, ?, ?, ?)",
        nuevas_filas,
    )

    total = con.execute(f"SELECT COUNT(*) FROM {RAW_SCHEMA}.{RAW_TABLE}").fetchone()[0]

    print(f"Insertadas {N_FILAS_NUEVAS} filas nuevas (fecha_carga={ahora}).")
    print(f"Total acumulado en {RAW_SCHEMA}.{RAW_TABLE}: {total} filas.")

    con.close()


if __name__ == "__main__":
    main()
