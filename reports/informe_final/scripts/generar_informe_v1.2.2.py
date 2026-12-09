"""Consolida evidencias en una copia de v1.2.1 sin ejecutar validaciones técnicas."""
import csv
import hashlib
import json
import runpy
from pathlib import Path
import xml.etree.ElementTree as ET
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
BASE = ROOT / 'reports/informe_final/documentos/Informe_Cientifico_Final_v1.2.1.docx'
DEST = ROOT / 'reports/informe_final/documentos/Informe_Cientifico_Final_v1.2.2.docx'
EV = ROOT / 'reports/correcciones_academicas/20261208_academica_02'
UI = ROOT / 'reports/correcciones_academicas/inferencia_streamlit_kubernetes'
TEST = ROOT / 'reports/correcciones_academicas/20261208_academica_01/pruebas.xml'
HIST = ROOT / 'reports/metrics/75_pruebas_integrales.xml'

def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def rows(p):
    with p.open(encoding='utf-8-sig',newline='') as f: return list(csv.DictReader(f))
def pct(x): return f'{x:,.4f}'.replace(',','X').replace('.',',').replace('X','.')

def main():
    if DEST.exists(): raise FileExistsError(DEST)
    original_hash=sha(BASE)
    summary=json.loads((EV/'resumen.json').read_text(encoding='utf8'))
    control=rows(EV/'data_drift_control.csv'); changed=rows(EV/'data_drift_inyectado.csv')
    diario=rows(EV/'concept_drift_temporal.csv')
    test=ET.parse(TEST).getroot().find('testsuite'); hist=ET.parse(HIST).getroot().find('testsuite')
    assert len(control)==len(changed)==42 and int(test.get('tests'))==11 and int(test.get('failures'))==0 and int(test.get('errors'))==0
    assert int(hist.get('tests'))==54 and int(hist.get('failures'))==0 and int(hist.get('errors'))==0
    assert summary['sample_a']==summary['sample_b']==42870 and summary['max_critical_streak']==30
    assert summary['first_persistence'].startswith('2017-07-19')
    assert abs(float(next(x['WAPE_Movil_7D'] for x in diario if x['date']=='2017-07-19'))-16.5049)<.0001
    info=json.loads((UI/'model_info_nodeport.json').read_text(encoding='utf-8-sig'))
    assert info['version']=='2' and info['alias']=='champion' and info['run_id']=='00016d1f1da7435a89744852b998a031'
    assert 'POST /predict HTTP/1.1" 200' in (UI/'log_pod.txt').read_text(encoding='utf-8-sig')
    assert '7.258,11' in (UI/'interfaz_texto.txt').read_text(encoding='utf8')
    doc=Document(BASE)
    def heading(text): return next(p for p in doc.paragraphs if p.text.strip()==text)
    def before(anchor,text,style=None):
        p=doc.add_paragraph(text,style=style); anchor._p.addprevious(p._p); return p
    def section(anchor,title,paragraphs):
        before(anchor,title,'Heading 2')
        for t in paragraphs: before(anchor,t)
    def caption(anchor,kind,num,text):
        p=doc.add_paragraph(style='Caption'); p.paragraph_format.keep_with_next=True
        p.add_run(kind+' '); fld=OxmlElement('w:fldSimple'); fld.set(qn('w:instr'),f'SEQ {kind} \\* ARABIC')
        r=OxmlElement('w:r'); t=OxmlElement('w:t'); t.text=str(num); r.append(t); fld.append(r); p._p.append(fld); p.add_run('. '+text)
        anchor._p.addprevious(p._p)
    def table(anchor,num,title,headers,data,source):
        caption(anchor,'Tabla',num,title)
        t=doc.add_table(rows=1,cols=len(headers)); t.style='Light Shading Accent 1'; t.autofit=True
        for c,v in zip(t.rows[0].cells,headers): c.text=str(v)
        t.rows[0]._tr.get_or_add_trPr().append(OxmlElement('w:tblHeader'))
        for row in data:
            cells=t.add_row().cells
            for c,v in zip(cells,row): c.text=str(v)
        for row in t.rows:
            row._tr.get_or_add_trPr().append(OxmlElement('w:cantSplit'))
            for c in row.cells:
                for p in c.paragraphs:
                    for r in p.runs: r.font.size=Pt(8)
        anchor._p.addprevious(t._tbl)
        before(anchor,'Fuente: '+source,'Caption')
    def figure(anchor,num,path,title):
        with Image.open(path) as im: w,h=im.size
        width=15.0 if w>=h else min(15.0,18.0*w/h)
        p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.keep_with_next=True; p.add_run().add_picture(str(path),width=Cm(width)); anchor._p.addprevious(p._p)
        caption(anchor,'Figura',num,title+' Fuente: '+str(path.relative_to(ROOT)).replace('\\','/')+'.')
    for p in doc.paragraphs:
        if p.style.name=='Subtitle' and 'Informe 1.2.1' in p.text:
            for run in p.runs: run.text=run.text.replace('Informe 1.2.1','Informe 1.2.2')
    for sec in doc.sections:
        for p in sec.footer.paragraphs:
            for run in p.runs: run.text=run.text.replace('documental 1.2.1','documental 1.2.2')
    a=heading('Abstract')
    before(a,'La validación académica complementaria obtuvo un control disjunto normal en 42 predictores por PSI, detectó la intervención promocional y mostró deterioro sostenido en una simulación sintética de lotes. Se verificó además una predicción real desde Streamlit al Service Kubernetes. Estos resultados no reemplazan las métricas históricas ni prueban impacto empresarial.')
    a=heading('12. Motor de alertas y reentrenamiento')
    section(a,'Control disjunto y simulación de Data Drift',[
        'El control de identidad anterior comparó monitoring_df consigo mismo y no evaluó variación muestral. La validación complementaria dividió las 85.740 observaciones de entrenamiento en dos muestras disjuntas de 42.870 con semilla 42 y estratos de año, mes, día de semana, sucursal y familia. La unión conserva las observaciones y las claves no se solapan; 180 de 19.920 estratos aparecen en una sola muestra y la diferencia máxima por estrato es una observación. La separación no implica independencia estadística temporal.',
        'El control registró 42 predictores normales por PSI. La intervención ceil(onpromotion × 3) sobre una copia alteró 22.207 registros: promociones pasó de PSI 0,002941 a 1,048756, crítico desde 0,25; otros 41 predictores quedaron normales. La tabla 21 y la figura 30 presentan resultados. En indicadores secundarios, 11 de 22 KS y 4 de 20 chi-cuadrado evaluables tuvieron p < 0,05 sin corrección por comparaciones múltiples; el verde de PSI no implica ausencia de diferencias ni independencia de observaciones.',
        'Los cortes PSI 0,10 y 0,25 son convenciones de cribado usadas en riesgo crediticio, no leyes universales ni calibraciones específicas del proyecto (Yurdakul y Naranjo, 2020). Los incrementos relativos de WAPE de 10 % y 25 %, los cambios de nulos de 5 y 10 puntos porcentuales, la ventana de siete días y la persistencia de tres días son decisiones operativas que requieren calibración futura en periodos representativos.'])
    section(a,'Simulación temporal de Concept Drift y retraso de etiquetas',[
        'Con las predicciones históricas conservadas se multiplicó únicamente el objetivo de ventas por 1,00 entre el 1 y el 14 de julio de 2017, 0,85 entre el 15 y el 29 de julio, y 0,70 entre el 30 de julio y el 15 de agosto; las predicciones y claves se preservaron y los errores se recalcularon. Los WAPE agregados fueron 6,8116 %, 17,8221 % y 50,9356 %. Se trata de una intervención sintética sobre la relación entrada–objetivo, no de sucesos reales. Véanse tabla 22 y figura 31.',
        'El WAPE móvil suma errores absolutos y ventas en siete días. Los seis primeros días no son evaluables por ventana incompleta. El 19 de julio se cumplieron por primera vez tres días críticos consecutivos, con WAPE móvil de 16,5049 %; la racha máxima fue de 30 días. La referencia fue 10,4767 %. La simulación no sustituye la ejecución histórica corregida de 19 alertas y decisión INTENSIFICAR MONITOREO.',
        'Las ventas reales pueden llegar después de la predicción. Mientras falten etiquetas no es posible calcular WAPE, MAE, RMSE ni sesgo supervisado; pueden revisarse calidad de entrada, Data Drift y distribución de predicciones, que son señales indirectas y no confirman por sí solas Concept Drift. Como estrategia futura se propone registrar identificadores de predicción, fecha de emisión y objetivo, sucursal, familia, versión y run; conciliar después con ventas reales, medir cobertura por periodo y segmento, distinguir etiquetas pendientes, tardías, incompletas o corregidas y recalcular métricas tras correcciones. Con etiquetas suficientes y validadas se aplica la política existente. El sistema observado no demuestra un servicio productivo de almacenamiento o conciliación.'])
    a=heading('13. Plataforma de inteligencia comercial')
    section(a,'Validación complementaria de la política',[
        'En pruebas aisladas, un estado global crítico con racha cero y un estado global normal con tres días críticos producen EVALUAR REENTRENAMIENTO; si existe un problema de calidad prevalece VALIDAR DATOS y, en estado normal sin alertas, MANTENER MODELO. En todos los casos Reentrenar es falso: la recomendación solicita evaluación, no ejecuta entrenamiento. En las decisiones diarias simuladas se fijaron a cero problemas de calidad y alertas comerciales para aislar la política.'])
    a=heading('14. Pruebas y validación')
    section(a,'Predicción real de interfaz a Kubernetes',[
        'El 8 de diciembre de 2026 a las 21:36, hora de Bolivia, Streamlit estaba activo y el Deployment tenía tres réplicas disponibles; sales-intelligence-service exponía NodePort 30080. La variable API_URL no aparecía en el bloque de entorno del proceso Streamlit, por lo que, según la inicialización del cliente, se usó http://127.0.0.1:30080. La interacción se ejecutó en la interfaz para el 15 de agosto de 2017, sucursal 3 y Bebidas.',
        'La interfaz mostró 7.258,11 de venta predicha, 6.915,00 real histórica, desviación 4,96 %, latencia 781,8 ms y el pod sales-intelligence-api-8fb77b844-rr824. El log de ese pod registró POST /predict 200 OK a las 01:36:12 UTC, entre el clic y la visualización. La figura 32 muestra el resultado. No se capturó el tráfico interno ni hay identificador único de solicitud; la identificación se apoya en el pod devuelto a la interfaz y la coincidencia temporal.',
        'La consulta independiente /model-info identificó sales_forecast_model, versión 2, alias champion y run 00016d1f1da7435a89744852b998a031. Dicha consulta confirma la identidad del servicio y no es la respuesta de la predicción capturada.'])
    a=heading('15. Reproducibilidad y versionamiento')
    section(a,'Validaciones y evidencias académicas complementarias',[
        'El XML histórico integral registra 15 pruebas API y 39 de monitoreo aprobadas. Las 11 pruebas académicas adicionales se ejecutaron separadamente: 65 aprobaciones acumuladas en distintas ejecuciones, no una suite conjunta de 65. El XML procede de la ejecución académica 01 y se copió sin cambios a la carpeta 02; no son dos pruebas independientes. Se registraron 14 advertencias de obsolescencia de dependencias gráficas, sin fallos. Las pruebas verifican partición, 42 predictores, intervención, conservación, métricas, persistencia y política.',
        'La siguiente documentación conserva por separado las simulaciones de drift y los resultados reales. Las gráficas proceden de la ejecución académica 02 y la captura de una sesión real. Los archivos de composición, CSV, pruebas y decisiones permiten contrastar los resultados.'])
    table(a,21,'Resultados de Data Drift por PSI',['Escenario','Normal','Advertencia','Crítico'],[['Control disjunto','42','0','0'],['Deriva artificial','41','0','1']],'reports/correcciones_academicas/20261208_academica_02/data_drift_control.csv y data_drift_inyectado.csv')
    table(a,22,'Concept Drift simulado por fase',['Fase','Factor de ventas','WAPE agregado'],[['Control','1,00','6,8116 %'],['Moderado','0,85','17,8221 %'],['Severo','0,70','50,9356 %']],'reports/correcciones_academicas/20261208_academica_02/resumen.json')
    table(a,23,'Matriz resumida de cumplimiento académico',['Alcance','Evidencia y condición'],[['Modelo y MLflow','Obligatorio: model_manifest.json; reports/metrics/25_comparacion_modelos.csv y 27_model_registry.csv'],['Docker y Kubernetes','Obligatorio: Dockerfile; docs/evidencias/kubernetes_load_balancing.json, kubernetes_self_healing.json y kubernetes_scaling.json'],['Data y Concept Drift','Obligatorio: reports/correcciones_academicas/20261208_academica_02/'],['API e interfaz','Puntos adicionales: reports/correcciones_academicas/inferencia_streamlit_kubernetes/'],['Limitaciones','Muestras temporalmente dependientes, etiquetas tardías y simulación retrospectiva'],['Mejoras no obligatorias','Digest de imagen y bloqueo transitivo; calibración futura de umbrales']],'Evidencias del repositorio y adenda académica; no representa una calificación docente.')
    figure(a,30,EV/'psi_comparativo.png','PSI: control disjunto e intervención sintética.')
    figure(a,31,EV/'concept_drift_temporal.png','Desempeño temporal bajo Concept Drift sintético.')
    figure(a,32,UI/'prediccion_trazabilidad.png','Predicción real en Streamlit y trazabilidad del pod.')
    a=heading('16. Discusión de resultados')
    section(a,'Reproducibilidad de la imagen',[
        'El proyecto contiene Dockerfile propio, dependencias directas fijadas con MLflow 3.5.1 y arranque automático de Uvicorn. La inferencia se observó en contenedores Kubernetes y existe evidencia histórica de la API en Docker. Fijar el digest de la imagen base y bloquear todas las dependencias transitivas mejoraría la reproducción estricta; no son requisitos expresos adicionales del docente.'])
    a=heading('Referencias bibliográficas')
    before(a,'Las validaciones complementarias fortalecen la evidencia académica del control de deriva, de la persistencia simulada y del consumo de la API desde Streamlit. Sus límites incluyen dependencia temporal, ausencia de identificador único de solicitud y falta de calibración prospectiva de umbrales. No alteran el WAPE 10,4767 % del Champion en test ni la decisión histórica de intensificar monitoreo.')
    a=heading('Glosario')
    before(a,'Yurdakul, B., & Naranjo, J. (2020). Statistical properties of the population stability index. Journal of Risk Model Validation, 14(4), 89–100. https://www.risk.net/journal-of-risk-model-validation/7725371/statistical-properties-of-the-population-stability-index')
    a=heading('Declaración de uso de inteligencia artificial generativa')
    before(a,'La versión documental 1.2.2 incorpora la auditoría, el plan, la implementación de validaciones complementarias y la consolidación mediante Codex. Los resultados provienen de los CSV, XML, JSON y capturas identificados; se conservan los prompts y resultados disponibles sin reconstruir conversaciones no registradas.')
    settings=doc.settings.element; upd=settings.find(qn('w:updateFields'))
    if upd is None: upd=OxmlElement('w:updateFields'); settings.append(upd)
    upd.set(qn('w:val'),'true')
    doc.core_properties.version='1.2.2'
    apply_presentation=runpy.run_path(str(ROOT/'reports/informe_final/scripts/formato_presentacion_v1.2.2.py'))['apply_presentation']
    apply_presentation(doc)
    doc.save(DEST)
    assert sha(BASE)==original_hash
    sources=[BASE,EV/'resumen.json',EV/'data_drift_control.csv',EV/'data_drift_inyectado.csv',EV/'concept_drift_temporal.csv',EV/'psi_comparativo.png',EV/'concept_drift_temporal.png',UI/'prediccion_trazabilidad.png',UI/'log_pod.txt',UI/'model_info_nodeport.json',UI/'captura.json',TEST,HIST,ROOT/'reports/informe_final/documentos/Adenda_academica_v1.2.1.md',ROOT/'scripts/validar_drift_academico.py',ROOT/'tests/test_drift_academico.py']
    sources.extend(ROOT/'reports/metrics'/name for name in ['07_ranking_sucursales_train.csv','08_ranking_familias_train.csv','25_comparacion_modelos.csv','26_evaluacion_tecnica.csv','28_evaluacion_final.csv','29_evaluacion_familias.csv','36_balanceo_carga_pods.csv','51_comparacion_drift_estacional.csv','56_comparacion_desempeno_predictivo.csv'])
    output={'base_sha256':original_hash,'docx_sha256':sha(DEST),'sources':{str(p.relative_to(ROOT)).replace('\\','/'):sha(p) for p in sources}}
    (ROOT/'reports/informe_final/resultados/fuentes_informe_v1.2.2.json').write_text(json.dumps(output,ensure_ascii=False,indent=2),encoding='utf8')
    print(json.dumps(output,ensure_ascii=False,indent=2))

if __name__=='__main__': main()
