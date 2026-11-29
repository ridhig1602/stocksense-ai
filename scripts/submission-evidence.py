"""Render saved, genuine synthetic results; does not retrain or tune models."""
import os,sys,json,csv,shutil,hashlib
from pathlib import Path
from datetime import date
ROOT=Path(__file__).resolve().parents[1]
os.environ.setdefault('MPLCONFIGDIR',str(ROOT/'tmp/matplotlib'))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import numpy as np
sys.path.insert(0,str(ROOT/'apps/api'))
from app.data.repository import Repository
from app.intelligence.models import ModelStore
from app.intelligence.reports import report_data,make_pdf
OUT=ROOT/'docs/submission';SRC=ROOT/'docs/core-evidence'
for name in ['results','tables','figures']:(OUT/name).mkdir(parents=True,exist_ok=True)
for path in SRC.glob('*.json'):shutil.copyfile(path,OUT/'results'/path.name)
load=lambda name:json.loads((SRC/f'{name}.json').read_text())
runs=[load('product-forecast'),load('aggregate-forecast')];labels=['Product P001','Aggregate observed quantity']
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#CBD5E1','axes.labelcolor':'#334155','text.color':'#111827','xtick.color':'#64748B','ytick.color':'#64748B','figure.facecolor':'white','axes.grid':True,'grid.alpha':.2,'grid.color':'#94A3B8'})
def save(fig,name):
    fig.text(.02,.015,'Synthetic demonstration only • Seed 20261129 • No real-world validation',fontsize=8,color='#64748B')
    fig.savefig(OUT/'figures'/f'{name}.png',dpi=180,bbox_inches='tight')
    fig.savefig(OUT/'figures'/f'{name}.svg',bbox_inches='tight');plt.close(fig)
