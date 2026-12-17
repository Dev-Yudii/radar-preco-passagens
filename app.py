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
cor = {'Ótimo preço': '#d1e7dd', 'Bom preço': '#fff3cd', 'Preço acima da média': '#f8d7da'}

app = Flask(__name__)

@app.route("/verificar")
def verificar():
    conn = get_conn()
    cursor = conn.cursor()
    cursor.execute("SELECT rota_id, descricao FROM rotas")
    rotas = cursor.fetchall()                     

    rota_arg = request.args.get("rota_id")         
    preco_arg = request.args.get("preco")
    erro = None                                    
    resultado = None

    if rota_arg is not None and preco_arg is not None:   
        try:
            rota_id = int(rota_arg)
            preco = float(preco_arg)               
            cursor.execute("""
                SELECT r.descricao, p.percentil25_rota, p.percentil50_rota
                FROM rotas r
                JOIN voos v ON r.rota_id = v.rota_id
                JOIN precos p ON v.voo_id = p.voo_id
                WHERE r.rota_id = ?
                LIMIT 1
            """, (rota_id,))                       
            stats = cursor.fetchone()
            if stats is None:
                erro = "Rota não encontrada ou sem histórico de preços."
            else:
                cls = classificar(preco, stats["percentil25_rota"], stats["percentil50_rota"])
                resultado = {
                    "descricao": stats["descricao"],
                    "preco": preco,
                    "p25": stats["percentil25_rota"],
                    "p50": stats["percentil50_rota"],
                    "classificacao": cls,
                    "emoji": emoji[cls],
                    "cor": cor[cls],
                }
        except (TypeError, ValueError):
            erro = "Escolha uma rota e digite um preço válido (ex.: 650 ou 650.50)."

    conn.close()
    return render_template("verificar.html", rotas=rotas, erro=erro, resultado=resultado)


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
        conn.close()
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

    