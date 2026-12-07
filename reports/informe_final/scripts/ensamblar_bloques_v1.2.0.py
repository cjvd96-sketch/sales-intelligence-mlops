from pathlib import Path
P=Path(__file__).resolve(); O=P.parents[1]; original=(O/'scripts/generar_informe_v1.1.0.py').read_text(encoding='utf-8-sig')
a=original.index('# Ampliación v1.1.0:'); z=original.index("h('Referencias bibliográficas');",a); ex=original[a:z]; base=original[:a]+original[z:]
markers=["sub('1–3.","sub('4.","sub('5.","sub('6.","sub('7–10.","sub('11–12.","sub('13.","sub('14–17.","sub('Diagramas conceptuales"]
pos=[ex.index(x) for x in markers]+[len(ex)]
chunks=[ex[pos[i]:pos[i+1]] for i in range(len(markers))]
# Helpers must exist before the EDA chunk.
helper=chunks[1][chunks[1].index('def compact'):chunks[1].index("csvtable('Sucursales")]
chunks[1]=chunks[1].replace(helper,'')
chunks[5]='\n'.join(line for line in chunks[5].splitlines() if not line.startswith("fig('24_evolucion_wape_monitoreo.png'"))+'\n'
# Separate technical content for the relevant original chapters.
def split_at(text,needle):
 i=text.index(needle);return text[:i],text[i:]
govern,rest=split_at(chunks[4],"table('Endpoints de FastAPI'")
api,rest=split_at(rest,"table('Configuración Docker y Kubernetes'")
infra,perf=split_at(rest,"csvtable('Solicitudes históricas por réplica'")
monitor,alerts=split_at(chunks[5],"csvtable('Alertas integradas por origen")
# The program that originally made nine diagrams is replaced by a reusable figure helper.
diagram_helper='''\ndef insertar_diagrama(nombre,titulo,explicacion):\n path=OUT/'diagramas'/(nombre+'.png')\n D.add_picture(str(path),width=Cm(15.1));D.paragraphs[-1].alignment=1\n n=len(figs)+1;figs.append('Diagrama '+titulo)\n D.add_paragraph(f'Figura {n}. {titulo}. Fuente: elaboración conceptual a partir del proyecto.',style='Caption')\n para(explicacion);sources[f'figura_{n}']=[str(path.relative_to(BASE))]\n\n'''
diags={3:[('01_arquitectura','Arquitectura integral'),('02_ciclo','Ciclo de vida')],5:[('03_entrenamiento','Pipeline de entrenamiento')],8:[('04_inferencia','Flujo de inferencia')],9:[('05_kubernetes','Arquitectura Kubernetes')],11:[('06_monitoreo','Flujo de monitoreo')],12:[('07_alertas','Motor integrado de alertas'),('08_politica','Política de reentrenamiento')],13:[('09_streamlit','Arquitectura de Streamlit')]}
by={2:chunks[0],4:chunks[1],5:chunks[2],6:chunks[3],7:govern,8:api,9:infra,10:perf,11:monitor,12:alerts,13:chunks[6],14:chunks[7]}
# Eliminar título y numeración heredados del anexo; los subtítulos se integran bajo su capítulo.
for i,c in by.items():
 lines=c.splitlines(True)
 if lines and lines[0].startswith('sub('):lines=lines[1:]
 by[i]=''.join(lines)
# Repetición de módulos en la sección de síntesis: se conserva la documentación detallada.
start=base.index("h('13. Plataforma de inteligencia comercial'); mods=")
end=base.index("h('14. Pruebas y validación');",start)
base=base[:start]+"h('13. Plataforma de inteligencia comercial'); para('Las siete páginas integran información histórica, monitoreo, inferencia y consultas de infraestructura. Las capturas se obtuvieron mediante Playwright y Chrome en una sesión real; el inventario contiene 31 capturas de Streamlit y siete complementarias de MLflow y Swagger.')\n"+base[end:]
base=base.replace('la versión 1.0.0 de este informe','la versión 1.2.0 de este informe').replace('Versión documental 1.1.0','Versión documental 1.2.0').replace('Informe 1.1.0','Informe 1.2.0').replace('Informe_Cientifico_Final_v1.1.0.docx','Informe_Cientifico_Final_v1.2.0.docx').replace('fuentes_informe_v1.1.0.json','fuentes_informe_v1.2.0.json').replace('validacion_informe_v1.1.0.json','validacion_informe_v1.2.0.json')
base=base.replace('Ke, G., et al. (2017).','Ke, G., Meng, Q., Finley, T., Wang, T., Chen, W., Ma, W., Ye, Q., & Liu, T.-Y. (2017).')
base=base.replace("h('1. Introducción y planteamiento del problema')",helper+diagram_helper+"\nh('1. Introducción y planteamiento del problema')")
# Distribute additions immediately before the next heading; 17 chapters occur once.
for chap in range(17,0,-1):
 next_marker=("h('"+str(chap+1)+'. ') if chap<17 else "h('Referencias bibliográficas');"
 idx=base.index(next_marker)
 block=by.get(chap,'')
 for name,title in diags.get(chap,[]):block+=f"\ninsertar_diagrama({name!r},{title!r},'Representación conceptual basada en el proyecto; las relaciones no constituyen por sí mismas una medición empírica.')\n"
 extra=O/'contenido'/f'capitulo_{chap:02d}.pyfrag'
 extra.write_text(block,encoding='utf-8')
 base=base[:idx]+block+'\n'+base[idx:]
# Data tables: rows should never split and headings repeat.
base=base.replace("for row in rows:\n  for c,v in zip(t.add_row().cells,row): c.text=str(v)","for row in rows:\n  tr=t.add_row(); prop=tr._tr.get_or_add_trPr(); prop.append(OxmlElement('w:cantSplit'))\n  for c,v in zip(tr.cells,row): c.text=str(v)\n prop=t.rows[0]._tr.get_or_add_trPr();prop.append(OxmlElement('w:tblHeader'))")
base=base.replace("D.add_picture(str(p),width=Cm(15.1)); D.paragraphs[-1].alignment=WD_ALIGN_PARAGRAPH.CENTER", "D.add_picture(str(p),width=Cm(15.1)); D.paragraphs[-1].alignment=WD_ALIGN_PARAGRAPH.CENTER; D.paragraphs[-1].paragraph_format.keep_with_next=True")
base=base.replace("'capitulos':17,'tablas':len(tables),'figuras':len(figs),'diagramas':9,'capturas_streamlit':7", "'capitulos':17,'tablas':len(tables),'figuras':len(figs),'diagramas':9,'capturas_streamlit':7")
base=base.replace("'Las ampliaciones incluyen un anexo técnico; se requiere revisión humana y auditoría independiente.'", "'Se requiere revisión visual y auditoría independiente.'")
(O/'scripts/generar_informe_v1.2.0.py').write_text(base,encoding='utf-8')