def table(name,rows):
    with (OUT/'tables'/f'{name}.csv').open('w',newline='') as file:
        writer=csv.DictWriter(file,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
comparison=[];predictions=[];forecasts=[];horizons=[]
for label,run in zip(labels,runs):
    comparison += [{'target':label,'selected':row['model']==run['model'],**row} for row in run['comparison']]
    for model,parts in run['model_predictions'].items():
        for split,values in parts.items():predictions += [{'target':label,'model':model,'split':split,**r} for r in values]
    forecasts += [{'target':label,'model':run['model'],**r} for r in run['forecast']]
    horizons += [{'target':label,'model':run['model'],'horizon_days':n,'predicted_quantity':round(sum(r['predicted'] for r in run['forecast'][:n]),4)} for n in [7,30,60,90]]
table('model-comparison',comparison);table('actual-versus-predicted',predictions);table('daily-forecasts',forecasts);table('forecast-horizons',horizons)
fig,axes=plt.subplots(1,2,figsize=(13,5.5));fig.subplots_adjust(bottom=.27,top=.81,wspace=.27)
for ax,label,run in zip(axes,labels,runs):
    x=np.arange(4);rows=run['comparison']
    ax.bar(x-.18,[r['validation_mae'] for r in rows],.36,color='#6366F1',label='Validation MAE')
    ax.bar(x+.18,[r['test_mae'] for r in rows],.36,color='#0891B2',label='Independent test MAE')
    ax.set_xticks(x,['Seasonal naive','Linear regression','Random Forest','XGBoost'],rotation=20,ha='right');ax.set_ylabel('Absolute error (quantity units)');ax.set_title(f'{label}\nSelected on validation: {run["model"]}',fontsize=11);ax.legend(fontsize=8);ax.set_axisbelow(True)
fig.suptitle('Four-model comparison — lower MAE is better',fontsize=16);save(fig,'model-comparison')
fig,axes=plt.subplots(2,1,figsize=(12,7.5));fig.subplots_adjust(hspace=.55,bottom=.12,top=.88)
for ax,label,run in zip(axes,labels,runs):
    rows=run['evaluation'];dates=[date.fromisoformat(r['date']) for r in rows]
    ax.plot(dates,[r['actual'] for r in rows],color='#6366F1',marker='o',markersize=3,label='Actual')
    ax.plot(dates,[r['predicted'] for r in rows],color='#0891B2',label='Predicted')
    ax.set_title(f'{label} — {run["model"]} | test R² {run["test_metrics"]["r2"]:.4f}',fontsize=11);ax.set_ylabel('Daily quantity');ax.xaxis.set_major_formatter(mdates.DateFormatter('%d %b'));ax.legend(fontsize=8)
fig.suptitle('Untouched test dates — actual versus predicted',fontsize=16);save(fig,'actual-versus-predicted')
fig,axes=plt.subplots(2,1,figsize=(12,8));fig.subplots_adjust(hspace=.5,bottom=.14,top=.89)
for ax,label,run in zip(axes,labels,runs):
    past=run['history'][-60:];future=run['forecast'];dates=[date.fromisoformat(r['date']) for r in future]
    ax.plot([date.fromisoformat(r['date']) for r in past],[r['actual'] for r in past],color='#6366F1',label='Observed history')
    ax.plot(dates,[r['predicted'] for r in future],color='#0891B2',label='Recursive forecast')
    ax.fill_between(dates,[r['lower'] for r in future],[r['upper'] for r in future],color='#22D3EE',alpha=.18,label='Heuristic error band')
    ax.axvline(date.fromisoformat(run['as_of']),color='#64748B',linestyle='--',linewidth=1)
    ax.set_title(f'{label} — {run["model"]}',fontsize=11);ax.set_ylabel('Daily quantity');ax.xaxis.set_major_formatter(mdates.DateFormatter('%b %Y'));ax.legend(fontsize=8,ncol=3)
fig.suptitle('90-day forecast from 2025 history — not future observed outcomes',fontsize=15)
fig.text(.02,.065,'Bands are uncalibrated ±1.96 validation RMSE; 60/90-day accuracy has not been independently evaluated.',fontsize=9,color='#475569');save(fig,'forecast-90-days')
eda=load('eda');fig,axes=plt.subplots(1,2,figsize=(12,5));fig.subplots_adjust(bottom=.2,top=.82,wspace=.3)
months=[date.fromisoformat(r['date']).strftime('%b') for r in eda['series']]
for ax,key,color in zip(axes,['quantity','revenue'],['#6366F1','#0891B2']):
    ax.bar(months,[r[key] for r in eda['series']],color=color);ax.set_title('Monthly '+key);ax.set_ylabel('Quantity (units)' if key=='quantity' else f'Revenue ({eda["currency"]})');ax.tick_params(axis='x',rotation=35);ax.set_axisbelow(True)
fig.suptitle('Exploratory analysis — observed synthetic commerce, 2025',fontsize=15);save(fig,'monthly-eda')
repo=Repository(ROOT/'data/core-evidence');owner='local-synthetic-evidence';meta=repo.list(owner)[0];meta,result=repo.get(owner,meta['id'])
(OUT/'results'/'sample-business-report.pdf').write_bytes(make_pdf(report_data(meta,result,'P001',ModelStore(repo,owner,meta['id'],meta))))
manifest=[]
for sub in ['figures','tables','results']:
    for path in sorted((OUT/sub).glob('*')):manifest.append({'path':str(path.relative_to(OUT)),'sha256':hashlib.sha256(path.read_bytes()).hexdigest()})
(OUT/'evidence-manifest.json').write_text(json.dumps({'kind':'Synthetic demonstration evidence','pipeline_version':runs[0]['training']['pipeline_version'],'files':manifest},indent=2)+'\n')
print(json.dumps({'figures':4,'table_rows':{'comparison':len(comparison),'predictions':len(predictions),'forecasts':len(forecasts)},'report':'docs/submission/results/sample-business-report.pdf'}))
