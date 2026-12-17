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
rotas = df[["origem", "destino"]].drop_duplicates()
for _, linha in rotas.iterrows():
    descricao = f"{linha['origem']} -> {linha['destino']}"
    cursor.execute(
        "INSERT OR IGNORE INTO rotas (origem, destino, descricao) VALUES (?, ?, ?)",
        (linha["origem"], linha["destino"], descricao),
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



""" Criação de Tabelas, as tabelas foram criadas originalmente no software DBeaver,
porém para fins do projeto decidi anexar o código usado aqui.

CREATE TABLE rotas (
	rota_id INTEGER PRIMARY KEY AUTOINCREMENT,
	origem TEXT NOT NULL,
	destino TEXT NOT NULL,
	descricao TEXT
);

CREATE TABLE voos (
	voo_id INTEGER PRIMARY KEY AUTOINCREMENT,
	rota_id INTEGER NOT NULL,
	numero_voo TEXT NOT NULL,
	companhia TEXT NOT NULL,
	data_voo TEXT,
	FOREIGN KEY (rota_id) REFERENCES rotas(rota_id)
);

CREATE TABLE precos (
	preco_id INTEGER PRIMARY KEY AUTOINCREMENT,
	voo_id INTEGER NOT NULL,
	preco REAL NOT NULL,
	data_coleta TEXT,
	FOREIGN KEY (voo_id) REFERENCES voos(voo_id)
);
"""