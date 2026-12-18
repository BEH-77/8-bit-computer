"""Regenerate division and eight-way research figures from published evidence.

Requires Matplotlib. Division means exclude zero divisors unless explicitly labeled.
"""
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

from arithmetic_cost import count, estimate
from plot_multiplication_results import read_csv, style

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / 'docs/division/results'
FIGURES = ROOT / 'docs/division/figures'
COMBINED = ROOT / 'docs/arithmetic-figures'
NAMES = ['Repeated\nsubtraction', 'Optimized\nrestoring', 'Non-restoring', 'Unsigned\nradix-4']
COLORS = ['#355f83', '#287e76', '#b77925', '#795b8d']
DIV_DEPTHS = [22, 24, 30, 51]
MUL_DEPTHS = [39, 24, 48, 46]


def statistics_for(path, valid_only=False):
    histogram = read_csv(path)
    assert sum(int(row['count']) for row in histogram) == 65536
    if valid_only:
        histogram = [row for row in histogram if int(row['iterations']) > 0]
    observations = sum(int(row['count']) for row in histogram)
    assert observations == (65280 if valid_only else 65536)
    edges = [int(row['iterations']) + int(row['correction']) for row in histogram]
    mean = sum(edge * int(row['count']) for edge, row in zip(edges, histogram)) / observations
    return min(edges), mean, max(edges)


def save(figure, folder, name):
    figure.savefig(folder / name, dpi=180, bbox_inches='tight', facecolor='white')
    plt.close(figure)


def bar_panels(values, titles, labels, axes_labels, folder, filename, colors):
    figure, axes = plt.subplots(1, 2, figsize=(11.5, 4.5), layout='constrained')
    for axis, data, title, ylabel in zip(axes, values, titles, axes_labels):
        bars = axis.bar(labels, data, color=colors, width=0.65)
        axis.bar_label(bars, labels=[f'{value:,.3f}' if value < 10 and value != int(value) else
                                    f'{value:,.2f}' if value != int(value) else f'{int(value):,}'
                                    for value in data], padding=4, fontsize=9)
        axis.set_ylim(0, max(data) * 1.2)
        axis.set_title(title)
        style(axis, ylabel)
    save(figure, folder, filename)


