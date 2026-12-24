"""Build the single-file 3D viewer page of the MDC-400 (works offline).
Steps: 1) npm install (in this folder)   2) python3 build_page.py
Output: MDC-400-AR_3D_Model.html in this folder."""
import os, subprocess
H = os.path.dirname(os.path.abspath(__file__))
esb = os.path.join(H, 'node_modules', '.bin', 'esbuild')
bundle = subprocess.run([esb, os.path.join(H, '..', 'viewer', 'viewer.js'), '--bundle', '--minify', '--format=iife', '--log-level=warning'],
                        check=True, capture_output=True, text=True, cwd=H, env={**os.environ, 'NODE_PATH': os.path.join(H, 'node_modules')}).stdout
page = open(os.path.join(H, '..', 'viewer', 'page_template.html'), encoding='utf-8').read()
scene = open(os.path.join(H, '..', 'data', 'scene.json'), encoding='utf-8').read()
out = page.replace('__SCENE__', scene).replace('__BUNDLE__', bundle)
open(os.path.join(H, 'MDC-400-AR_3D_Model.html'), 'w', encoding='utf-8').write(out)
print('MDC-400-AR_3D_Model.html', len(out), 'bytes')
