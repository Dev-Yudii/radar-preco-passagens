from flask import Flask, render_template, request
import sqlite3

def get_conn():
    conn = sqlite3.connect('banco.db')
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
    rota_id = request.args.get('rota_id')
    return f'Você escolheu a rota id={rota_id}'

    
if __name__ == '__main__':
    app.run(debug=True)

    