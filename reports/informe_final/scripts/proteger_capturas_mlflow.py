import sys,json,datetime,hashlib,re
from pathlib import Path
P=Path(__file__).resolve(); root=P.parents[1];sys.path.insert(0,str(P.parent/'playwright_env'))
from playwright.sync_api import sync_playwright
ip=root/'resultados/inventario_capturas.json'; inv=json.loads(ip.read_text(encoding='utf-8'))
print('INICIO',flush=True)
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=r'C:\Program Files (x86)\Google\Chrome\Application\chrome.exe',headless=True,args=['--disable-gpu'])
 print('NAVEGADOR',flush=True)
 page=b.new_page(viewport={'width':1920,'height':1080},locale='es-ES')
 for name,url in [('11_mlflow_training_run.png','http://127.0.0.1:5000/#/experiments/1/runs/00016d1f1da7435a89744852b998a031'),('14_mlflow_monitoreo_corregido.png','http://127.0.0.1:5000/#/experiments/2/runs/a2506930ad9643c49007c9998596c3ad'),('13_mlflow_monitoreo_ejecuciones.png','http://127.0.0.1:5000/#/experiments/2')]:
  try:
   print('ABRIENDO',name,flush=True); page.goto(url,wait_until='domcontentloaded',timeout=30000); page.wait_for_timeout(10000)
   masks=[page.get_by_text('esteb',exact=True),page.get_by_text(re.compile(r'c:\\users\\', re.I))]
   path=root/'capturas'/name; page.screenshot(path=str(path),animations='disabled',mask=masks,mask_color='#d0d5dd')
   item=next((x for x in inv['capturas'] if x['archivo']=='capturas/'+name),None)
   if item is None:
    item={'archivo':'capturas/'+name,'modulo':'MLflow ejecuciones monitoreo','seccion':1,'resolucion':'1920x1080'};inv['capturas'].append(item)
   item.update({'url':page.url,'capturada':datetime.datetime.now(datetime.timezone.utc).isoformat(),'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'observacion':'Datos locales de usuario y ruta ocultados en la captura por privacidad.'})
   print('OK',name,flush=True)
  except Exception as e: print('ERROR',name,str(e),flush=True);inv['errores'].append({'modulo':name,'error':str(e)})
 b.close()
inv['errores']=[x for x in inv['errores'] if x.get('modulo')!='MLflow ejecuciones monitoreo' or not any(y['archivo'].endswith('13_mlflow_monitoreo_ejecuciones.png') for y in inv['capturas'])]
ip.write_text(json.dumps(inv,ensure_ascii=False,indent=2),encoding='utf-8')


