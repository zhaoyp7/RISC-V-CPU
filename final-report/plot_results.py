#!/usr/bin/env python3
"""Generate a standalone report figure from the recorded IPC measurements."""

import csv
from pathlib import Path

import matplotlib

matplotlib.use('Agg')
matplotlib.rcParams['svg.fonttype'] = 'none'
import matplotlib.pyplot as plt
from matplotlib.ticker import FormatStrFormatter

from run_experiment import load, require, SENSITIVITY


HERE = Path(__file__).resolve().parent


def make_figure():
    baseline = load(HERE / 'baseline.json')
    w2 = baseline['high_w2']['ipc_geomean']
    w1 = baseline['high_w1']['ipc_geomean']
    results = {name: load(HERE / 'results/sensitivity' / f'{name}.json') for name in SENSITIVITY}
    filename = HERE / 'sensitivity.csv'
    records = [
        ('Issue width', '1', 'High W1', w1, 'verified'),
        ('Issue width', '2', 'High W2 baseline', w2, 'verified'),
    ]
    panels = [
        ('Issue width', 'Maximum instructions issued per cycle', [(1, 'High W1', w1), (2, 'High W2', w2)]),
        ('ROB depth', 'Entries', [(16, 'rob16', None), (32, 'High W2', w2), (64, 'rob64', None)]),
        ('Physical register file', 'Registers', [(48, 'prf48', None), (56, 'prf56', None), (64, 'High W2', w2), (96, 'prf96', None)]),
        ('Data line cache', 'Capacity (KiB)', [(4, 'cache4k', None), (8, 'cache8k', None), (16, 'High W2', w2)]),
    ]
    fig, axes = plt.subplots(2, 2, figsize=(8.2, 5.7), layout='constrained')
    for index, (axis, (title, xlabel, points)) in enumerate(zip(axes.flat, panels)):
        values = []
        for parameter, name, ipc in points:
            status = 'verified'
            if ipc is None:
                result = results[name]
                status = result['status']
                require(status in {'complete', 'functional_failure'}, f'Unfinished result: {name}')
                ipc = result.get('ipc_geomean')
            if index:
                records.append((title, str(parameter), name, ipc, status))
            values.append(ipc if ipc is not None else float('nan'))
        positions = list(range(len(points)))
        axis.axhline(w2, color='#939aa6', linestyle='--', linewidth=.9, label='High W2 baseline')
        axis.plot(positions, values, marker='o', color='#136c78', linewidth=1.7, label='Measured IPC')
        axis.set_xticks(positions, [str(p[0]) for p in points])
        axis.set_title(title, loc='left', fontsize=12, fontweight='bold', pad=8)
        axis.set_xlabel(xlabel, fontsize=9)
        axis.set_ylabel('IPC (geomean)', fontsize=9)
        axis.yaxis.set_major_formatter(FormatStrFormatter('%.3f'))
        axis.grid(axis='y', color='#e3e8eb', linewidth=.7)
        axis.spines[['top', 'right']].set_visible(False)
        for x, y in zip(positions, values):
            if y == y:
                axis.annotate(f'{y:.4f}', (x, y), xytext=(0, 7), textcoords='offset points', ha='center', fontsize=8)
            else:
                axis.text(x, .06, 'Failed', transform=axis.get_xaxis_transform(), ha='center', fontsize=8, color='#a02d23')
        low, high = axis.get_ylim()
        axis.set_ylim(low, high + (high - low) * .14)
    fig.suptitle('RISC-V CPU parameter sensitivity', fontsize=15, fontweight='bold')
    fig.savefig(HERE / 'sensitivity.svg')
    cache_off = results['cache-off']
    records.append(('Cache configuration', 'off', 'cache-off', cache_off.get('ipc_geomean'), cache_off['status']))
    with filename.open('w', newline='') as stream:
        writer = csv.writer(stream, lineterminator='\n')
        writer.writerow(['parameter', 'value', 'configuration', 'ipc_geomean', 'status'])
        writer.writerows(records)
    summary = HERE / 'results.md'
    marker = '![发射宽度、ROB、PRF 和缓存容量的 IPC 趋势](sensitivity.svg)'
    text = summary.read_text()
    if marker not in text:
        summary.write_text(text.replace('## 参数敏感度\n\n', '## 参数敏感度\n\n' + marker + '\n\n', 1))


if __name__ == '__main__':
    make_figure()
