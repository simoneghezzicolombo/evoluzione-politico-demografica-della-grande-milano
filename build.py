from pathlib import Path
root = Path(__file__).parent
src = root / 'src'
page = (src / 'atlante.html').read_text(encoding='utf-8')
script = (src / 'atlante.js').read_text(encoding='utf-8')
data = (src / 'dati.json').read_text(encoding='utf-8').replace('<', '\\u003c')
(root / 'index.html').write_text(page.replace('@@DATI@@', data).replace('@@JS@@', script), encoding='utf-8')
