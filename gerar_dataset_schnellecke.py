import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from datetime import datetime, timedelta
import random
import os

# ============================================================
# CONFIGURAÇÃO
# ============================================================
np.random.seed(42)
random.seed(42)
OUTPUT_DIR = "/home/claude/schnellecke_analise"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# ============================================================
# 1. GERAR DATASET SIMULADO
# ============================================================
print("A gerar dataset...")

n = 2000
start_date = datetime(2024, 1, 1)

operadores = ["OP01", "OP02", "OP03", "OP04", "OP05", "OP06", "OP07", "OP08"]
turnos = ["Manhã", "Tarde", "Noite"]
tipos_movimento = ["Receção", "Armazenagem", "Picking", "Expedição", "Transferência"]
zonas = ["Zona A", "Zona B", "Zona C", "Zona D", "Doca 1", "Doca 2"]
produtos = ["Motor", "Chassis", "Painel", "Amortecedor", "Caixa de Velocidades", "Travão", "Jante"]

datas = [start_date + timedelta(days=random.randint(0, 364)) for _ in range(n)]
datas_sorted = sorted(datas)

# Tempo de ciclo base por tipo de movimento (minutos)
tempo_base = {
    "Receção": 18, "Armazenagem": 12, "Picking": 8,
    "Expedição": 15, "Transferência": 10
}

rows = []
for i, data in enumerate(datas_sorted):
    turno = random.choice(turnos)
    operador = random.choice(operadores)
    tipo = random.choices(tipos_movimento, weights=[15, 25, 30, 20, 10])[0]
    origem = random.choice(zonas)
    destino = random.choice([z for z in zonas if z != origem])
    produto = random.choice(produtos)

    # Turno noturno é ~20% mais lento
    fator_turno = 1.2 if turno == "Noite" else 1.0
    # Alguma variabilidade
    tempo = round(tempo_base[tipo] * fator_turno * np.random.uniform(0.7, 1.8), 1)

    # Avarias: 4% de probabilidade, mais alta à noite
    prob_avaria = 0.07 if turno == "Noite" else 0.04
    avaria = 1 if random.random() < prob_avaria else 0

    rows.append({
        "data": data.strftime("%Y-%m-%d"),
        "mes": data.strftime("%B"),
        "mes_num": data.month,
        "turno": turno,
        "operador_id": operador,
        "tipo_movimento": tipo,
        "palete_id": f"PLT{str(i+1).zfill(5)}",
        "zona_origem": origem,
        "zona_destino": destino,
        "produto": produto,
        "tempo_ciclo_min": tempo,
        "avaria": avaria
    })

df = pd.DataFrame(rows)
csv_path = os.path.join(OUTPUT_DIR, "movimentacao_armazem_schnellecke.csv")
df.to_csv(csv_path, index=False, sep=";", encoding="utf-8-sig")
print(f"  Dataset gerado: {len(df)} registos → {csv_path}")

# ============================================================
# 2. KPIs GERAIS
# ============================================================
total_movimentos = len(df)
total_avarias = df["avaria"].sum()
taxa_avaria = round((total_avarias / total_movimentos) * 100, 2)
tempo_medio = round(df["tempo_ciclo_min"].mean(), 1)
movimentos_por_operador = df.groupby("operador_id").size().mean()

print(f"\n📊 KPIs GERAIS")
print(f"  Total de movimentos : {total_movimentos}")
print(f"  Total de avarias    : {int(total_avarias)}")
print(f"  Taxa de avaria      : {taxa_avaria}%")
print(f"  Tempo médio ciclo   : {tempo_medio} min")

# ============================================================
# 3. VISUALIZAÇÕES
# ============================================================
DARK_BLUE  = "#1B3A6B"
MID_BLUE   = "#2E6DA4"
LIGHT_BLUE = "#D6E4F0"
ACCENT     = "#E8A020"
GRAY       = "#555555"
LIGHT_GRAY = "#F5F7FA"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.facecolor": LIGHT_GRAY,
    "figure.facecolor": "white"
})

# ── FIG 1: Dashboard KPIs ──────────────────────────────────
fig, axes = plt.subplots(2, 3, figsize=(16, 10))
fig.suptitle("Dashboard de Movimentação de Armazém — Schnellecke Logistics\nVila Nova de Famalicão | 2024",
             fontsize=16, fontweight="bold", color=DARK_BLUE, y=1.01)

# 1A — Movimentos por tipo
ax = axes[0, 0]
contagem = df["tipo_movimento"].value_counts()
bars = ax.barh(contagem.index, contagem.values, color=MID_BLUE, edgecolor="white")
ax.bar_label(bars, padding=4, color=DARK_BLUE, fontweight="bold")
ax.set_title("Movimentos por Tipo", fontweight="bold", color=DARK_BLUE)
ax.set_xlabel("Quantidade")

