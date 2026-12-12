import argparse
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--time', type=Path, default=Path('results/benchmark_time.csv'))
    parser.add_argument('--memory', type=Path, default=Path('results/benchmark_memory.csv'))
    parser.add_argument('--output', type=Path, default=Path('results/graphs'))
    args = parser.parse_args()
    timing = pd.read_csv(args.time)
    memory = pd.read_csv(args.memory)
    args.output.mkdir(parents=True, exist_ok=True)
    for metric in ('success','ms','expanded','makespan','soc','vertex','edge','peak_bytes'):
        data = (memory if metric == 'peak_bytes' else timing).dropna(subset=[metric])
        if metric in ('makespan','soc'):
            data = data[data.success == 1]
        if data.empty:
            continue
        ax = data.groupby(['agents','mode'])[metric].mean().unstack().plot(marker='o')
        ax.set_ylabel(metric)
        ax.set_xlabel('Nombre de robots')
        ax.figure.tight_layout()
        ax.figure.savefig(args.output / f'{metric}.png', dpi=150)
        plt.close(ax.figure)

if __name__ == '__main__':
    main()
