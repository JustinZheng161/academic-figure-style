import argparse
from pathlib import Path
import os
os.environ.setdefault('MPLCONFIGDIR','/tmp/md-chart-config')
import csv
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, Normalize, TwoSlopeNorm
from matplotlib.cm import ScalarMappable
from matplotlib.lines import Line2D
from matplotlib.patches import Patch, Polygon, FancyArrowPatch
from scipy.stats import gaussian_kde
from figure_style import from_cli
rng=np.random.default_rng(1422)
parser = argparse.ArgumentParser(description="Render eight synthetic academic chart examples")
parser.add_argument("--output-dir", type=Path, default=Path(__file__).resolve().parent)
parser.add_argument("--style",type=Path,help="project figure-style.json")
args=parser.parse_args()
style=from_cli(parser,args.style,width=106.68,aspect=4.2/4.0,body=8.2,axis=.8)
style.apply("chart-examples-v1")
root=args.output_dir
root.mkdir(parents=True,exist_ok=True)
ink,muted=(style.colors[k] for k in ("ink","muted"))
teal,pink,purple,orange=(style.colors[k] for k in ("class_a","class_b","class_c","class_d"))
div,bdiv,mag,kmap=(LinearSegmentedColormap.from_list(k,style.ramps[k]) for k in ("signed","effect","count","density"))
def canvas(title, area=(.20,.19,.74,.53), note='Synthetic example'):
    f=plt.figure(figsize=style.figsize); f.text(.5,.947,title,ha='center',va='top',weight='bold',fontsize=style.size("title",11))
    ax=f.add_axes(area)
    f.text(.5,.025,note,ha='center',color=muted,fontsize=style.size("note",7.0))
    return f,ax
def bar(f,cmap,norm,ticks,lab,location=(.25,.80,.50,.035),formatter=None):
    cax=f.add_axes(location)
    cb=f.colorbar(ScalarMappable(norm=norm,cmap=cmap),cax=cax,orientation='horizontal',ticks=ticks)
    cb.outline.set_visible(False); cax.tick_params(labelsize=style.size("axis",7),length=2,pad=2)
    if cb.solids is not None: cb.solids.set_rasterized(False)
    if formatter: cax.set_xticklabels(formatter)
    f.text(location[0]-.018,location[1]+location[3]/2,lab,ha='right',va='center',weight='bold',fontsize=7.7)
def csvdump(name,head,rows):
    with (root/(name+'.csv')).open('w',newline='') as out:
        w=csv.writer(out);w.writerow(head);w.writerows(rows)
def save(f,name):
    for ext in ('svg','pdf','png'):
        metadata = {'Date': None} if ext == 'svg' else (
            {'CreationDate': None, 'ModDate': None} if ext == 'pdf' else None)
        f.savefig(root/(name+'.'+ext), dpi=210, metadata=metadata)
    plt.close(f)
def tiles(ax,a,cmap,norm):
    y,x=a.shape; ax.pcolormesh(np.arange(x+1)-.5,np.arange(y+1)-.5,a,cmap=cmap,norm=norm,edgecolors='white',linewidth=.45)
    ax.set_ylim(y-.5,-.5); ax.set_aspect('equal'); ax.tick_params(length=2.5,pad=3)