# 1B — Tempo médio por turno
ax = axes[0, 1]
tempo_turno = df.groupby("turno")["tempo_ciclo_min"].mean().sort_values()
colors_turno = [ACCENT if t == "Noite" else MID_BLUE for t in tempo_turno.index]
bars = ax.bar(tempo_turno.index, tempo_turno.values, color=colors_turno, edgecolor="white", width=0.5)
ax.bar_label(bars, fmt="%.1f min", padding=4, color=DARK_BLUE, fontweight="bold")
ax.set_title("Tempo Médio de Ciclo por Turno", fontweight="bold", color=DARK_BLUE)
ax.set_ylabel("Minutos")
patch_noite = mpatches.Patch(color=ACCENT, label="Turno Noite (alerta)")
ax.legend(handles=[patch_noite], fontsize=9)

# 1C — Taxa de avaria por turno
ax = axes[0, 2]
avaria_turno = df.groupby("turno")["avaria"].mean() * 100
colors_av = [ACCENT if t == "Noite" else MID_BLUE for t in avaria_turno.index]
bars = ax.bar(avaria_turno.index, avaria_turno.values, color=colors_av, edgecolor="white", width=0.5)
ax.bar_label(bars, fmt="%.1f%%", padding=4, color=DARK_BLUE, fontweight="bold")
ax.set_title("Taxa de Avaria por Turno (%)", fontweight="bold", color=DARK_BLUE)
ax.set_ylabel("% de movimentos com avaria")

# 1D — Produtividade por operador
ax = axes[1, 0]
prod_op = df.groupby("operador_id").size().sort_values(ascending=False)
bars = ax.bar(prod_op.index, prod_op.values, color=MID_BLUE, edgecolor="white")
ax.bar_label(bars, padding=4, color=DARK_BLUE, fontweight="bold", fontsize=9)
ax.set_title("Movimentos por Operador", fontweight="bold", color=DARK_BLUE)
ax.set_ylabel("Total de movimentos")

# 1E — Evolução mensal
ax = axes[1, 1]
df["mes_num"] = pd.to_datetime(df["data"]).dt.month
mensal = df.groupby("mes_num").size()
ax.plot(mensal.index, mensal.values, color=MID_BLUE, linewidth=2.5, marker="o", markersize=6)
ax.fill_between(mensal.index, mensal.values, alpha=0.15, color=MID_BLUE)
ax.set_title("Evolução Mensal de Movimentos", fontweight="bold", color=DARK_BLUE)
ax.set_xlabel("Mês")
ax.set_ylabel("Movimentos")
ax.set_xticks(range(1, 13))
ax.set_xticklabels(["Jan","Fev","Mar","Abr","Mai","Jun","Jul","Ago","Set","Out","Nov","Dez"], fontsize=8)

# 1F — Top produtos movimentados
ax = axes[1, 2]
top_prod = df["produto"].value_counts().head(5)
bars = ax.barh(top_prod.index, top_prod.values, color=MID_BLUE, edgecolor="white")
ax.bar_label(bars, padding=4, color=DARK_BLUE, fontweight="bold")
ax.set_title("Top 5 Produtos Movimentados", fontweight="bold", color=DARK_BLUE)
ax.set_xlabel("Quantidade")

plt.tight_layout()
fig.savefig(os.path.join(OUTPUT_DIR, "dashboard_kpis.png"), dpi=150, bbox_inches="tight")
plt.close()
print("\n  ✅ Dashboard KPIs gerado")

# ── FIG 2: Análise de Eficiência por Operador ──────────────
fig, axes = plt.subplots(1, 2, figsize=(14, 6))
fig.suptitle("Análise de Eficiência por Operador — Schnellecke 2024",
             fontsize=14, fontweight="bold", color=DARK_BLUE)

# Tempo médio por operador
ax = axes[0]
tempo_op = df.groupby("operador_id")["tempo_ciclo_min"].mean().sort_values()
colors_op = [ACCENT if v > tempo_op.mean() * 1.1 else MID_BLUE for v in tempo_op.values]
bars = ax.barh(tempo_op.index, tempo_op.values, color=colors_op, edgecolor="white")
ax.axvline(tempo_op.mean(), color=DARK_BLUE, linestyle="--", linewidth=1.5, label=f"Média: {tempo_op.mean():.1f} min")
ax.bar_label(bars, fmt="%.1f", padding=4, color=DARK_BLUE, fontsize=9)
ax.set_title("Tempo Médio de Ciclo por Operador", fontweight="bold", color=DARK_BLUE)
ax.set_xlabel("Minutos")
ax.legend()

# Avarias por operador
ax = axes[1]
avaria_op = df.groupby("operador_id")["avaria"].sum().sort_values(ascending=False)
colors_av2 = [ACCENT if v > avaria_op.mean() * 1.2 else MID_BLUE for v in avaria_op.values]
bars = ax.bar(avaria_op.index, avaria_op.values, color=colors_av2, edgecolor="white")
ax.bar_label(bars, padding=4, color=DARK_BLUE, fontweight="bold")
ax.axhline(avaria_op.mean(), color=DARK_BLUE, linestyle="--", linewidth=1.5, label=f"Média: {avaria_op.mean():.0f}")
ax.set_title("Total de Avarias por Operador", fontweight="bold", color=DARK_BLUE)
ax.set_ylabel("Número de avarias")
ax.legend()

