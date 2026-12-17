"""Adiciona e preenche colunas media_rota, percentil25_rota, percentil50_rota na tabela de preços."""

import sqlite3
import pandas as pd
from pathlib import Path

raiz = Path(__file__).parent.parent
conn = sqlite3.connect(raiz / "banco.db")
cursor = conn.cursor()

df = pd.read_sql("""
    SELECT r.rota_id, p.preco_id, p.preco
    FROM rotas r
    JOIN voos v ON r.rota_id = v.rota_id
    JOIN precos p ON v.voo_id = p.voo_id
""", conn)

media = df.groupby("rota_id")["preco"].mean()
p25 = df.groupby("rota_id")["preco"].quantile(0.25)
p50 = df.groupby("rota_id")["preco"].quantile(0.50)

cursor.execute("ALTER TABLE precos ADD COLUMN media_rota REAL")
cursor.execute("ALTER TABLE precos ADD COLUMN percentil25_rota REAL")
cursor.execute("ALTER TABLE precos ADD COLUMN percentil50_rota REAL")

for preco_id, rota_id in zip(df["preco_id"], df["rota_id"]):
    cursor.execute("""
        UPDATE precos SET media_rota = ?, percentil25_rota = ?, percentil50_rota = ? 
        WHERE preco_id = ?""",
        (media[rota_id], p25[rota_id], p50[rota_id], preco_id),
    )

conn.commit()
conn.close()