"""Presentación reproducible de tablas e índices, sin alterar las fuentes."""
import csv
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt

ROOT=Path(__file__).resolve().parents[3]

def csv_rows(name):
    with (ROOT/'reports/metrics'/name).open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))

def format_number(value, places):
    n=Decimal(str(value)).quantize(Decimal(1).scaleb(-places),rounding=ROUND_HALF_UP)
    return f'{n:,.{places}f}'.replace(',', '\u0001').replace('.', ',').replace('\u0001', '.')

def apply_presentation(doc):
    assert len(doc.tables)==23 and len(doc.inline_shapes)==32
    t=doc.tables
    for index,file,key in [(0,'07_ranking_sucursales_train.csv','store_nbr'),(1,'08_ranking_familias_train.csv','family')]:
        source={r[key]:r for r in csv_rows(file)}
        for row in t[index].rows[1:]:
            data=source[row.cells[0].text.strip()]
            row.cells[1].text=format_number(data['sales'],2)
            row.cells[2].text=format_number(data['Participacion %'],2)
    names={'03_random_forest_b':'Random Forest B','02_random_forest_a':'Random Forest A',
           '07_lightgbm_b':'LightGBM B','06_lightgbm_a':'LightGBM A',
           '04_xgboost_a':'XGBoost A','05_xgboost_b':'XGBoost B'}
    comparison={names[r['Run Name']]:r for r in csv_rows('25_comparacion_modelos.csv')}
    baseline=next(r for r in csv_rows('28_evaluacion_final.csv') if r['Modelo']=='Baseline Lag 7' and r['Dataset']=='Validacion')
    for row in t[4].rows[1:]:
        name=row.cells[0].text.strip()
        data=baseline if name=='Baseline Lag 7' else comparison[name]
        keys=['wape','mae','rmse','r2'] if name=='Baseline Lag 7' else ['WAPE Valid','MAE Valid','RMSE Valid','R2 Valid']
        for cell,key in zip(row.cells[1:],keys): cell.text=format_number(data[key],4)
    actual={r['Periodo']:r for r in csv_rows('56_comparacion_desempeno_predictivo.csv')}
    for row in t[5].rows[1:]:
        data=actual[row.cells[0].text.strip()]
        for cell,key in zip(row.cells[1:],['WAPE','MAE','RMSE','R2','Sesgo_Pct']): cell.text=format_number(data[key],4)
    families={r['Familia']:r for r in csv_rows('29_evaluacion_familias.csv')}
    for row in t[6].rows[1:]:
        data=families[row.cells[0].text.strip()]
        for cell,key,places in zip(row.cells[1:],['Registros','wape','mae','r2'],[0,4,4,4]): cell.text=format_number(data[key],places)
    for row in t[7].rows[1:]:
        data=comparison[row.cells[0].text.strip()]
        for cell,key,places in zip(row.cells[1:],['WAPE Valid','MAE Valid','RMSE Valid','R2 Valid','Tiempo Train (s)'],[4,4,4,4,2]): cell.text=format_number(data[key],places)
    tech={names[r['Modelo']]:r for r in csv_rows('26_evaluacion_tecnica.csv') if r['Modelo'] in names}
    for row in t[8].rows[1:]:
        data=tech[row.cells[0].text.strip()]
        for cell,key,places in zip(row.cells[1:],['WAPE Valid','Tiempo Train (s)','Tiempo Predict (s)','Tamaño modelo (MiB)'],[4,2,4,2]): cell.text=format_number(data[key],places)
    pods={r['pod_name'].rsplit('-',1)[-1]:r for r in csv_rows('36_balanceo_carga_pods.csv')}
    for row in t[13].rows[1:]:
        data=pods[row.cells[0].text.strip().split()[-1]]
        for cell,key,places in zip(row.cells[1:],['Solicitudes','Latencia_Promedio_ms','Latencia_Maxima_ms'],[0,2,2]): cell.text=format_number(data[key],places)
    drift={r['Variable']:r for r in csv_rows('51_comparacion_drift_estacional.csv')}
    for row in t[16].rows[1:]:
        data=drift[row.cells[0].text.strip()]
        row.cells[2].text=format_number(data['PSI_General'],6)
        row.cells[3].text=format_number(data['PSI_Estacional'],6)
    for p in doc.paragraphs:
        if p.text.strip()=='Actualizar campo en Word (Ctrl+A, F9).':
            for run in p.runs: run.text=''
        if p._p.xpath('.//w:drawing'):
            p.paragraph_format.keep_with_next=True
    for table in t:
        header=table.rows[0]._tr.get_or_add_trPr()
        if header.find(qn('w:tblHeader')) is None: header.append(OxmlElement('w:tblHeader'))
        small=len(table.rows)<=11 and len(table.columns)<=6
        for idx,row in enumerate(table.rows):
            trpr=row._tr.get_or_add_trPr()
            if trpr.find(qn('w:cantSplit')) is None: trpr.append(OxmlElement('w:cantSplit'))
            for cell in row.cells:
                if idx>0 and cell.text.strip() and all(ch in '0123456789.,−-% ' for ch in cell.text.strip()):
                    tcpr=cell._tc.get_or_add_tcPr()
                    if tcpr.find(qn('w:noWrap')) is None: tcpr.append(OxmlElement('w:noWrap'))
                for p in cell.paragraphs:
                    p.paragraph_format.keep_with_next=bool(small and idx<len(table.rows)-1)
                    for run in p.runs: run.font.size=Pt(8 if len(table.columns)<6 else 7.5)
    return doc
