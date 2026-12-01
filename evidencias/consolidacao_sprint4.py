"""Consolidacao da Sprint 4 (Cluster): reproduz a simulacao da Sprint 3 e mede
% de TEMPO real (nao % de registros), atraso por episodio e retorno ao normal.
Nao cria modelo novo: usa exatamente o indice e os ajustes A, B e C da Sprint 3.
Uso: python consolidacao_sprint4.py <forzy.csv>"""
import sys, json, numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
import os
OUT = os.path.dirname(os.path.abspath(__file__))
raw = pd.read_csv(sys.argv[1], sep=";", header=None, skiprows=3)
df = raw[[0, 3, 4, 5, 6, 7, 8]].copy()
df.columns = ['timestamp', 'v1', 'a1', 't1', 'v2', 'a2', 't2']
df['timestamp'] = pd.to_datetime(df['timestamp'], errors='coerce')
for c in df.columns[1:]: df[c] = pd.to_numeric(df[c].astype(str).str.replace(',', '.'), errors='coerce')
df = df.dropna(subset=['timestamp']).sort_values('timestamp').reset_index(drop=True)
vib = df[['v1', 'v2']].max(axis=1); ace = df[['a1', 'a2']].max(axis=1); tem = df[['t1', 't2']].max(axis=1)
def norm(s, qr=.2, qc=.9):
    r, c = s.quantile(qr), s.quantile(qc); return ((s - r) / (c - r)).clip(0, 1).fillna(0)
ent = 100 * (.55 * norm(vib) + .30 * norm(ace) + .15 * norm(tem))   # mesmo indice da Sprint 3
AJ = {"A": (35, .08, .002), "B": (45, .06, .004), "C": (55, .04, .006)}  # mesmos ajustes da Sprint 3
t = df.timestamp; dt = t.shift(-1).sub(t).dt.total_seconds().fillna(0).values; tot = dt.sum()
est = {}
for k, (lim, tx, esq) in AJ.items():
    e = 0.0; s = []
    for x in ent.values:
        e = float(np.clip(e * (1 - esq) + tx * max(0.0, (x - lim) / (100 - lim)), 0, 1)); s.append(e)
    est[k] = np.array(s)
iso = (vib > 4.5).values
fig, ax = plt.subplots(2, 1, figsize=(11, 5.6), sharex=True, gridspec_kw={"height_ratios": [1, 1.4]})
ax[0].plot(t, vib, lw=.7, c="k"); ax[0].axhline(4.5, c="r", ls="--", lw=.8, label="ISO 10816 alarme (4,5 mm/s)")
ax[0].set_ylabel("Vibração pior caso\n(mm/s RMS)"); ax[0].legend(fontsize=8, loc="upper right")
for k, c in zip(AJ, ["#d64545", "#1f77b4", "#2ca02c"]): ax[1].plot(t, est[k], lw=1, c=c, label=f"Ajuste {k}")
ax[1].axhline(.3, c="orange", ls=":", lw=1, label="atenção (0,30)"); ax[1].axhline(.7, c="r", ls=":", lw=1, label="anomalia (0,70)")
for a in ax:
    a.fill_between(t, 0, 1, where=iso, transform=a.get_xaxis_transform(), color="red", alpha=.08)
ax[1].set_ylabel("Estado do memristor"); ax[1].legend(fontsize=8, ncol=5, loc="upper right")
fig.suptitle("Estados A, B e C com os episódios de vibração > 4,5 mm/s sombreados (mesmos dados e ajustes da Sprint 3)", fontsize=10)
fig.tight_layout(); fig.savefig(f"{OUT}/sprint4_estados_episodios.png", dpi=130)
pr = []; pt = []
for k in AJ:
    al = est[k] >= .3; pr.append(100 * al.mean()); pt.append(100 * dt[al].sum() / tot)
fig, ax = plt.subplots(figsize=(7.5, 3.4)); x = np.arange(3); w = .38
b1 = ax.bar(x - w / 2, pr, w, label="Sprint 3: % de registros", color="#9bb0c9")
b2 = ax.bar(x + w / 2, pt, w, label="Sprint 4: % do tempo real", color="#1f3b63")
for bs in (b1, b2):
    for b in bs: ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 1, f"{b.get_height():.1f}%", ha="center", fontsize=8)
ax.set_xticks(x, [f"Ajuste {k}" for k in AJ]); ax.set_ylabel("Em atenção ou anomalia"); ax.set_ylim(0, 90); ax.legend(fontsize=8)
ax.set_title("Mesma simulação, duas formas de medir", fontsize=10)
fig.tight_layout(); fig.savefig(f"{OUT}/sprint4_registros_vs_tempo.png", dpi=130)
print(json.dumps({k: {"pct_registros": round(a, 1), "pct_tempo": round(b, 1)} for k, a, b in zip(AJ, pr, pt)}))
