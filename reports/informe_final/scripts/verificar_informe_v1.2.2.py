"""Control estructural documental; no ejecuta pruebas del sistema."""
import hashlib
import json
import re
import runpy
import zipfile
from pathlib import Path
from docx import Document

root=Path(__file__).resolve().parents[3]
base=root/'reports/informe_final/documentos/Informe_Cientifico_Final_v1.2.1.docx'
target=root/'reports/informe_final/documentos/Informe_Cientifico_Final_v1.2.2.docx'
out=root/'reports/informe_final/resultados/validacion_informe_v1.2.2.json'
sha=lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
d=Document(target)
backup=root/'backups/informe_v1.2.2_presentacion_20261208/Informe_Cientifico_Final_v1.2.2_antes.docx'
previous=Document(backup) if backup.exists() else None
with zipfile.ZipFile(target) as z:
    bad=z.testzip(); xml=z.read('word/document.xml').decode('utf8'); app=z.read('docProps/app.xml').decode('utf8')
captions={}
for label in ('Figura','Tabla'):
    captions[label]=[int(m.group(1)) for p in d.paragraphs if p.style.name=='Caption' and (m:=re.match(label+r' (\d+)\.',p.text))]
paragraphs=d.paragraphs
start=next(i for i,p in enumerate(paragraphs) if p.style.name=='Heading 1' and p.text=='Referencias bibliográficas')
end=next(i for i,p in enumerate(paragraphs) if i>start and p.style.name=='Heading 1' and p.text=='Glosario')
refs=[p.text for p in paragraphs[start+1:end] if p.text.strip()]
text='\n'.join(p.text for p in paragraphs)
formatted_again=Document(target)
runpy.run_path(str(root/'reports/informe_final/scripts/formato_presentacion_v1.2.2.py'))['apply_presentation'](formatted_again)
matrix=lambda doc:[[[c.text for c in row.cells] for row in t.rows] for t in doc.tables]
result={
 'integridad_paquete':bad is None,
 'sha256_v1_2_1':sha(base),
 'v1_2_1_hash_esperado':sha(base)=='c805c700afed7ea1d61884bb8d4c8f76b50bbac237edaa9cc58a1563dff09d76',
 'sha256_v1_2_2':sha(target),
 'tablas':len(d.tables),'figuras':len(d.inline_shapes),'referencias':len(refs),
 'numeracion_tablas_consecutiva':captions['Tabla']==list(range(1,24)),
 'numeracion_figuras_consecutiva':captions['Figura']==list(range(1,33)),
 'campos_indices_toc':len(re.findall(r'TOC \\',xml)),
 'indices_con_resultados_en_cache':any(p.style.name.startswith('TOC') or p.style.name.startswith('toc') for p in paragraphs),
 'paginas_propiedad_word_no_verificada_visualmente':int(re.search(r'<Pages>(\d+)</Pages>',app).group(1)),
 'etiqueta_version_1_2_2':'Informe 1.2.2' in text,
 'wape_test_historico_conservado':'10,4767 %' in text,
 'alertas_historicas_conservadas':'19 alertas' in text,
 'nuevas_pruebas_distintas_ejecuciones':'65 aprobaciones acumuladas en distintas ejecuciones' in text,
 'pod_inferencia':'sales-intelligence-api-8fb77b844-rr824' in text,
 'referencia_psi':any('Yurdakul' in r and 'Naranjo' in r for r in refs),
 'caracter_reemplazo_ausente':'\ufffd' not in xml,
 'instruccion_actualizar_no_visible':'Actualizar campo en Word (Ctrl+A, F9).' not in text,
 'contenido_fuera_tablas_preservado':previous is not None and len(previous.paragraphs)==len(d.paragraphs) and all(a.text==b.text or (a.text.strip()=='Actualizar campo en Word (Ctrl+A, F9).' and b.text=='') for a,b in zip(previous.paragraphs,d.paragraphs)),
 'formato_coincide_fuentes_y_decimales':matrix(d)==matrix(formatted_again),
 'encabezados_repetibles_23':all(bool(t.rows[0]._tr.xpath('./w:trPr/w:tblHeader')) for t in d.tables),
 'filas_no_divisibles':all(bool(r._tr.xpath('./w:trPr/w:cantSplit')) for t in d.tables for r in t.rows),
 'respaldo_sha256':sha(backup) if backup.exists() else None,
 'render_pdf_realizado':False,
 'revision_visual_paginas':False,
 'exportacion_word':'Bloqueada; la instancia de Word se cerró tras guardar el documento. La paginación y los índices guardados requieren revisión manual.',
 'archivo_temporal_word':'~$forme_Cientifico_Final_v1.2.2.docx: no se pudo eliminar por permisos.'}
out.write_text(json.dumps(result,indent=2,ensure_ascii=False),encoding='utf8')
manifest=root/'reports/informe_final/resultados/fuentes_informe_v1.2.2.json'
m=json.loads(manifest.read_text(encoding='utf8'));m['docx_sha256_presentacion_final']=sha(target);m['nota']='El hash inicial corresponde al generador; Word guardó campos y posteriormente se ajustó la presentación sin Word.'
for name in ['07_ranking_sucursales_train.csv','08_ranking_familias_train.csv','25_comparacion_modelos.csv','26_evaluacion_tecnica.csv','28_evaluacion_final.csv','29_evaluacion_familias.csv','36_balanceo_carga_pods.csv','51_comparacion_drift_estacional.csv','56_comparacion_desempeno_predictivo.csv']:
    p=root/'reports/metrics'/name
    m['sources'][str(p.relative_to(root)).replace('\\','/')]=sha(p)
fmt=root/'reports/informe_final/scripts/formato_presentacion_v1.2.2.py'
m['sources'][str(fmt.relative_to(root)).replace('\\','/')]=sha(fmt)
manifest.write_text(json.dumps(m,indent=2,ensure_ascii=False),encoding='utf8')
print(json.dumps(result,indent=2,ensure_ascii=False))
