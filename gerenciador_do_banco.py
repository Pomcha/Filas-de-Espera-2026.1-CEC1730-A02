import sqlite3
import pandas as pd
import os

# =========================
# CONFIG
# =========================
DB_NAME = "fila.db"
ARQUIVO_EXCEL = "visualizacao.xlsx"

# =========================
# FUNÇÕES
# =========================
def limpar_tudo():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("DELETE FROM simulacao")
    conn.commit()
    conn.close()

    print("✅ Dados apagados.")

def resetar_banco():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("DROP TABLE IF EXISTS simulacao")

    cursor.execute("""
    CREATE TABLE simulacao (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        execucao_id INTEGER,
        simulacao INTEGER,
        cliente INTEGER,
        Ai REAL,
        Bi REAL,
        Ci REAL,
        Wi REAL,
        Oi REAL
    )
    """)

    conn.commit()
    conn.close()

    print("♻️ Banco recriado.")

def abrir_excel():
    conn = sqlite3.connect(DB_NAME)

    # pegar tudo
    df = pd.read_sql("SELECT * FROM simulacao", conn)

    conn.close()

    if df.empty:
        print("⚠️ Banco vazio, nada para mostrar.")
        return

    # salvar Excel
    df.to_excel(ARQUIVO_EXCEL, index=False)

    print(f"📊 Arquivo gerado: {ARQUIVO_EXCEL}")

    # abrir automaticamente (Windows)
    os.startfile(ARQUIVO_EXCEL)

# =========================
# MENU
# =========================
print("\n=== MENU BANCO ===")
print("1 - Ver dados no Excel")
print("2 - Apagar dados")
print("3 - Resetar banco")
print("4 - Sair")

op = input("Escolha: ")

if op == "1":
    abrir_excel()
elif op == "2":
    limpar_tudo()
elif op == "3":
    resetar_banco()
else:
    print("Saindo...")