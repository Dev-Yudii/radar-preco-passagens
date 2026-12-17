from flask import Flask, render_template, request, redirect
import sqlite3
from pathlib import Path

def get_conn():
    DB_PATH = Path(__file__).parent / 'banco.db'
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    return conn

def classificar(preco, p25, p50):
    if preco < p25:
        return 'Ótimo preço'
    elif preco < p50:
        return 'Bom preço'
    else:
        return 'Preço acima da média'


emoji = {'Ótimo preço': '🟢', 'Bom preço': '🟡', 'Preço acima da média': '🔴'}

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
    try:
        rota_id = int(request.args.get('rota_id'))
    except (TypeError, ValueError):
        return redirect('/')

    rota_id = int(request.args.get('rota_id'))
    
    sql = """
        SELECT p.data_coleta, v.companhia, v.numero_voo, p.preco, p.preco_id, p.percentil25_rota, p.percentil50_rota
        FROM precos p
        JOIN voos v ON p.voo_id = v.voo_id
        WHERE v.rota_id = ?
        ORDER BY p.data_coleta DESC
    """

    conn = get_conn()
    cursor = conn.cursor()
    cursor.execute(sql, (rota_id,))
    precos = cursor.fetchall()
    if not precos:
        return redirect('/')
    cursor.execute("SELECT descricao FROM rotas WHERE rota_id = ?", (rota_id,))
    descricao = cursor.fetchone()['descricao']
    conn.close()

    data_referencia = precos[0]["data_coleta"]

    melhor = None
    for p in precos:
        if p["data_coleta"] != data_referencia:
            break
        if melhor is None or p["preco"] < melhor["preco"]:
            melhor = p

    tabela = []
    for p in precos:
        cls = classificar(p["preco"], p["percentil25_rota"], p["percentil50_rota"])
        tabela.append({
            "data": p["data_coleta"],
            "companhia": p["companhia"],
            "voo": p["numero_voo"],
            "preco": p["preco"],
            "classificacao": cls,
            "emoji": emoji[cls],
            "preco_id": p["preco_id"],
        })
    
    return render_template('resultado.html', descricao=descricao, melhor=melhor, tabela=tabela)

if __name__ == '__main__':
    app.run(debug=True)

    