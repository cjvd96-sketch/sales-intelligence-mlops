"""Evidencias reales, lectura de servicios locales; no altera servicios ni datos."""
import sys,json,time,hashlib,datetime,urllib.request,traceback,re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; CAP=ROOT/'capturas'; RES=ROOT/'resultados'; CAP.mkdir(exist_ok=True); RES.mkdir(exist_ok=True)
sys.path.insert(0,str(Path(__file__).resolve().parent/'playwright_env'))
from playwright.sync_api import sync_playwright
URLS={'streamlit':'http://127.0.0.1:8501','mlflow':'http://127.0.0.1:5000','swagger':'http://127.0.0.1:30080/docs'}
PAGES=[('01','Resumen ejecutivo','resumen_ejecutivo'),('02','Análisis de ventas','analisis_ventas'),('03','Predicción de ventas','prediccion_ventas'),('04','Data Drift','data_drift'),('05','Concept Drift','concept_drift'),('06','Alertas comerciales','alertas_comerciales'),('07','Infraestructura','infraestructura_mlops')]
items=[]; errors=[]; service={}
for k,u in URLS.items():
 try:
  with urllib.request.urlopen(u,timeout=5) as response: service[k]={'url':u,'status':response.status}
 except Exception as e: service[k]={'url':u,'error':str(e)}
def snap(page,name,module,part,info=''):
 path=CAP/name
 if path.exists(): raise FileExistsError(f'No se sobrescribe {path}')
 masks = [page.get_by_text('esteb', exact=True), page.get_by_text(re.compile(r'c:\\users\\', re.I))] if module.startswith('MLflow') else []
 page.screenshot(path=str(path),full_page=False,animations='disabled',timeout=30000,mask=masks,mask_color='#d0d5dd')
 items.append({'archivo':str(path.relative_to(ROOT)).replace('\\','/'),'modulo':module,'seccion':part,'url':page.url,'capturada':datetime.datetime.now(datetime.timezone.utc).isoformat(),'resolucion':'1920x1080','sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'observacion':info})
 print('CAPTURA',name,flush=True)
def scrolltarget(page):
 return page.evaluate('''() => { const e=document.querySelector('[data-testid="stMain"]'); if(!e)return null; const a=[e,...e.querySelectorAll('*')].filter(x=>x.scrollHeight>x.clientHeight+150 && x.clientHeight>300); a.sort((x,y)=>(y.scrollHeight-y.clientHeight)-(x.scrollHeight-x.clientHeight)); let x=a[0]||document.scrollingElement; x.dataset.captureScroll='yes'; return {height:x.scrollHeight,client:x.clientHeight,tag:x.tagName}; }''')
def scroll(page,pos):
 return page.evaluate('''(pos) => {const x=document.querySelector('[data-capture-scroll="yes"]')||document.scrollingElement;x.scrollTop=pos;return {top:x.scrollTop,height:x.scrollHeight,client:x.clientHeight}}''',pos)
with sync_playwright() as p:
 browser=p.chromium.launch(executable_path=r'C:\Program Files (x86)\Google\Chrome\Application\chrome.exe',headless=True,timeout=40000,args=['--disable-gpu'])
 page=browser.new_page(viewport={'width':1920,'height':1080},device_scale_factor=1,locale='es-ES')
 try:
  page.goto(URLS['streamlit'],wait_until='domcontentloaded',timeout=30000); page.get_by_role('button',name='Resumen ejecutivo').wait_for(timeout=60000); page.wait_for_timeout(4000)
  for num,label,slug in PAGES:
   try:
    page.get_by_role('button',name=label).click(timeout=15000); page.wait_for_timeout(3500)
    page.get_by_text(label,exact=True).first.wait_for(timeout=20000)
    target=scrolltarget(page); pos=0; prev=-1; part=1
    while part<=12:
     state=scroll(page,pos); page.wait_for_timeout(1400)
     actual=state['top']
     if actual==prev: break
     snap(page,f'{num}_{slug}_{part:02d}.png',label,part,f'desplazamiento {actual}px; alto {state["height"]}px')
     prev=actual
     if actual+state['client']>=state['height']-5: break
     pos=actual+750; part+=1
    print('PAGINA',label,'scroll',target,'capturas',part,flush=True)
   except Exception as e: errors.append({'modulo':label,'error':str(e)}); print('ERROR',label,str(e),flush=True)
 except Exception as e: errors.append({'modulo':'Streamlit','error':str(e)}); print('ERROR STREAMLIT',str(e),flush=True)
 extras=[('08_mlflow_experimentos.png','MLflow experimentos','http://127.0.0.1:5000/#/experiments/1'),('09_mlflow_registro.png','MLflow registro','http://127.0.0.1:5000/#/models'),('10_mlflow_champion_v2.png','MLflow Champion V2','http://127.0.0.1:5000/#/models/sales_forecast_model/versions/2'),('11_mlflow_training_run.png','MLflow entrenamiento','http://127.0.0.1:5000/#/experiments/1/runs/00016d1f1da7435a89744852b998a031'),('12_swagger_api.png','Swagger API','http://127.0.0.1:30080/docs')]
 for filename,label,url in extras:
  try:
   page.goto(url,wait_until='domcontentloaded',timeout=30000); page.wait_for_timeout(6000)
   content=page.locator('body').inner_text(timeout=15000)
   print('EXTRA',label,'URL',page.url,'TEXT',content[:800].replace('\n',' | '),flush=True)
   if len(content.strip())<80 or 'Page Not Found' in content: raise ValueError('Página sin contenido verificable')
   snap(page,filename,label,1,content[:180].replace('\n',' '))
  except Exception as e: errors.append({'modulo':label,'error':str(e)}); print('ERROR EXTRA',label,str(e),flush=True)
 browser.close()
result={'fecha_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'herramienta':'Playwright 1.56.0 + Google Chrome headless','servicios':service,'capturas':items,'errores':errors,'limite_secciones_por_modulo':12}
(RES/'inventario_capturas.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print('RESULTADO',len(items),'capturas;',len(errors),'errores',flush=True)

