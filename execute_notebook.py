"""Execute notebook sections without silently retraining after board measurements."""
import argparse
from pathlib import Path
import nbformat
from nbclient import NotebookClient

root=Path(__file__).resolve().parent
ap=argparse.ArgumentParser()
ap.add_argument('--full',action='store_true',help='Execute all cells, including the board-result analysis')
ap.add_argument('--analysis-only',action='store_true',help='Use saved models for hardware analysis; never retrain')
args=ap.parse_args()
path=root/'doorbell_gesture.ipynb'
nb=nbformat.read(path,as_version=4)
# Initial work stops after exporting models and writing training.json.
start=27 if args.analysis_only else 0
count=len(nb.cells) if args.full or args.analysis_only else 26
cells=nb.cells[start:count]
if args.analysis_only:
    missing=[n for n in ['float','ptq8','ptq2','qat2'] if not (root/f'results_{n}.json').exists()]
    if missing: raise SystemExit('Missing measured board results: '+', '.join(missing))
    bootstrap='''
import numpy as np, json, os, matplotlib.pyplot as plt, ast
from pathlib import Path
from team_motion import GESTURES, get_window, test_list
TEAM=4
NAMES=['float','ptq8','ptq2','qat2']
d=np.load('model_float.npz')
P=[(d[f'W{i}'],d[f'b{i}']) for i in range(3)]
N_PARAMS=sum(W.size+b.size for W,b in P)
raw=np.array([get_window(4,w,test=True) for w,_ in test_list(4)])
Xt=((raw-d['mu'])/d['sd']).reshape(120,-1).astype(np.float32)
yt=np.array([GESTURES.index(g) for _,g in test_list(4)])
nb=json.loads(Path('doorbell_gesture.ipynb').read_text(encoding='utf-8'))
tree=ast.parse(''.join(nb['cells'][6]['source']))
for node in tree.body:
    if isinstance(node,ast.FunctionDef) and node.name in ['float_forward','accuracy']:
        exec(compile(ast.Module(body=[node],type_ignores=[]),'<saved functions>','exec'))
for index in [8,11,14]: exec(''.join(nb['cells'][index]['source']))
ACT_MAX=json.loads(Path('results/training.json').read_text())['activation_ranges']
def load_layers(name):
    d=np.load(f'model_{name}.npz')
    return [{k:d[f'{k}{i}'] for k in ['Wq','bq','in_scale','w_scale']} for i in range(3)]
QAT_LAYERS={2:load_layers('qat2')}
Xtq=quantise_input(Xt,load_layers('ptq8')[0]['in_scale'])
'''
    cells=[nbformat.v4.new_code_cell(bootstrap)]+cells
part=nbformat.v4.new_notebook(cells=cells,metadata=nb.metadata)
client=NotebookClient(part,timeout=600,kernel_name='edgeai34',resources={'metadata':{'path':str(root)}})
try:
    client.execute()
finally:
    nb.cells[start:count]=part.cells[1:] if args.analysis_only else part.cells
    nbformat.write(nb,path)
print('Executed',count,'cells; outputs saved in',path)