# 1. Signed rectangular matrix.
name='C01-Signed-Heatmap'; cols=[f'S{i:02}' for i in range(1,13)]; rows=[f'M{i:02}' for i in range(1,13)]
A=rng.normal(0,.42,(12,12))+np.outer(np.linspace(.05,.95,12),np.r_[np.full(6,-.25),np.linspace(.35,1.05,6)])
An=(A-A.mean(1,keepdims=True))/A.std(1,ddof=1,keepdims=True); rngnorm=TwoSlopeNorm(0,vmin=-2.5,vmax=2.5)
f,ax=canvas('Marker scores by sample',area=(.20,.21,.70,.54));tiles(ax,An,div,rngnorm)
ax.set_xticks(range(12),cols,rotation=45,ha='right');ax.set_yticks(range(12),rows);ax.set(xlabel='Samples',ylabel='Markers')
bar(f,div,rngnorm,[-2,-1,0,1,2],'z')
csvdump(name,['marker','sample','standardized_score_z'],[(r,c,An[i,j]) for i,r in enumerate(rows) for j,c in enumerate(cols)])
save(f,name)
# 2. Equilateral ternary, pastel groups with black point outlines.
name='C02-Ternary-Scatter'; f,ax=canvas('Sample composition by class',area=(.11,.12,.78,.68))
tri=np.array([[.5,np.sqrt(3)/2],[0.,0.],[1.,0.]])
ax.add_patch(Polygon(tri,fill=False,ec=ink,lw=1.15,zorder=2))
def proj(a):return np.asarray(a)@tri
for t in [.2,.4,.6,.8]:
    for index in range(3):
        other=[k for k in range(3) if k!=index]
        q=np.zeros((2,3));q[:,index]=t;q[0,other[0]]=1-t;q[1,other[1]]=1-t
        ax.plot(*proj(q).T,color='#e1e3e3',lw=.48,zorder=0)
l=[]
for g,alpha,co,marker in [('Class A',[2.5,4.2,2.2],teal,'o'),
                          ('Class B',[3.8,2.,3.3],pink,'s'),
                          ('Class C',[2.0,2.5,4.3],purple,'^')]:
    p=rng.dirichlet(alpha,13);l.extend((g,*v) for v in p)
    ax.scatter(*proj(p).T,c=co,s=29,marker=marker,label=g,ec='#475156',lw=.45,alpha=.94,zorder=3)
for x,y,t in [(.5,.915,'Component 1'),(.04,-.062,'Component 2'),(.96,-.062,'Component 3')]:ax.text(x,y,t,ha='center',fontsize=style.size("panel_label",8.4),weight='bold')
ax.text(.5,-.133,'Within each point, proportions sum to 1',ha='center',color=muted,fontsize=7.1)
ax.set(xlim=(-.13,1.13),ylim=(-.16,.96));ax.set_aspect('equal');ax.axis('off')
ax.legend(loc='upper center',bbox_to_anchor=(.5,1.14),ncol=3,frameon=False,columnspacing=1.15,handletextpad=.25,fontsize=style.size("legend",7.2))
csvdump(name,['class','component_1_fraction','component_2_fraction','component_3_fraction'],l)
save(f,name)
# 3. Correlation matrix, actual Pearson statistics from supplied numeric CSV.
name='C03-Annotated-Correlation'; g=rng.standard_normal(180); h=rng.standard_normal(180)
L=np.array([.71,.65,.63,.69,-.30,-.14]); H=np.array([0,.1,.03,-.05,.57,.66]); X=g[:,None]*L+h[:,None]*H+rng.normal(0,.65,(180,6))
R=np.corrcoef(X,rowvar=False); index=[f'M0{i}' for i in [1,2,3,4,5,6]]; norm=TwoSlopeNorm(0,vmin=-1,vmax=1)
f,ax=canvas('Pairwise marker correlations',area=(.20,.20,.71,.55));tiles(ax,R,div,norm)
ax.set_xticks(range(6),index,rotation=45,ha='right');ax.set_yticks(range(6),index)
for i in range(6):
    for j in range(6):
        if i!=j: ax.text(j,i,f'{R[i,j]:+.2f}',ha='center',va='center',fontsize=7.5,weight='bold',color='#20292f')
bar(f,div,norm,[-1,-.5,0,.5,1],'r')
csvdump(name,index,X);csvdump(name+'-Matrix',['marker']+index,[(a,*R[i]) for i,a in enumerate(index)])
save(f,name)
# 4. Bubble matrix: separate continuous effect color and count-mark area.
name='C04-Size-Color-Dot-Matrix'; f,ax=canvas('Pathway breadth by cohort',area=(.24,.17,.68,.56))
cohorts=['Discovery','Validation','Holdout']; programmes=['Adhesion','Response','Transport','Repair','Stress','Cycle']
effects=np.array([[.72,.94,.83],[.42,.37,.49],[.09,.15,.03],[-.30,-.18,-.42],[-.57,-.43,-.66],[.62,.73,.57]])
counts=np.array([[46,51,48],[31,31,33],[19,25,22],[14,9,22],[32,27,39],[36,43,34]])
norm=TwoSlopeNorm(0,vmin=-.8,vmax=1); A=lambda n: 4*np.asarray(n)
for iy in range(6):
    ax.scatter(range(3),[iy]*3,s=A(counts[iy]),c=effects[iy],cmap=bdiv,norm=norm,edgecolors='#424b50',linewidths=.6)
