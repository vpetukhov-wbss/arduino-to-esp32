"""Check the course's local links, figures, page parity and price totals."""
from pathlib import Path
from decimal import Decimal
import re,sys
from xml.etree import ElementTree as ET
from urllib.parse import unquote
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'book'))
from data import expand,total,slugs,readgroups,bio
assert total([1])==Decimal('18.60')
assert total([1,2,3,4,5])==Decimal('71.54')
assert total([1,2,4,5])==Decimal('50.62')
assert [p[0] for p in expand(True)]==[p[0] for p in expand(False)]
paths=[root/'README.md',root/'CREDITS.md',root/'book/README.md',*root.glob('docs/*/*.md')]
count=0
for path in paths:
    doc=path.read_text()
    if path.parent.name in ('bg','en'): assert ' § ' not in doc
    doc=re.sub(r'```.*?```','',doc,flags=re.S)
    for target in re.findall(r'(?:\]\(|src=")([^")]+)',doc):
        if target.startswith(('https://','http://','#')):continue
        real=(path.parent/unquote(target.split('?')[0].split('#')[0])).resolve()
        assert real.is_relative_to(root) and real.exists(),(path,target)
        count+=1
for path in root.glob('assets/maps/*.svg'): ET.parse(path)
for language in ('bg','en'):
    assert (root/'output/pdf'/f'Arduino-ESP32-{language.upper()}.pdf').read_bytes()[:5]==b'%PDF-'
    for chapter in slugs:assert (root/'docs'/language/(chapter+'.md')).is_file()
    code=''.join(f.read_text() for f in (root/'docs'/language).glob('*.md'))
    for src in root.glob('firmware/*/*.ino'):assert src.read_text() in code
print(f'{count} local references checked, all 8 sketches in both editions')