def main():
    plt.rcParams.update({'font.size': 10, 'font.family': 'DejaVu Sans', 'axes.titlesize': 12})
    FIGURES.mkdir(parents=True, exist_ok=True)
    COMBINED.mkdir(parents=True, exist_ok=True)
    stats = [statistics_for(RESULTS / f'D{i}-distribution.csv', True) for i in range(1, 5)]
    files = sorted((ROOT / 'simulations/division').glob('*/*.circ'))
    costs = [estimate(count(file)) for file in files]
    bar_panels([[s[1] + 7 for s in stats], [s[2] + 7 for s in stats]],
        ['Valid-input mean latency', 'Valid-input worst-case latency'], NAMES,
        ['Rising edges per DIV instruction'] * 2, FIGURES, 'cycle-comparison.png', COLORS)
    bar_panels([[c[1] for c in costs], [c[0] for c in costs]],
        ['Additional divider area', 'Additional divider storage'], NAMES,
        ['Area units (model)', 'Storage bits'], FIGURES, 'hardware-comparison.png', COLORS)

    figure, axis = plt.subplots(figsize=(7.8, 4.8), layout='constrained')
    for index, (color, cost, stat, offset) in enumerate(zip(COLORS, costs, stats,
                                                        [(5, -15), (-22, 8), (5, 8), (5, 5)]), 1):
        axis.scatter(cost[1], stat[1] + 7, s=65, color=color,
                     label=f'D{index} {NAMES[index-1].replace(chr(10), " ")}')
        axis.annotate(f'D{index}', (cost[1], stat[1] + 7), xytext=offset,
                      textcoords='offset points')
    axis.set_xlim(320, 610)
    axis.set_ylim(9, 17)
    axis.set_xlabel('Divider-only area units above binary MUL (model)')
    style(axis, 'Valid-input mean instruction edges')
    axis.legend(frameon=False, loc='lower right', fontsize=9)
    axis.set_title('Valid latency versus additional divider cost')
    save(figure, FIGURES, 'area-latency.png')

    measurements = [read_csv(RESULTS / f'D{i}-instructions.csv') for i in range(1, 5)]
    labels = [f"{r['a']}/{r['b']}" for r in measurements[0]]
    figure, axis = plt.subplots(figsize=(11.5, 5), layout='constrained')
    for name, color, records in zip(NAMES, COLORS, measurements):
        assert labels == [f"{r['a']}/{r['b']}" for r in records]
        axis.plot(range(len(labels)), [int(row['total']) for row in records],
                  color=color, marker='o', markersize=3, label=name.replace('\n', ' '))
    axis.set_xticks(range(len(labels)), labels, rotation=65, ha='right', fontsize=8)
    axis.set_xlabel('Documented CPU operand pairs a / b, including b = 0')
    style(axis, 'Rising edges per DIV instruction')
    axis.legend(frameon=False, loc='upper left')
    axis.set_title('Operand dependence and error exits')
    save(figure, FIGURES, 'operand-variation.png')

    trace = read_csv(RESULTS / '03-non-restoring-division-trace.csv')
    figure, axes = plt.subplots(3, 1, figsize=(8, 5.3), sharex=True, layout='constrained')
    edges = [int(row['edge']) for row in trace]
    for axis, field, color in zip(axes[:2], ('busy', 'done'), COLORS[:2]):
        axis.step(edges, [int(row[field]) for row in trace], where='post', color=color, linewidth=2)
        axis.set_yticks([0, 1])
        axis.set_ylim(-0.15, 1.25)
        style(axis, field.upper())
    axes[2].step(edges, [int(row['iterations']) for row in trace], where='post', label='ITERATIONS')
    axes[2].step(edges, [int(row['arithmetic_cycles']) for row in trace], where='post',
                 linestyle='--', label='ARITH_CYCLES')
    axes[2].legend(frameon=False, fontsize=9)
    style(axes[2], 'Hardware count')
    axes[2].set_xlabel('Bench edge after propagation (edge 0 is initialization)')
    axes[2].set_xticks(edges)
    axes[0].set_title('Non-restoring 23 / 5 with final correction')
    save(figure, FIGURES, 'control-timing.png')

    mul_stats = [statistics_for(ROOT / f'docs/multiplication/results/M{i}-distribution.csv')
                 for i in range(1, 5)]
    mul_files = sorted((ROOT / 'simulations/multiplication').glob('*/*.circ'))
    mul_costs = [estimate(count(file)) for file in mul_files]
    all_stats = mul_stats + stats
    all_costs = mul_costs + [(bits + 29, area + 298) for bits, area in costs]
    labels = ['M1', 'M2', 'M3', 'M4', 'D1', 'D2', 'D3', 'D4']
    colors = COLORS + COLORS
    bar_panels([[s[1] + 7 for s in all_stats], [s[2] + 7 for s in all_stats]],
        ['Mean instruction latency', 'Worst-case instruction latency'], labels,
        ['Rising edges (MUL all pairs, DIV valid pairs)'] * 2,
        COMBINED, 'cycle-comparison.png', colors)
    conditional_ad = [area * (s[1] + 7) * depth for (_, area), s, depth in
                      zip(all_costs, all_stats, MUL_DEPTHS + DIV_DEPTHS)]
    conditional_ad = [value / 1_000_000 for value in conditional_ad]
    bar_panels([[c[1] for c in all_costs], conditional_ad],
        ['Complete extension area above SAP-1', 'Conditional operation-level area–delay'], labels,
        ['Area units (model)', 'Area–delay index (millions of modeled units)'],
        COMBINED, 'area-comparison.png', colors)


if __name__ == '__main__':
    main()