ax.set(xlim=(-.47,2.47),ylim=(5.6,-.6));ax.set_xticks(range(3),cohorts);ax.set_yticks(range(6),programmes)
for s in ax.spines.values():s.set_visible(False)
ax.tick_params(length=0,pad=7)
bar(f,bdiv,norm,[-.8,0,.5,1],'Effect',(.19,.803,.31,.030))
sz=f.add_axes([.55,.759,.38,.1]);sz.set_xlim(0,3.7);sz.set_ylim(0,1);sz.axis('off')
sz.text(.02,.59,'Count',ha='left',va='center',weight='bold',fontsize=7.5)
for k,n in enumerate([15,30,45]):
    sz.scatter(1.18+k*.94,.61,s=A(n),facecolors='white',edgecolors='#424b50',linewidths=.5)
    sz.text(1.18+k*.94,.02,str(n),ha='center',va='bottom',fontsize=6.5)
csvdump(name,['pathway','cohort','unitless_effect','count'],[(p,c,effects[i,j],counts[i,j]) for i,p in enumerate(programmes) for j,c in enumerate(cohorts)])
save(f,name)
# 5. Signed bars with semantic colors and labels on both sides of zero.
name='C05-Signed-Category-Bars'; f,ax=canvas('Signed changes by marker',area=(.18,.23,.76,.49))
labels=[f'M0{i}' for i in range(1,9)]; vals=np.array([1.68,1.39,1.19,-.71,-.58,.87,1.29,.94])
klass=['Signal','Effector','Response','Matrix','Stress','Cycle','Control','Control']
pal=dict(zip(['Signal','Effector','Response','Matrix','Stress','Cycle','Control'],[pink,orange,purple,teal,'#abb1b4','#b5d871','#ebca96']))
ax.bar(range(8),vals,color=[pal[k] for k in klass],width=.74,edgecolor=ink,linewidth=style.line(.7))
ax.axhline(0,color=ink,lw=.9);ax.set_ylim(-1.18,2.06);ax.set_xticks(range(8),labels,rotation=45,ha='right');ax.set_ylabel('log2 fold change')
for i,v in enumerate(vals): ax.text(i,v+(.07 if v>0 else -.075),f'{v:+.2f}',ha='center',va=('bottom' if v>0 else 'top'),fontsize=6.4,weight='bold')
f.legend(handles=[Patch(fc=col,ec=ink,lw=.55,label=k) for k,col in pal.items()],loc='upper center',bbox_to_anchor=(.5,.868),ncol=4,frameon=False,fontsize=style.size("legend",6.55),handlelength=1.13,columnspacing=.75)
csvdump(name,['marker','category','log2_fold_change'],zip(labels,klass,vals))
save(f,name)
# 6–7 share one synthetic point sample so binning and smoothing can be compared.
spec=[((4.0,4.58),[[.54,-.14],[-.14,.52]],480),((5.1,3.78),[[.31,.03],[.03,.25]],300),((6.19,6.52),[[.46,-.05],[-.05,.40]],420)]
cloud=np.concatenate([rng.multivariate_normal(m,c,n) for m,c,n in spec])
xy=[(2,8),(2,8.7)]
name='C06-Binned-Count-Heatmap'
H,x,y=np.histogram2d(*cloud.T,bins=(30,30),range=xy); norm=Normalize(0,max(14,int(H.max())))
f,ax=canvas('Three regions in score space', area=(.18,.17,.76,.56),
            note=f'Synthetic example · 30 × 30 bins · {int(H.sum()):,}/{len(cloud):,} points shown')
