"""Build identical standalone downloads and Pages entry points with Python 3."""
from pathlib import Path
import base64

root = Path(__file__).resolve().parent
src = root / 'src'

def read(name):
    return (src / name).read_text(encoding='utf-8')

image = base64.b64encode((src / 'assets/lab.webp').read_bytes()).decode()
style = read('style.css').replace('assets/lab.webp', 'data:image/webp;base64,' + image)
app = read('demo.js') + '\n' + read('app.js')
html = read('index.html').replace('/*STYLE*/', style).replace('/*APP*/', app)
for name in ['Paper-Dish.html', 'docs/index.html']:
    path = root / name
    path.parent.mkdir(exist_ok=True, parents=True)
    path.write_bytes(html.encode('utf-8'))
