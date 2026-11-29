"""Printable business evidence with official branding and explicit assumptions."""
import io
import reportlab
from pathlib import Path
from datetime import datetime, timezone
from xml.sax.saxutils import escape
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_LEFT
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, PageBreak
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.cidfonts import UnicodeCIDFont
from reportlab.pdfbase.ttfonts import TTFont
from .engine import inventory, forecast
from app.data.analytics import analytics
from app.data.ingestion import DataError


def report_data(meta, result, product=None, artifact_store=None):
    stats=analytics(result['records'],result['options'])
    prediction=None
    if product:
        prediction=forecast(result['records'],product,30,artifact_store)
    stock=inventory(result['records'],artifact_store=artifact_store)
    return {'dataset':meta,'summary':result['summary'],'statistics':stats,'inventory':stock,'forecast':prediction}


def make_pdf(data):
    stream=io.BytesIO()
    doc=SimpleDocTemplate(stream,pagesize=(595.28,841.89),rightMargin=42,leftMargin=42,topMargin=42,bottomMargin=42,title='StockSense AI Business Summary',author='StockSense AI')
    pdfmetrics.registerFont(UnicodeCIDFont('STSong-Light'))
    pdfmetrics.registerFont(TTFont('StockSenseSans',str(Path(reportlab.__file__).parent/'fonts/Vera.ttf')))
    styles=getSampleStyleSheet()
    styles.add(ParagraphStyle(name='BrandTitle',fontName='Helvetica-Bold',fontSize=24,leading=30,textColor=colors.HexColor('#111827'),spaceAfter=14))
    styles.add(ParagraphStyle(name='Copy',fontName='StockSenseSans',fontSize=10,leading=15,textColor=colors.HexColor('#334155'),spaceAfter=10))
    styles.add(ParagraphStyle(name='Section',fontName='Helvetica-Bold',fontSize=14,leading=20,spaceBefore=18,spaceAfter=10,textColor=colors.HexColor('#6366F1')))
    story=[]
    def p(text):
        value=escape(str(text))
        if any(ord(char)>0x2E80 for char in str(text)):
            value='<font name="STSong-Light">'+value+'</font>'
        return Paragraph(value,styles['Copy'])
    def section(text):story.append(Paragraph(text,styles['Section']))
    def table(headers,rows,widths):
        values=[[p(h) for h in headers]]+[[p('Unavailable' if v is None else str(v)) for v in row] for row in rows]
        t=Table(values,colWidths=widths,repeatRows=1,hAlign='LEFT')
        t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#EEF2FF')),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#F8FAFC')]),('VALIGN',(0,0),(-1,-1),'TOP'),('TOPPADDING',(0,0),(-1,-1),8),('BOTTOMPADDING',(0,0),(-1,-1),5),('LINEBELOW',(0,0),(-1,0),.5,colors.HexColor('#6366F1'))]))
        story.append(t)
    logo=Path(__file__).resolve().parents[3]/'web/public/brand/logo.png'
    if logo.exists():story.append(Image(str(logo),width=58,height=49.3,hAlign='LEFT'))
    story += [Spacer(1,12),Paragraph('StockSense AI',styles['BrandTitle']),p('BUSINESS SUMMARY  /  Predict. Optimize. Grow.')]
    meta=data['dataset'];s=data['statistics'];k=s['kpis'];q=data['summary']
    story += [p(meta['name']),p(('SYNTHETIC DEMONSTRATION - not real-world findings.' if meta['synthetic'] else 'Calculated from user-provided records.')),p(f"Generated {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')} | Currency: {s['currency']} | Quantity unit: {s['unit']}"),p(f"Original SHA-256: {meta['sha256']}")]
    section('Executive results')
    fmt=lambda v:'Unavailable' if v is None else f'{v:,.2f}'
    table(['Metric','Calculated result','Coverage'],[['Revenue',fmt(k['revenue'])+' '+s['currency'],f"{s['coverage']['revenue_rows']} records"],['Quantity',fmt(k['quantity']),f"{s['coverage']['quantity_rows']} records"],['Gross profit',fmt(k['gross_profit'])+' '+s['currency'],f"{s['coverage']['profit_rows']} complete records"],['Gross margin',fmt(k['gross_margin'])+'%', 'Same complete rows'],['Identified products',k['products'],'Selected dataset']], [150,180,181])
    section('Quality and provenance')
    story += [p(f"{q['processed_records']} processed records; quality score {q['quality_score']}/100; {q['missing_values']} missing mapped values; {q['duplicate_records']} duplicates; {q['excluded_records']} excluded records."),p(q['score_method']),p('Missing values remain unknown. Profit excludes incomplete rows and operating expenses. Currency is a label, not conversion. Full preprocessing evidence is available from Data Studio.')]
    story.append(PageBreak());section('Product performance')
    table(['Product','Quantity','Revenue'],[[r['name'],fmt(r['quantity']),fmt(r['revenue'])] for r in s['products'][:10]],[231,140,140])
    story.append(p('Top 10 returned groups by revenue when available, otherwise quantity; net returns can affect rankings.'))
    section('Inventory decision support')
    inv=data['inventory']
    story.append(p(f"{inv['at_risk']} at-risk products among {len(inv['rows'])} evaluated; {len(inv['excluded'])} excluded; {inv['unexamined_products']} beyond the 200-product limit."))
    if inv['rows']:table(['Product','Stock','Safety','Reorder','Risk'],[[r['product'],r['stock'],r['safety_stock'],r['reorder_quantity'],r['risk']] for r in inv['rows'][:10]],[130,70,70,90,151])
    story += [p(inv['methodology']),p('Report assumptions: 95% service level, observed lead time or 7-day fallback, 14-day review period. Recommendations are estimates, not purchase orders.')]
    f=data['forecast']
    if f:
        story.append(PageBreak());section('Selected product forecast')
        story += [p(f"Product {f['product']} | Model: {f['model']} | Forecast starts after {f['as_of']}"),p(f"Next 30 days: {fmt(f['total'])} {s['unit']}. Test MAE: {fmt(f['test_metrics']['mae'])}; RMSE: {fmt(f['test_metrics']['rmse'])}; WAPE: {fmt(f['test_metrics']['wape_percent'])}%."),p(f['methodology']),p(f['limitations'])]
        table(['Date','Forecast','Heuristic lower','Heuristic upper'],[[r['date'],fmt(r['predicted']),fmt(r['lower']),fmt(r['upper'])] for r in f['forecast'][:14]],[130,127,127,127])
        story.append(p('First 14 of 30 forecast days shown. Full daily values are available in the forecast CSV.'))
    else:story.append(p('No product forecast included. Select an eligible product in Reports to include model evidence.'))
    def footer(canvas,doc):
        canvas.setFont('Helvetica',8);canvas.setFillColor(colors.HexColor('#64748B'));canvas.drawString(42,24,'StockSense AI | Local calculated evidence');canvas.drawRightString(553,24,f'Page {doc.page}')
    doc.build(story,onFirstPage=footer,onLaterPages=footer)
    return stream.getvalue()