ax.pcolormesh(x,y,H.T,cmap=mag,norm=norm,shading='flat')
ax.set(xlim=xy[0],ylim=xy[1],xlabel='Program A score',ylabel='Program B score',yticks=[2,4,6,8])
bar(f,mag,norm,[0,4,8,12],'Count')
csvdump(name,['program_a_score','program_b_score'],cloud);csvdump(name+'-Bins',['x_left','x_right','y_lower','y_upper','count'],[(x[i],x[i+1],y[j],y[j+1],int(H[i,j])) for i in range(30) for j in range(30)])
save(f,name)
# KDE: actual density with continuous calibrated legend, thin white isolines.
name='C07-KDE-Contour-Density'
bandwidth = .26
f,ax=canvas('Smoothed density in score space', area=(.18,.17,.76,.56),
            note=f'Synthetic example · Gaussian KDE · bandwidth factor {bandwidth:g} · n = {len(cloud):,}')
kx=np.linspace(*xy[0],151); ky=np.linspace(*xy[1],151); gx,gy=np.meshgrid(kx,ky)
density=gaussian_kde(cloud.T,bw_method=bandwidth)(np.array([gx.ravel(),gy.ravel()])).reshape(gy.shape)
norm=Normalize(0,max(.12,float(density.max()))); levels=np.linspace(0,norm.vmax,17)
ax.contourf(gx,gy,density,levels=levels,cmap=kmap,norm=norm)
ax.contour(gx,gy,density,levels=levels[2:-1],colors=['white'],linewidths=.48,alpha=.92)
ax.set(xlim=xy[0],ylim=xy[1],xlabel='Program A score',ylabel='Program B score',yticks=[2,4,6,8])
bar(f,kmap,norm,[0,.04,.08,.12],'Density')
csvdump(name,['program_a_score','program_b_score'],cloud)
save(f,name)
# 8. Raw points with a line only inside a series and arrows for ordering.
name='C08-Group-Colored-Trajectories'; f,ax=canvas('Ordered trajectories by class',area=(.18,.17,.76,.56))
l=[]
trajectory_styles = [('A',pink,'o','-',12,16,.97),('B',purple,'s','--',19,29,.98),
                     ('C',teal,'^','-.',21,43,1.07),('D',orange,'D',':',22,23,1.19)]
for lab,col,marker,line,nstart,span,decay in trajectory_styles:
    for rep in range(2):
        tx=nstart+np.linspace(0,span+rep*2,8)+rng.normal(0,1.1,8)
        ty=107-decay*tx+(rep-.6)*3.2+rng.normal(0,2.4,8)
        ax.plot(tx,ty,color=col,linestyle=line,lw=style.line(1.03),alpha=.87)
        ax.scatter(tx,ty,s=18,marker=marker,fc=col,ec='#4a5059',lw=.4,zorder=2)
        ax.add_patch(FancyArrowPatch((tx[-2],ty[-2]),(tx[-1],ty[-1]),arrowstyle='-|>',mutation_scale=9,lw=.7,color=col,shrinkA=2,shrinkB=2,zorder=3))
        l.extend((lab,rep+1,t+1,tx[t],ty[t]) for t in range(8))
ax.set(xlim=(8,71),ylim=(30,103),xlabel='Activation score',ylabel='Burden score')
f.legend(handles=[Line2D([0],[0],marker=m,color=c,linestyle=line,lw=style.line(1.03),label=f'Class {g}',ms=4,markeredgecolor='#4a5059') for g,c,m,line,*_ in trajectory_styles],loc='upper center',bbox_to_anchor=(.5,.876),ncol=4,frameon=False,fontsize=style.size("legend",7.0),columnspacing=.85,handletextpad=.32)
csvdump(name,['class','replicate','step','activation_score','burden_score'],l)
save(f,name)
style.receipt(root,"chart-examples",{"ink","muted","class_a","class_b","class_c","class_d","signed","effect","count","density","legend","title","note","panel_label"})
