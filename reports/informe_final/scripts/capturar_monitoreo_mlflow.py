import sys,json,datetime,hashlib
from pathlib import Path
P=Path(__file__).resolve(); root=P.parents[1]; sys.path.insert(0,str(P.parent/'playwright_env'))
from playwright.sync_api import sync_playwright
ip=root/'resultados/inventario_capturas.json'; inv=json.loads(ip.read_text(encoding='utf-8'))
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=r'C:\Program Files (x86)\Google\Chrome\Application\chrome.exe',headless=True,args=['--disable-gpu'])
 page=b.new_page(viewport={'width':1920,'height':1080},locale='es-ES')
 for filename,label,url in [('13_mlflow_monitoreo_ejecuciones.png','MLflow ejecuciones monitoreo','http://127.0.0.1:5000/#/experiments/2'),('14_mlflow_monitoreo_corregido.png','MLflow ejecución monitoreo corregido','http://127.0.0.1:5000/#/experiments/2/runs/a2506930ad9643c49007c9998596c3ad')]:
  try:
   page.goto(url,wait_until='domcontentloaded',timeout=30000); page.wait_for_timeout(7000); body=page.locator('body').inner_text(); print(label,body[:900].replace('\n',' | '),flush=True)
   if ('Monitoring' not in body) and ('a2506930' not in body): raise ValueError('No se identificó la vista de monitoreo')
   path=root/'capturas'/filename
   if path.exists(): raise FileExistsError(path)
   page.screenshot(path=str(path),animations='disabled')
   inv['capturas'].append({'archivo':'capturas/'+filename,'modulo':label,'seccion':1,'url':page.url,'capturada':datetime.datetime.now(datetime.timezone.utc).isoformat(),'resolucion':'1920x1080','sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'observacion':'Evidencia complementaria de monitoreo MLflow'})
  except Exception as e: inv['errores'].append({'modulo':label,'error':str(e)});print('ERROR',str(e),flush=True)
 b.close()
ip.write_text(json.dumps(inv,ensure_ascii=False,indent=2),encoding='utf-8')
