import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import matplotlib.gridspec as gridspec
import pandas as pd
import numpy as np
import sys
import os

CSV_PATH = 'reports/metrics.csv'
OUTPUT_PATH = 'reports/chart_vus_reqs.png'

if not os.path.exists(CSV_PATH):
    print(f"ERROR: No se encontro {CSV_PATH}")
    sys.exit(1)

print(f"Leyendo {CSV_PATH}...")
df = pd.read_csv(CSV_PATH)

t0 = df['timestamp'].min()
df['sec'] = (df['timestamp'] - t0).astype(int)

vus_df = df[df['metric_name'] == 'vus'].copy()
vus_per_sec = vus_df.groupby('sec')['metric_value'].max()

reqs_df = df[df['metric_name'] == 'http_reqs'].copy()
reqs_per_sec = reqs_df.groupby('sec')['metric_value'].count()

dur_df = df[df['metric_name'] == 'http_req_duration'].copy()
dur_per_sec = dur_df.groupby('sec')['metric_value'].mean()

tps_avg  = reqs_per_sec.mean()
vus_max  = vus_per_sec.max()
total    = int(reqs_df.shape[0])
duration = int(df['sec'].max())

print(f"Duracion          : {duration} segundos")
print(f"VUs maximo        : {int(vus_max)}")
print(f"TPS promedio      : {tps_avg:.2f} req/s")
print(f"Total peticiones  : {total}")
print(f"Segundos con VUs  : {len(vus_per_sec)}")
print(f"Segundos con reqs : {len(reqs_per_sec)}")

# ---- FIGURA ----
fig = plt.figure(figsize=(14, 8))
fig.patch.set_facecolor('#F8F9FA')
gs = gridspec.GridSpec(2, 1, hspace=0.50)

# ---- SUBPLOT 1: VUs vs http_reqs/s ----
ax1 = fig.add_subplot(gs[0])
ax1.set_facecolor('#FFFFFF')
ax1.spines['top'].set_visible(False)
ax1.spines['right'].set_visible(False)

color_vus  = '#1F4E79'
color_reqs = '#2E75B6'

ax1.set_ylabel('VUs (Usuarios Virtuales)', color=color_vus, fontsize=10, fontweight='bold')
ax1.plot(vus_per_sec.index, vus_per_sec.values, color=color_vus,
         linewidth=2.5, marker='o', markersize=4, label='VUs', zorder=3)
ax1.fill_between(vus_per_sec.index, vus_per_sec.values, alpha=0.12, color=color_vus)
ax1.tick_params(axis='y', labelcolor=color_vus)
ax1.set_ylim(0, vus_max * 2.2)

ax1r = ax1.twinx()
ax1r.spines['top'].set_visible(False)
ax1r.set_ylabel('HTTP Requests (req/s)', color=color_reqs, fontsize=10, fontweight='bold')
ax1r.plot(reqs_per_sec.index, reqs_per_sec.values, color=color_reqs,
          linewidth=2.5, linestyle='--', marker='s', markersize=4, label='http_reqs', zorder=3)
ax1r.tick_params(axis='y', labelcolor=color_reqs)
ax1r.set_ylim(0, reqs_per_sec.max() * 1.8)

ax1r.axhline(y=20, color='#C00000', linewidth=1.5, linestyle=':', alpha=0.85, zorder=2)
ax1r.axhline(y=tps_avg, color='#1D7A1D', linewidth=1.5, linestyle='-.', alpha=0.85, zorder=2)
ax1r.text(0.3, 20.4, 'Umbral minimo: 20 TPS', color='#C00000', fontsize=8.5)
ax1r.text(0.3, tps_avg + 0.4, f'TPS promedio: {tps_avg:.2f}/s', color='#1D7A1D', fontsize=8.5)

ax1.set_xlabel('Tiempo (segundos)', fontsize=10)
ax1.set_xlim(-0.5, duration + 0.5)
ax1.grid(True, alpha=0.25, linestyle='--', zorder=1)
ax1.set_title(
    f'VUs vs HTTP Requests/s  |  Duracion: {duration}s  |  Total: {total} req  |  TPS avg: {tps_avg:.2f}/s',
    fontsize=11, fontweight='bold', color='#1F4E79', pad=10
)

patch1 = mpatches.Patch(color=color_vus,  label=f'VUs  (max={int(vus_max)}, avg={vus_per_sec.mean():.1f})')
patch2 = mpatches.Patch(color=color_reqs, label=f'HTTP Reqs/s  (avg={tps_avg:.2f}, total={total})')
patch3 = mpatches.Patch(color='#C00000',  label='Umbral minimo 20 TPS')
patch4 = mpatches.Patch(color='#1D7A1D',  label=f'TPS promedio alcanzado ({tps_avg:.2f}/s)')
ax1.legend(handles=[patch1, patch2, patch3, patch4], loc='upper right',
           fontsize=8.5, framealpha=0.9, edgecolor='#CCCCCC', ncol=2)

# ---- SUBPLOT 2: Tiempo de respuesta ----
ax2 = fig.add_subplot(gs[1])
ax2.set_facecolor('#FFFFFF')
ax2.spines['top'].set_visible(False)
ax2.spines['right'].set_visible(False)

color_dur = '#7030A0'
ax2.plot(dur_per_sec.index, dur_per_sec.values, color=color_dur,
         linewidth=2.5, marker='D', markersize=4, label='Tiempo respuesta avg (ms)')
ax2.fill_between(dur_per_sec.index, dur_per_sec.values, alpha=0.1, color=color_dur)
ax2.axhline(y=1500, color='#C00000', linewidth=1.5, linestyle=':', alpha=0.85)
ax2.text(0.3, 1520, 'Umbral maximo: 1500ms', color='#C00000', fontsize=8.5)
ax2.axhline(y=dur_per_sec.mean(), color='#7030A0', linewidth=1, linestyle='-.', alpha=0.7)
ax2.text(0.3, dur_per_sec.mean() + 10,
         f'Promedio: {dur_per_sec.mean():.0f}ms', color='#7030A0', fontsize=8.5)

ax2.set_xlabel('Tiempo (segundos)', fontsize=10)
ax2.set_ylabel('Tiempo de respuesta (ms)', color=color_dur, fontsize=10, fontweight='bold')
ax2.tick_params(axis='y', labelcolor=color_dur)
ax2.set_ylim(0, max(dur_per_sec.max() * 1.5, 1700))
ax2.set_xlim(-0.5, duration + 0.5)
ax2.grid(True, alpha=0.25, linestyle='--')
ax2.set_title(
    f'Tiempo de Respuesta por Segundo  |  avg={dur_per_sec.mean():.0f}ms  |  max={dur_per_sec.max():.0f}ms',
    fontsize=11, fontweight='bold', color='#1F4E79', pad=10
)
ax2.legend(fontsize=9, framealpha=0.9, edgecolor='#CCCCCC')

fig.suptitle(
    'Prueba de Carga - FakeStore API Login\nk6 constant-arrival-rate | 22 TPS objetivo | Junio 2026',
    fontsize=13, fontweight='bold', color='#1F4E79', y=1.02
)

os.makedirs('reports', exist_ok=True)
plt.savefig(OUTPUT_PATH, dpi=150, bbox_inches='tight', facecolor='#F8F9FA', edgecolor='none')
plt.close()
print(f"\nChart generado: {OUTPUT_PATH}")
