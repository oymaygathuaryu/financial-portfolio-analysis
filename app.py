from flask import Flask, render_template, request, redirect, url_for
import sqlite3
import os

app = Flask(__name__)

# Database faylını birbaşa ana qovluqda yaradırıq (Xətanın qarşısını tam almaq üçün)
DB_PATH = "portfolio.db"

def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    # Müəllimin istədiyi SQL cədvəl strukturu
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS assets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            amount REAL NOT NULL,
            buy_price REAL NOT NULL,
            current_price REAL NOT NULL,
            invested REAL,
            current_value REAL,
            profit_loss REAL,
            roi REAL
        )
    ''')
    conn.commit()
    conn.close()

@app.route('/')
def index():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM assets')
    assets = cursor.fetchall()
    
    # Ümumi hesabat (Summary)
    cursor.execute('SELECT SUM(invested), SUM(current_value) FROM assets')
    summary_data = cursor.fetchone()
    conn.close()
    
    total_invested = summary_data[0] if summary_data[0] else 0
    total_current_value = summary_data[1] if summary_data[1] else 0
    total_profit_loss = total_current_value - total_invested
    total_roi = (total_profit_loss / total_invested) * 100 if total_invested > 0 else 0
    
    summary = {
        "total_invested": round(total_invested, 2),
        "total_current_value": round(total_current_value, 2),
        "total_profit_loss": round(total_profit_loss, 2),
        "total_roi": round(total_roi, 2)
    }
    
    return render_template('index.html', assets=assets, summary=summary)

@app.route('/add', methods=['POST'])
def add_asset():
    name = request.form['name'].upper()
    amount = float(request.form['amount'])
    buy_price = float(request.form['buy_price'])
    current_price = float(request.form['current_price'])
    
    # Hesablamalar
    invested = amount * buy_price
    current_value = amount * current_price
    profit_loss = current_value - invested
    roi = (profit_loss / invested) * 100 if invested > 0 else 0
    
    # Database-ə insert edirik
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO assets (name, amount, buy_price, current_price, invested, current_value, profit_loss, roi)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    ''', (name, amount, buy_price, current_price, invested, current_value, profit_loss, roi))
    conn.commit()
    conn.close()
    
    return redirect(url_for('index'))

@app.route('/clear')
def clear_portfolio():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('DELETE FROM assets')
    conn.commit()
    conn.close()
    return redirect(url_for('index'))

if __name__ == '__main__':
    init_db()  # Baza avtomatik yaranır
    app.run(debug=True, port=5000)