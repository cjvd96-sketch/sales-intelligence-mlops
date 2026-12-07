import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent/'playwright_env'))
from playwright.sync_api import sync_playwright
print('START',flush=True)
with sync_playwright() as p:
 print('LAUNCH',flush=True)
 b=p.chromium.launch(executable_path=r'C:\Program Files (x86)\Google\Chrome\Application\chrome.exe',headless=True,timeout=20000,args=['--disable-gpu'])
 print('LAUNCHED',flush=True)
 page=b.new_page(viewport={'width':1920,'height':1080})
 page.goto('http://127.0.0.1:8501',wait_until='domcontentloaded',timeout=20000)
 print('OPENED',flush=True)
 page.wait_for_timeout(10000)
 print(page.locator('body').inner_text(timeout=15000)[:5000],flush=True)
 b.close()
