from flask import Flask, render_template, request
import sqlite3
from pathlib import Path

def get_conn():
    DB_PATH = Path(__file__).parent / 'banco.db'
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    return conn

app = Flask(__name__)

@app.route('/')
def home():
    conn = get_conn()
    cursor = conn.cursor()
    cursor.execute("SELECT rota_id, descricao FROM rotas")
    rotas = cursor.fetchall()
    conn.close()

    return render_template('index.html', rotas=rotas)

@app.route('/rota')
def rota():
    rota_id = int(request.args.get('rota_id'))
    
    sql = """
        SELECT p.data_coleta, v.companhia, v.numero_voo, p.preco
        FROM precos p
        JOIN voos v ON p.voo_id = v.voo_id
        WHERE v.rota_id = ?
        ORDER BY p.data_coleta DESC
    """

    conn = get_conn()
    cursor = conn.cursor()
    cursor.execute(sql, (rota_id,))
    precos = cursor.fetchall()
    cursor.execute("SELECT descricao FROM rotas WHERE rota_id = ?", (rota_id,))
    descricao = cursor.fetchone()['descricao']
    conn.close()

    return render_template('resultado.html', precos=precos, descricao=descricao)

if __name__ == '__main__':
    app.run(debug=True)

    