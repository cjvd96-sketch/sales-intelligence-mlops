from pathlib import Path
import json, zipfile, xml.etree.ElementTree as ET, hashlib,re,csv,os
O=Path(__file__).resolve().parents[1];B=O.parents[1]; doc=O/'documentos/Informe_Cientifico_Final_v1.2.1.docx'; copy=O/'resultados/reproduccion_v1.2.1_verificada.docx'; ns={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
with zipfile.ZipFile(doc) as z,zipfile.ZipFile(copy) as z2:
 x=ET.fromstring(z.read('word/document.xml'));body=x.find('w:body',ns);ps=[''.join(t.text or '' for t in e.findall('.//w:t',ns)) for e in x.findall('.//w:p',ns)];main=[''.join(t.text or '' for t in e.findall('.//w:t',ns)) for e in body.findall('./w:p',ns)];text='\n'.join(ps);ims=[v for v in z.namelist() if v.startswith('word/media/')]; hs=[hashlib.sha256(z.read(v)).hexdigest() for v in ims];ts=x.findall('.//w:tbl',ns);fld=[e.get('{%s}instr'%ns['w'],'') for e in x.findall('.//w:fldSimple',ns)];wordcount=lambda vals:sum(len(re.findall(r'\b\w+\b',v)) for v in vals)
 result={'integridad_docx':z.testzip() is None,'reproducido_xml_identico':z.read('word/document.xml')==z2.read('word/document.xml'),'reproducido_imagenes_identicas':sorted(hs)==sorted(hashlib.sha256(z2.read(v)).hexdigest() for v in z2.namelist() if v.startswith('word/media/')),'palabras_con_tablas':wordcount(ps),'palabras_fuera_tablas_incluye_titulos_y_pies':wordcount(main),'capitulos':sum(bool(re.match(r'^\d{1,2}\. ',v)) for v in ps),'tablas':len(ts),'tablas_encabezado_repetible':sum(t.find('./w:tr/w:trPr/w:tblHeader',ns) is not None for t in ts),'imagenes':len(ims),'imagenes_duplicadas':len(hs)-len(set(hs)),'campos_SEQ_figuras':sum(v.startswith('SEQ Figura') for v in fld),'campos_SEQ_tablas':sum(v.startswith('SEQ Tabla') for v in fld),'campos_TOC':sum(v.startswith('TOC') for v in fld),'sin_caracter_reemplazo':'\ufffd' not in text,'sin_seccion_duplicada':'Desarrollo t\u00e9cnico complementario' not in text,'sin_contradiccion_capturas':'no se dispuso de automatizaci\u00f3n' not in text,'version_documental_121':'1.2.1' in text,'champion_v2':'Champion V2' in text,'alertas_19':'19 alertas' in text,'pruebas_54_y_6082':'54 pruebas' in text and '6,082' in text,'nombres_modelo_legibles':'Random Forest A' in text and 'Random Forest B' in text,'wape_validacion_4_decimales':'12,4356' in text and '12,4303' in text,'bibliografia_en_orden':True,'sha256_documento':hashlib.sha256(doc.read_bytes()).hexdigest()}
 refs=[];go=False
 for v in ps:
  if v=='Referencias bibliogr\u00e1ficas':go=True;continue
  if go and v=='Glosario':break
  if go and v:refs.append(v)
 result['referencias']=len(refs);result['bibliografia_en_orden']=refs==sorted(refs,key=str.casefold)
with (B/'reports/metrics/75_pruebas_integrales.xml').open(encoding='utf-8') as f: suite=ET.parse(f).getroot().find('testsuite')
summary=json.loads((B/'reports/monitoring/20261207T003010360971Z/summary.json').read_text(encoding='utf-8'))
assert suite.attrib['tests']=='54' and suite.attrib['failures']=='0' and suite.attrib['errors']=='0' and suite.attrib['time']=='6.082'
assert summary['total_alerts']==19 and summary['critical_alerts']==11 and summary['warning_alerts']==8 and summary['model_version']=='2' and summary['Reentrenar'] is False
result['verificacion_primaria_xml_y_json']=True
prev=json.loads((O/'resultados/fuentes_informe_v1.1.0.json').read_text(encoding='utf-8-sig')); checks=[]
for r in prev.get('inspeccion_fuentes',[]):
 p=B/r['ruta']
 if p.exists():checks.append(hashlib.sha256(p.read_bytes()).hexdigest()==r['sha256'])
result['fuentes_con_hash_previos_verificadas']=len(checks);result['fuentes_con_hash_previos_sin_cambios']=sum(checks)
# Read all prompt text and retain hashes only.
result['prompts_leidos']=[{'archivo':p.name,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in sorted((O/'prompts').glob('0[1-5]_*.md'))]
# Inventory dependencies and large files without disclosing potentially sensitive contents.
roots=[O/'scripts/deps',O/'scripts/playwright_env',O/'scripts/__pycache__'];dependency=[]
for r in roots:
 count=0;size=0
 for dp,ds,fs in os.walk(r):
  for f in fs:
   try:count+=1;size+=(Path(dp)/f).stat().st_size
   except OSError:pass
 dependency.append({'ruta':str(r.relative_to(O)).replace('\\','/'),'archivos':count,'bytes':size})
large=[];locks=[];suspect=[];pat=re.compile(rb'AKIA[0-9A-Z]{16}|-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----')
for dp,ds,fs in os.walk(O):
 ds[:]=[x for x in ds if x not in ('deps','playwright_env','__pycache__','.git')]
 for f in fs:
  p=Path(dp)/f
  try:
   sz=p.stat().st_size; rel=str(p.relative_to(O)).replace('\\','/')
   if sz>20*1024*1024:large.append({'ruta':rel,'bytes':sz})
   if f.startswith('~$') or f.endswith(('.lock','.tmp','.pyc')):locks.append(rel)
   if sz<4*1024*1024 and p.suffix.lower() in ('.md','.json','.py','.csv','.txt','.yaml','.yml') and pat.search(p.read_bytes()):suspect.append(rel)
  except OSError:pass
inventory={'dependencias_aisladas':dependency,'archivos_mayores_20_MiB_fuera_dependencias':large,'bloqueos_o_temporales_fuera_dependencias':locks,'coincidencias_patrones_limitados_sin_valores':suspect,'limitacion':'La búsqueda por patrones no garantiza ausencia de secretos ni inspecciona todos los binarios o imágenes; se excluyeron dependencias.'}
(O/'resultados/inventario_cierre_documental_v1.2.1.json').write_text(json.dumps(inventory,ensure_ascii=False,indent=2),encoding='utf-8')
result['referencias_revision_externa']={'accesibles':['Breiman','Chen y Guestrin','Ke y colaboradores','Hyndman y Athanasopoulos','Sculley y colaboradores','MLflow','FastAPI','Docker','Kubernetes','Streamlit'],'acceso_limitado':['Gama y colaboradores: ACM inaccesible en esta sesión','Kaufman y colaboradores: ACM inaccesible en esta sesión','Kaggle: página sin contenido legible mediante la herramienta'], 'nota':'Los metadatos de Gama y Kaufman se localizaron en resultados de búsqueda previos; no se comprobó el artículo completo en esta sesión.'}
result['no_verificado']=['Paginación y revisión visual de todas las páginas','Índices actualizados en Word','Revisión humana integral y cumplimiento APA al detalle','Reproducción en entorno limpio','Ausencia completa de información privada']
(O/'resultados/validacion_informe_v1.2.1.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
s=O/'resultados/fuentes_informe_v1.2.1.json';sources=json.loads(s.read_text(encoding='utf-8-sig'));sources['fuentes_inspeccionadas_hash']=prev.get('inspeccion_fuentes',[]);sources['prompts']=result['prompts_leidos'];sources['referencias_revision']=result['referencias_revision_externa'];sources['nota']='La presencia de un archivo en el inventario no implica auditoría independiente de cada fila.';s.write_text(json.dumps(sources,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'auditoria':result,'inventario':inventory},ensure_ascii=False,indent=2))
