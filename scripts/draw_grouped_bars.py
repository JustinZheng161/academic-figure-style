import argparse
from pathlib import Path
import numpy as np,csv
import textwrap
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from figure_style import from_cli
parser = argparse.ArgumentParser(description="Render the grouped bars and synthetic observations")
parser.add_argument("--output-dir", type=Path, default=Path(__file__).resolve().parent)
parser.add_argument("--style",type=Path,help="project figure-style.json")
args=parser.parse_args()
style=from_cli(parser,args.style,width=100,aspect=100/79,body=8.1,axis=.7)
style.apply("grouped-bars-v1",tick_length=3)
root=args.output_dir
root.mkdir(parents=True, exist_ok=True)
rng=np.random.default_rng(506)
labels=['Baseline','Variant A','Variant B','Variant A+B','Variant C']
groups=['Probe 1','Probe 2','Probe 3','Probe 4']
center=np.array([[1.00,1.00,1.00,1.00],[.92,.31,.18,1.10],[1.07,.18,.28,1.03],[1.15,.16,.17,1.11],[.88,.67,.27,.75]])
sigma=np.array([[.07,.05,.05,.06],[.08,.08,.03,.09],[.11,.06,.07,.07],[.12,.04,.03,.08],[.09,.09,.06,.10]])
obs=np.clip(center[...,None]+rng.normal(size=(*center.shape,6))*sigma[...,None],0,None)
assert np.isfinite(obs).all()
with (root/'Grouped-Bars-Synthetic.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['variant','probe','replicate','normalized_response'])
 for (i,j,k),v in np.ndenumerate(obs):w.writerow([labels[i],groups[j],k+1,f'{v:.8f}'])
mean=obs.mean(axis=2);sd=obs.std(axis=2,ddof=1)
colors=[style.colors[f"probe_{i}"] for i in range(1,5)]
ink=style.colors["ink"] if args.style else "#28313A"
muted=style.colors["muted"] if args.style else "#46525D"
fig=plt.figure(figsize=style.figsize)
ax=fig.add_axes(style.axes_bounds or [.17,.245,.78,.59])
xx=np.arange(len(labels)); offs=np.array([-.258,-.086,.086,.258])
for j,c in enumerate(colors):
 ax.bar(xx+offs[j],mean[:,j],yerr=sd[:,j],color=c,width=.153,edgecolor=ink,linewidth=style.line(.38),error_kw={'elinewidth':.62,'capthick':.6,'capsize':1.35},zorder=3)
ax.set_xlim(-.47,len(labels)-.53);ax.set_ylim(0,1.55);ax.set_yticks([0,.5,1,1.5]);ax.set_ylabel('Normalized response')
rotation=24 if style.category_rotation is None else style.category_rotation
shown=[textwrap.fill(label,style.category_wrap,break_long_words=False) for label in labels] if style.category_wrap else labels
ax.set_xticks(xx,shown,rotation=rotation,ha='center' if rotation == 0 else 'right',
              rotation_mode='anchor',fontsize=style.size('axis',7))
ax.axhline(1,lw=.6,ls=(0,(3,3)),color='#9CA2A6',zorder=0)
anchor={"bbox_to_anchor":(.5,1.04)} if style.legend_y is None else {
    "bbox_to_anchor":(.55,style.legend_y),"bbox_transform":fig.transFigure}
ax.legend(handles=[Patch(facecolor=c,edgecolor=ink,label=n,linewidth=style.line(.35)) for c,n in zip(colors,groups)],loc='lower center',**anchor,frameon=False,ncol=4,handlelength=1.,columnspacing=.75,fontsize=style.size('legend',6.7))
fig.text(.033,.044,'Style study • synthetic observations • mean ± SD, n = 6',fontsize=style.size('note',6.9),color=muted)
for ext in ('svg','pdf','png'):
 metadata = {'Date': None} if ext == 'svg' else (
     {'CreationDate': None, 'ModDate': None} if ext == 'pdf' else None)
 fig.savefig(root/f'Grouped-Bars-Ref14.{ext}', dpi=225, metadata=metadata)
plt.close(fig)
style.receipt(root,"grouped-bars",{"ink","muted","probe_1","probe_2","probe_3","probe_4","legend","note"})