plt.tight_layout()
fig.savefig(os.path.join(OUTPUT_DIR, "eficiencia_operadores.png"), dpi=150, bbox_inches="tight")
plt.close()
print("  ✅ Análise de operadores gerada")

# ── FIG 3: Heatmap Zona origem → destino ───────────────────
fig, ax = plt.subplots(figsize=(10, 7))
heatmap_data = df.groupby(["zona_origem", "zona_destino"]).size().unstack(fill_value=0)
im = ax.imshow(heatmap_data.values, cmap="Blues", aspect="auto")
plt.colorbar(im, ax=ax, label="Nº de movimentos")
ax.set_xticks(range(len(heatmap_data.columns)))
ax.set_yticks(range(len(heatmap_data.index)))
ax.set_xticklabels(heatmap_data.columns, rotation=45, ha="right")
ax.set_yticklabels(heatmap_data.index)
# Anotações
for i in range(len(heatmap_data.index)):
    for j in range(len(heatmap_data.columns)):
        val = heatmap_data.values[i, j]
        if val > 0:
            ax.text(j, i, str(val), ha="center", va="center",
                    color="white" if val > heatmap_data.values.max() * 0.5 else DARK_BLUE,
                    fontsize=9, fontweight="bold")
ax.set_title("Fluxo de Movimentos: Origem → Destino\nSchnellecke 2024",
             fontweight="bold", color=DARK_BLUE, fontsize=13)
ax.set_xlabel("Zona de Destino", color=GRAY)
ax.set_ylabel("Zona de Origem", color=GRAY)
plt.tight_layout()
fig.savefig(os.path.join(OUTPUT_DIR, "heatmap_zonas.png"), dpi=150, bbox_inches="tight")
plt.close()
print("  ✅ Heatmap de zonas gerado")

# ============================================================
# 4. RELATÓRIO DE TEXTO
# ============================================================
relatorio = f"""
=============================================================
  RELATÓRIO DE ANÁLISE — MOVIMENTAÇÃO DE ARMAZÉM
  Schnellecke Logistics | Vila Nova de Famalicão | 2024
  Elaborado por: Paulo André Aires Barnabé
=============================================================

1. RESUMO EXECUTIVO
-------------------
Período analisado : Janeiro a Dezembro de 2024
Total de registos : {total_movimentos} movimentos
Operadores        : {df['operador_id'].nunique()}
Produtos          : {df['produto'].nunique()}

2. KPIs PRINCIPAIS
-------------------
Taxa de avaria global    : {taxa_avaria}%
Tempo médio de ciclo     : {tempo_medio} min
Movimento mais frequente : {df['tipo_movimento'].value_counts().idxmax()}
Produto mais movimentado : {df['produto'].value_counts().idxmax()}

3. ANÁLISE POR TURNO
-------------------
{df.groupby('turno').agg(
    Movimentos=('palete_id','count'),
    Tempo_Medio=('tempo_ciclo_min','mean'),
    Avarias=('avaria','sum')
).round(1).to_string()}

4. ANÁLISE POR OPERADOR
------------------------
{df.groupby('operador_id').agg(
    Movimentos=('palete_id','count'),
    Tempo_Medio=('tempo_ciclo_min','mean'),
    Avarias=('avaria','sum')
).round(1).to_string()}

5. CONCLUSÕES E RECOMENDAÇÕES
------------------------------
a) O turno da noite apresenta tempo de ciclo ~20% superior à média
   → Recomendação: rever alocação de recursos e iluminação da área

b) A taxa de avaria no turno noturno é superior
   → Recomendação: formação adicional e check-list de verificação

c) Existem diferenças de produtividade entre operadores
   → Recomendação: partilha de boas práticas entre os mais eficientes

d) As zonas com maior fluxo podem criar estrangulamentos
   → Recomendação: reorganização do layout com base no heatmap de fluxos

=============================================================
  Análise gerada automaticamente com Python (Pandas + Matplotlib)
  Autor: Paulo André Aires Barnabé | github.com/Paulo207
=============================================================
"""

relatorio_path = os.path.join(OUTPUT_DIR, "relatorio_analise.txt")
with open(relatorio_path, "w", encoding="utf-8") as f:
    f.write(relatorio)
print("  ✅ Relatório de texto gerado")

print(f"""
============================================================
  ANÁLISE CONCLUÍDA COM SUCESSO!
============================================================
  Ficheiros gerados em: {OUTPUT_DIR}

  📁 movimentacao_armazem_schnellecke.csv  ← Dataset
  📊 dashboard_kpis.png                   ← Dashboard principal
  👷 eficiencia_operadores.png             ← Análise operadores
  🗺️  heatmap_zonas.png                    ← Fluxo de zonas
  📄 relatorio_analise.txt                 ← Relatório executivo
============================================================
""")
