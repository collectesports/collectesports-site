"""Build the live website from the working copy of the Collect Esports set lists.
usage: python3 tools/build.py <source folder> <repo folder>
Copies index.html, data/ and img/, swaps preview-only parts for their live versions."""
import os, re, shutil, sys
src, dst = sys.argv[1], sys.argv[2]
for d in ('data', 'img'):
    if os.path.isdir(os.path.join(dst, d)): shutil.rmtree(os.path.join(dst, d))
    shutil.copytree(os.path.join(src, d), os.path.join(dst, d))
h = open(os.path.join(src, 'index.html'), encoding='utf-8').read()
h = re.sub(r'/?_blob/6fd51b3077f999e265ee19b2540e2e21', 'img/logo.png', h)
h, n = re.subn(r"\s*if\(h==='export'\)\{show\('vExport'\);[^\n]*?return\}", '', h); assert n == 1, 'export route'
h, n = re.subn(r'<section id="vExport" hidden>.*?</section>\n?', '', h, flags=re.S); assert n == 1, 'export section'
h = h.replace("'vList','vExport','heroBand'", "'vList','heroBand'")
h = re.sub(r"\$\('vExport'\)\.addEventListener\('click'.*?\n(?=\S)", '', h, flags=re.S)
h = re.sub(r'<!--preview-only-->.*?<!--/preview-only-->\n?', '', h, flags=re.S)
assert '_blob/' not in h and 'vExport' not in h and 'pvBtn' not in h, 'preview-only parts left'
open(os.path.join(dst, 'index.html'), 'w', encoding='utf-8').write(h)
open(os.path.join(dst, '.nojekyll'), 'w').close()
print('built', len(h), 'bytes')
