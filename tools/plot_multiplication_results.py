"""Plot the published multiplication measurements with Matplotlib.

Run with a Python environment containing matplotlib. The script reads the saved
CSV evidence and the existing circuit inventory without executing arithmetic.
"""
from pathlib import Path
import csv

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

from arithmetic_cost import count, estimate

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / 'docs/multiplication/results'
FIGURES = ROOT / 'docs/multiplication/figures'
LABELS = ['Repeated\naddition', 'Binary\nshift-and-add', 'Unsigned\nradix-4', 'Wallace\ntree']
COLORS = ['#355f83', '#287e76', '#b77925', '#795b8d']
DEPTHS = [39, 24, 48, 46]


def read_csv(path):
    with path.open() as file:
        return list(csv.DictReader(file))


def statistics_for(index):
    histogram = read_csv(RESULTS / f'M{index}-distribution.csv')
    pairs = sum(int(row['count']) for row in histogram)
    assert pairs == 65536
    edges = [int(row['iterations']) + int(row['correction']) for row in histogram]
    average = sum(edge * int(row['count']) for edge, row in zip(edges, histogram)) / pairs
    return min(edges), average, max(edges)


def style(axis, ylabel):
    axis.set_ylabel(ylabel)
    axis.spines[['top', 'right']].set_visible(False)
    axis.grid(axis='y', alpha=0.18)
    axis.set_axisbelow(True)


def save(figure, name):
    figure.savefig(FIGURES / name, dpi=180, bbox_inches='tight', facecolor='white')
    plt.close(figure)


def main():
    plt.rcParams.update({'font.size': 10, 'axes.titlesize': 12, 'font.family': 'DejaVu Sans'})
    FIGURES.mkdir(parents=True, exist_ok=True)
    stats = [statistics_for(i) for i in range(1, 5)]
    circuits = sorted((ROOT / 'simulations/multiplication').glob('*/*.circ'))
    costs = [estimate(count(path)) for path in circuits]
    figure, axes = plt.subplots(1, 2, figsize=(11, 4.3), layout='constrained')
    for axis, offset, title in zip(axes, (1, 2), ('Uniform mean latency', 'Worst-case latency')):
        values = [item[offset] + 7 for item in stats]
        bars = axis.bar(LABELS, values, color=COLORS, width=0.65)
        axis.bar_label(bars, labels=[f'{value:g}' for value in values], padding=4)
        axis.set_ylim(0, max(values) * 1.18)
        axis.set_title(title)
        style(axis, 'Rising edges per MUL instruction')
    save(figure, 'cycle-comparison.png')

    figure, axes = plt.subplots(1, 2, figsize=(11, 4.3), layout='constrained')
    for axis, field, title, ylabel in zip(axes, (1, 0),
            ('Normalized extension area', 'Additional functional storage'),
            ('Area units (model)', 'Storage bits')):
        values = [cost[field] for cost in costs]
        bars = axis.bar(LABELS, values, color=COLORS, width=0.65)
        axis.bar_label(bars, padding=4)
        axis.set_ylim(0, max(values) * 1.18)
        axis.set_title(title)
        style(axis, ylabel)
    save(figure, 'hardware-comparison.png')

    figure, axis = plt.subplots(figsize=(7.5, 4.8), layout='constrained')
    for label, color, cost, stat in zip(LABELS, COLORS, costs, stats):
        axis.scatter(cost[1], stat[1] + 7, s=70, color=color)
        axis.annotate(label.replace('\n', ' '), (cost[1], stat[1] + 7),
                      xytext=(6, 7), textcoords='offset points', fontsize=9)
    axis.set_xlim(275, 620)
    axis.set_ylim(0, 156)
    axis.set_xlabel('Additional functional area units (model)')
    style(axis, 'Uniform mean instruction edges')
    axis.set_title('Measured latency versus modeled hardware cost')
    save(figure, 'area-latency.png')

    figure, axis = plt.subplots(figsize=(11, 4.9), layout='constrained')
    named = [read_csv(RESULTS / f'M{i}-instructions.csv') for i in range(1, 5)]
    labels = [f"{row['a']}×{row['b']}" for row in named[0]]
    for label, color, measurements in zip(LABELS, COLORS, named):
        assert labels == [f"{row['a']}×{row['b']}" for row in measurements]
        axis.plot(range(len(labels)), [int(row['total']) for row in measurements],
                  label=label.replace('\n', ' '), color=color, marker='o', markersize=3)
    axis.set_xticks(range(len(labels)), labels, rotation=65, ha='right', fontsize=8)
    axis.set_xlabel('Documented operand pair A × B (CPU measurements)')
    style(axis, 'Rising edges per MUL instruction')
    axis.legend(frameon=False, loc='upper left')
    axis.set_title('Operand dependence in the complete computer')
    save(figure, 'operand-variation.png')


    trace = read_csv(RESULTS / '02-shift-and-add-trace.csv')
    figure, axes = plt.subplots(3, 1, figsize=(8, 5.2), sharex=True, layout='constrained')
    edges = [int(row['edge']) for row in trace]
    for axis, signal, color in zip(axes[:2], ('busy', 'done'), COLORS[:2]):
        axis.step(edges, [int(row[signal]) for row in trace], where='post', color=color, linewidth=2)
        axis.set_ylim(-0.15, 1.3)
        axis.set_yticks([0, 1])
        style(axis, signal.upper())
    axes[2].step(edges, [int(row['iterations']) for row in trace], where='post', color=COLORS[2])
    style(axes[2], 'ITERATIONS')
    axes[2].set_xticks(edges)
    axes[2].set_xlabel('Bench edge after propagation (edge 0 is initialization)')
    axes[0].set_title('M2 control trace for 13 × 11')
    save(figure, 'control-timing.png')


if __name__ == '__main__':
    main()
