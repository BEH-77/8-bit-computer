"""Recalculate nine-circuit inventories, timing statistics and clock sensitivity."""
import argparse
import csv
from pathlib import Path
from arithmetic_cost import count, estimate
from arithmetic_circuit import ROOT


def rows(path):
    with path.open() as stream: return list(csv.DictReader(stream))


def save(path, data):
    with path.open('w', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(data[0]))
        writer.writeheader(); writer.writerows(data)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=ROOT/'.results/analysis')
    parser.add_argument('--plot', action='store_true')
    args = parser.parse_args(); args.output.mkdir(parents=True, exist_ok=True)
    summary, inventory = [], []
    for group,prefix,depths in [('multiplication','M',[39,24,48,46]),('division','D',[22,24,30,51])]:
        for i,path in enumerate(sorted((ROOT/'simulations'/group).glob('*/*.circ')),1):
            costs = count(path); bits,area=estimate(costs)
            if group=='division': bits+=29;area+=298
            hist=rows(ROOT/'docs'/group/'results'/f'{prefix}{i}-distribution.csv')
            valid=[r for r in hist if group!='division' or int(r['iterations'])!=0]
            n=sum(int(r['count']) for r in valid)
            work=[(int(r['iterations'])+int(r['correction']),int(r['count'])) for r in valid]
            avg=sum(x*c for x,c in work)/n
            summary.append(dict(design=f'{prefix}{i}',population=n,work_min=min(x for x,c in work),work_mean=avg,work_max=max(x for x,c in work),fetch=3,operand=2,init=1,write_back=1,total_min=min(x for x,c in work)+7,total_mean=avg+7,total_max=max(x for x,c in work)+7,storage_bits=bits,area_units=area,arithmetic_depth=depths[i-1],clock_depth=max(depths[i-1],26 if prefix=='D' and i in (1,3) else 24 if prefix=='D' else 0)))
            for (kind,width,inputs,select),number in sorted(costs.items()):
                inventory.append(dict(design=f'{prefix}{i}',boundary='divider-only' if group=='division' else 'complete-extension',component=kind,width=width,inputs=inputs,select=select,count=number))
    path=ROOT/'simulations/final/sap1-mul-div.circ';costs=count(path);bits,area=estimate(costs)
    for mode in ('MUL','DIV'):
        hist=rows(ROOT/'docs/final/results'/f'{"M2" if mode=="MUL" else "D2"}-distribution.csv')
        valid=[r for r in hist if mode=='MUL' or int(r['iterations'])!=0]
        n=sum(int(r['count']) for r in valid); work=[(int(r['iterations'])+int(r['correction']),int(r['count'])) for r in valid]
        mean=sum(x*c for x,c in work)/n
        summary.append(dict(design='Shared-'+mode,population=n,work_min=min(x for x,c in work),work_mean=mean,work_max=max(x for x,c in work),fetch=3,operand=2,init=1,write_back=1,total_min=min(x for x,c in work)+7,total_mean=mean+7,total_max=max(x for x,c in work)+7,storage_bits=bits,area_units=area,arithmetic_depth=28,clock_depth=28))
    for (kind,width,inputs,select),number in sorted(costs.items()):
        inventory.append(dict(design='Shared',boundary='complete-extension',component=kind,width=width,inputs=inputs,select=select,count=number))
    save(args.output/'comparison.csv',summary);save(args.output/'inventory.csv',inventory)
    sensitivity=[]
    for floor in (0,16,24,32,48,64,96):
        for row in summary:
            period=max(floor,row['clock_depth'])
            sensitivity.append(dict(common_depth=floor,design=row['design'],period_levels=period,conditional_mean_time=row['total_mean']*period,conditional_worst_time=row['total_max']*period,conditional_area_delay=row['area_units']*row['total_mean']*period))
    save(args.output/'sensitivity.csv',sensitivity)
    # Workload population: A uniform, B uniform over 1..4 rather than 1..255.
    workload=[]
    for divisor_max in (1,4,16,255):
        values=[a//b+1 for a in range(256) for b in range(1,divisor_max+1)]
        corrections=sum((a//b)%2==0 for a in range(256) for b in range(1,divisor_max+1))
        workload.append(dict(divisor_min=1,divisor_max=divisor_max,pairs=len(values),D1_mean_total=7+sum(values)/len(values),D2_mean_total=15,D3_mean_total=15+corrections/len(values),D4_mean_total=11,shared_mean_total=15))
    save(args.output/'workloads.csv',workload)
    if args.plot:
        import matplotlib
        matplotlib.use('Agg')
        import matplotlib.pyplot as plt
        plt.rcParams.update({'font.size':10,'figure.dpi':160,'axes.spines.top':False,'axes.spines.right':False})
        fig,axes=plt.subplots(1,2,figsize=(12,4.8))
        for ax,key,title in zip(axes,['storage_bits','area_units'],['Functional storage (bits)','Normalized extension area (units)']):
            vals=[summary[5][key],summary[-1][key]]
            bars=ax.bar(['Separate M2 + D2','Shared MUL/DIV'],vals,color=['#426b8e','#32806c'])
            ax.bar_label(bars,padding=4);ax.set_ylim(0,max(vals)*1.22);ax.set_ylabel(title)
        fig.suptitle('Complete arithmetic extension above the same SAP-1 baseline')
        fig.tight_layout();fig.savefig(args.output/'sharing.png');plt.close(fig)
        fig,axes=plt.subplots(1,2,figsize=(13,5))
        for ax,ids,title in [(axes[0],['M1','M2','M3','M4','Shared-MUL'],'Multiplication'),(axes[1],['D1','D2','D3','D4','Shared-DIV'],'Division: uniform valid inputs')]:
            for name in ids:
                selected=[r for r in sensitivity if r['design']==name]
                ax.plot([r['common_depth'] for r in selected],[r['conditional_mean_time'] for r in selected],marker='o',label=name)
            ax.set_title(title);ax.set_xlabel('Common RAM/control path (assumed levels)');ax.set_ylabel('Mean instruction time index (edge × level)');ax.legend();ax.grid(alpha=.2)
        axes[0].set_yscale('log')
        fig.suptitle('Sensitivity model: period = max(common path, arithmetic clock budget)')
        fig.tight_layout();fig.savefig(args.output/'sensitivity.png');plt.close(fig)
        fig,ax=plt.subplots(figsize=(11,5))
        labels=[r['design'] for r in summary]
        ax.bar(labels,[r['total_mean'] for r in summary],label='Uniform mean')
        ax.scatter(labels,[r['total_max'] for r in summary],color='#a84a37',marker='D',label='Worst case',zorder=3)
        ax.set_ylabel('Instruction rising edges');ax.set_title('Nine circuits; both shared operating modes shown separately');ax.legend();ax.tick_params(axis='x',rotation=25)
        fig.tight_layout();fig.savefig(args.output/'latency.png');plt.close(fig)
    print(f'Wrote inventories and derived statistics to {args.output}')

if __name__=='__main__': main()
