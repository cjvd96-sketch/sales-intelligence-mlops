"""Captura interacción Streamlit; no envía peticiones de inferencia independientes."""
import datetime
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'reports/correcciones_academicas/inferencia_streamlit_kubernetes'
sys.path.insert(0, str(ROOT / 'reports/informe_final/scripts/playwright_env'))
from playwright.sync_api import sync_playwright

def now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()

def main():
    global OUT
    parser = argparse.ArgumentParser()
    parser.add_argument('--output-dir', help='Directorio nuevo para la evidencia')
    args = parser.parse_args()
    if args.output_dir:
        OUT = Path(args.output_dir).resolve()
        if not OUT.is_relative_to(ROOT / 'reports/correcciones_academicas'):
            raise ValueError('La salida debe estar dentro de reports/correcciones_academicas')
    OUT.mkdir(parents=True, exist_ok=False)
    info = {'inicio_utc': now(), 'url_streamlit': 'http://127.0.0.1:8501'}
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=r'C:\Program Files (x86)\Google\Chrome\Application\chrome.exe', headless=True, args=['--disable-gpu'])
        page = browser.new_page(viewport={'width':1920,'height':1080}, locale='es-ES')
        page.goto(info['url_streamlit'], wait_until='domcontentloaded', timeout=30000)
        page.get_by_role('button',name='Predicción de ventas').click(timeout=60000)
        button = page.get_by_role('button',name='Ejecutar predicción')
        button.wait_for(timeout=60000)
        info['antes_click_utc'] = now()
        button.click(timeout=30000)
        page.get_by_text('Trazabilidad', exact=False).first.wait_for(timeout=60000)
        page.wait_for_timeout(2500)
        info['despues_resultado_utc'] = now()
        body = page.locator('body').inner_text()
        (OUT/'interfaz_texto.txt').write_text(body,encoding='utf-8')
        page.get_by_text('Trazabilidad',exact=False).first.scroll_into_view_if_needed()
        page.wait_for_timeout(500)
        page.screenshot(path=str(OUT/'prediccion_trazabilidad.png'),animations='disabled')
        page.get_by_role('button',name='Ejecutar predicción').scroll_into_view_if_needed()
        page.wait_for_timeout(500)
        page.screenshot(path=str(OUT/'prediccion_interfaz.png'),animations='disabled')
        browser.close()
    (OUT/'captura.json').write_text(json.dumps(info,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(info,ensure_ascii=False)); print(body[:10000])

if __name__ == '__main__':
    main()
