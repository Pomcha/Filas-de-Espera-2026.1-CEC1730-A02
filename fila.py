import random
import math
import sqlite3
import matplotlib.pyplot as plt
import statistics
import pandas as pd
import os

# =========================
# PARÂMETROS
# =========================
lambda_chegada = 1.0
mu_atendimento = 2.0
N = 10000
REPETICOES = 5

# =========================
# BANCO DE DADOS
# =========================
conn = sqlite3.connect("fila.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS simulacao (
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

# gerar ID da execução
cursor.execute("SELECT MAX(execucao_id) FROM simulacao")
ultimo = cursor.fetchone()[0]
execucao_id = 1 if ultimo is None else ultimo + 1

# =========================
# EXPONENCIAL
# =========================
def exp_random(taxa):
    u = random.random()
    return -math.log(1 - u) / taxa

# =========================
# SIMULAÇÃO
# =========================
def simular(num_sim):
    tempo_chegada = 0
    fim_anterior = 0

    W = []
    O = []
    media_progressiva = []

    for i in range(N):
        Ri = exp_random(lambda_chegada)
        tempo_chegada += Ri
        Ai = tempo_chegada

        Si = exp_random(mu_atendimento)

        Bi = max(Ai, fim_anterior)
        Ci = Bi + Si

        Wi = Bi - Ai

        if Ai > fim_anterior:
            Oi = Ai - fim_anterior
        else:
            Oi = 0

        # salvar no banco
        cursor.execute("""
        INSERT INTO simulacao (execucao_id, simulacao, cliente, Ai, Bi, Ci, Wi, Oi)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (execucao_id, num_sim, i+1, Ai, Bi, Ci, Wi, Oi))

        W.append(Wi)
        O.append(Oi)

        fim_anterior = Ci

        media_progressiva.append(sum(W)/(i+1))

    conn.commit()

    rho = 1 - (sum(O) / Ci)

    return media_progressiva, sum(W)/N, rho

# =========================
# EXECUÇÃO
# =========================
medias = []
rhos = []
todas_series = []

# gráficos separados
for i in range(REPETICOES):
    media_prog, media_final, rho = simular(i+1)

    medias.append(media_final)
    rhos.append(rho)
    todas_series.append(media_prog)

    plt.figure()
    plt.plot(media_prog)
    plt.title(f"Simulação {i+1}")
    plt.xlabel("Clientes")
    plt.ylabel("Tempo médio de espera")
    plt.grid()
    plt.show()

# gráfico geral
plt.figure()
for i in range(REPETICOES):
    plt.plot(todas_series[i], label=f"Sim {i+1}")

plt.title("Comparação das Simulações")
plt.xlabel("Clientes")
plt.ylabel("Tempo médio")
plt.legend()
plt.grid()
plt.show()

# =========================
# RESULTADOS
# =========================
print("\nRESULTADOS POR SIMULAÇÃO:")
for i in range(REPETICOES):
    print(f"Sim {i+1}: Média W = {medias[i]:.4f} | Rho = {rhos[i]:.4f}")

print("\nGERAL:")
print(f"Média das médias = {statistics.mean(medias):.4f}")
print(f"Variância das médias = {statistics.variance(medias):.6f}")
print(f"Média do rho = {statistics.mean(rhos):.4f}")
print(f"Variância do rho = {statistics.variance(rhos):.6f}")

# =========================
# EXPORTAR EXCEL
# =========================
def exportar_excel(nome_arquivo="resultado.xlsx"):
    if os.path.exists(nome_arquivo):
        resp = input(f"{nome_arquivo} já existe. Substituir? (s/n): ")
        if resp.lower() != 's':
            print("Arquivo não substituído.")
            return

    conn2 = sqlite3.connect("fila.db")

    df_detalhado = pd.read_sql(f"""
        SELECT * FROM simulacao
        WHERE execucao_id = {execucao_id}
    """, conn2)

    df_resumo = pd.read_sql(f"""
        SELECT simulacao,
               COUNT(*) as total_clientes,
               AVG(Wi) as media_espera
        FROM simulacao
        WHERE execucao_id = {execucao_id}
        GROUP BY simulacao
    """, conn2)

    df_rho = pd.read_sql(f"""
        SELECT simulacao,
               (1 - SUM(Oi)/MAX(Ci)) as rho
        FROM simulacao
        WHERE execucao_id = {execucao_id}
        GROUP BY simulacao
    """, conn2)

    medias_excel = df_resumo["media_espera"].tolist()
    rhos_excel = df_rho["rho"].tolist()

    df_geral = pd.DataFrame({
        "media_das_medias": [statistics.mean(medias_excel)],
        "variancia_medias": [statistics.variance(medias_excel)],
        "media_rho": [statistics.mean(rhos_excel)],
        "variancia_rho": [statistics.variance(rhos_excel)]
    })

    with pd.ExcelWriter(nome_arquivo) as writer:
        df_detalhado.to_excel(writer, sheet_name="Detalhado", index=False)
        df_resumo.to_excel(writer, sheet_name="Resumo", index=False)
        df_rho.to_excel(writer, sheet_name="Rho", index=False)
        df_geral.to_excel(writer, sheet_name="Geral", index=False)

    conn2.close()
    print(f"\nExcel gerado: {nome_arquivo}")

# chamar exportação
exportar_excel()

# fechar banco principal
conn.close()