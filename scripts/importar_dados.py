import sqlite3
import pandas as pd
from pathlib import Path

raiz = Path(__file__).parent.parent
caminho_csv = raiz / "data" / "raw" / "precos-ficticios.csv"
caminho_db = raiz / "banco.db"

df = pd.read_csv(caminho_csv)
conn = sqlite3.connect(str(caminho_db))
cursor = conn.cursor()


# Cria tabela de rotas
rotas = df[["origem", "destino"]].drop_duplicates() # Dropa duplicados para gerar rotas únicas
for _, linha in rotas.iterrows():
    cursor.execute(
        "INSERT OR IGNORE INTO rotas (origem, destino) VALUES (?, ?)", # Previne SQL injection e evita duplicatas
        (linha["origem"], linha["destino"]),
    )
conn.commit()

# Cria um mapa para recuperar o ID das rotas, necessário para popular a tabela de voos com a FK
mapa_rotas = pd.read_sql_query("SELECT rota_id, origem, destino FROM rotas", conn)
# Juntando essa coluna ao DataFrame original
df = df.merge(mapa_rotas, on=["origem", "destino"], how="left")


# Criar a tabela de voos
voos = df[["rota_id", "numero_voo", "companhia", "data"]].drop_duplicates()
for _, linha in voos.iterrows():
    cursor.execute(
        "INSERT OR IGNORE INTO voos (rota_id, numero_voo, companhia, data_voo) VALUES (?, ?, ?, ?)",
        (int(linha["rota_id"]), linha["numero_voo"], linha["companhia"], linha["data"]),
    )
conn.commit()

# Recuperar o ID dos voos para popular a tabela de preços
mapa_voos = pd.read_sql_query("SELECT voo_id, rota_id, numero_voo, companhia, data_voo FROM voos", conn)
# Juntando essa coluna ao DataFrame original
df = df.merge(mapa_voos, left_on=["rota_id", "numero_voo", "companhia", "data"], right_on=["rota_id", "numero_voo", "companhia", "data_voo"], how="left")

# Criar a tabela de preços
for _, linha in df.iterrows():
    cursor.execute(
        "INSERT OR IGNORE INTO precos (voo_id, preco, data_coleta) VALUES (?, ?, ?)",
        (int(linha["voo_id"]), float(linha["preco"]), linha["data"]),
    )
conn.commit()
conn.close()
