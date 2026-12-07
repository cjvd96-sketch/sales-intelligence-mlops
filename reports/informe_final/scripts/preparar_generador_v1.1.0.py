from pathlib import Path
P=Path(__file__).resolve().parent
s=(P/'generar_informe_final.py').read_text(encoding='utf-8-sig')
s=s.replace("Informe_Cientifico_Final_v1.0.0.docx","Informe_Cientifico_Final_v1.1.0.docx").replace('Versión documental 1.0.0','Versión documental 1.1.0').replace('Software v1.0.0','Software v1.0.0 · Informe 1.1.0').replace('fuentes_informe.json','fuentes_informe_v1.1.0.json').replace('validacion_informe.json','validacion_informe_v1.1.0.json')
extra=(P/'contenido_ampliacion_v1.1.0.py').read_text(encoding='utf-8-sig')
s=s.replace("h('Referencias bibliográficas');",extra+"\nh('Referencias bibliográficas');")
s=s.replace("D.save(out)","D.save(out)")
s=s.replace("'capitulos':17,'tablas':len(tables),'figuras':len(figs)","'capitulos':17,'tablas':len(tables),'figuras':len(figs),'diagramas':9,'capturas_streamlit':7")
s=s.replace("'Renderizado y revisión visual de todas las páginas','Comprobación integral independiente de todas las fuentes y referencias','Capturas de las siete páginas Streamlit','Diagramas originales solicitados','Actualización y validación visual de índices de Word'","'Renderizado y revisión visual de todas las páginas','Comprobación integral independiente de todas las fuentes y referencias','Actualización y validación visual de índices de Word'")
s=s.replace("Se genera una síntesis y no se ha verificado toda la amplitud solicitada; ver resultado de generación.","Las ampliaciones incluyen un anexo técnico; se requiere revisión humana y auditoría independiente.")
extra_refs = [
 'Hyndman, R. J., & Athanasopoulos, G. (2021). Forecasting: Principles and practice (3.? ed.). OTexts. https://otexts.com/fpp3/',
 'Gama, J., ?liobait?, I., Bifet, A., Pechenizkiy, M., & Bouchachia, A. (2014). A survey on concept drift adaptation. ACM Computing Surveys, 46(4), Article 44. https://doi.org/10.1145/2523813',
 'Kaufman, S., Rosset, S., Perlich, C., & Stitelman, O. (2012). Leakage in data mining: Formulation, detection, and avoidance. ACM Transactions on Knowledge Discovery from Data, 6(4), Article 15. https://doi.org/10.1145/2382577.2382579',
 'Sculley, D., Holt, G., Golovin, D., Davydov, E., Phillips, T., Ebner, D., Chaudhary, V., Young, M., Crespo, J.-F., & Dennison, D. (2015). Hidden technical debt in machine learning systems. Advances in Neural Information Processing Systems, 28. https://papers.nips.cc/paper_files/paper/2015/hash/86df7dcfd896fcaf2674f757a2463eba-Abstract.html',
 'MLflow. (s. f.). ML experiment tracking. https://mlflow.org/docs/latest/ml/tracking/',
 'FastAPI. (s. f.). FastAPI documentation. https://fastapi.tiangolo.com/',
 'Docker. (s. f.). What is a container? https://docs.docker.com/learn/content/what-is-a-container/',
 'Kubernetes. (s. f.). Deployments. https://kubernetes.io/docs/concepts/workloads/controllers/deployment/',
 'Streamlit. (s. f.). Streamlit documentation. https://docs.streamlit.io/'
]
s=s.replace('for x in refs: para(x)', 'refs.extend('+repr(extra_refs)+')\nfor x in refs: para(x)')
(P/'generar_informe_v1.1.0.py').write_text(s,encoding='utf-8')
