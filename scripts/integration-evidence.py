"""Reproduce local synthetic forecast and report evidence. No persisted user data."""
import sys,json,hashlib
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'apps/api'))
from app.data.demo import generate_demo
from app.data.ingestion import read_file,preview
from app.data.preprocessing import preprocess
from app.data.schema import ProcessOptions
from app.intelligence.engine import forecast,inventory
from app.intelligence.reports import report_data,make_pdf
raw=generate_demo();parsed=read_file(raw,'demo.csv');result=preprocess(parsed,ProcessOptions(mapping=preview(parsed)['mapping']))
meta={'name':'Synthetic commerce demonstration','synthetic':True,'sha256':hashlib.sha256(raw).hexdigest()}
folder=root/'docs/integration';folder.mkdir(parents=True,exist_ok=True)
(folder/'calculations.json').write_text(json.dumps({'provenance':meta,'forecast':forecast(result['records'],'P001'),'inventory':inventory(result['records'])},indent=2)+'\n')
output=root/'output/pdf';output.mkdir(parents=True,exist_ok=True)
(output/'integration-demo-summary.pdf').write_bytes(make_pdf(report_data(meta,result,'P001')))
print('Saved synthetic calculations and three-page report evidence.')
