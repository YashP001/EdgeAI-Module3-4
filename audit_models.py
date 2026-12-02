"""Audit saved models and explain any 8-bit/float prediction differences."""
import hashlib
import json
from pathlib import Path
import numpy as np
from team_motion import get_window, test_list, GESTURES

nb=json.loads(Path('doorbell_gesture.ipynb').read_text(encoding='utf-8'))
scope=dict(np=np)
for i in [8,11,14]: exec(''.join(nb['cells'][i]['source']),scope)
raw=np.array([get_window(4,w,test=True) for w,_ in test_list(4)])
labels=np.array([GESTURES.index(g) for _,g in test_list(4)])
f=np.load('model_float.npz')
X=((raw-f['mu'])/f['sd']).reshape(120,-1).astype(np.float32)
scores=X.copy()
for i in range(3):
    scores=scores@f[f'W{i}'].T+f[f'b{i}']
    if i<2: scores=np.maximum(scores,0)
audit=dict(team=4,test_windows=120,float_accuracy=float(np.mean(scores.argmax(1)==labels)),models={})
for name in ['ptq8','ptq2','qat2']:
    d=np.load(f'model_{name}.npz')
    L=[{k:d[f'{k}{i}'] for k in ['Wq','bq','w_scale','in_scale']} for i in range(3)]
    Xq=scope['quantise_input'](X,L[0]['in_scale'])
    pred=scope['int_forward'](L,Xq)
    row=dict(accuracy=float(np.mean(pred.argmax(1)==labels)),
             float_agreement=int(np.sum(pred.argmax(1)==scores.argmax(1))),
             input_clipped_values=int(np.sum(np.abs(X/float(L[0]['in_scale']))>127.5)),
             unique_weights=[np.unique(x['Wq']).tolist() for x in L])
    if name=='ptq8':
        changed=np.flatnonzero(pred.argmax(1)!=scores.argmax(1))
        row['changed_predictions']=[dict(index=int(j),true_label=GESTURES[labels[j]],
            float_prediction=GESTURES[scores[j].argmax()],int8_prediction=GESTURES[pred[j].argmax()],
            float_scores=scores[j].tolist(),int8_scores=pred[j].tolist()) for j in changed]
        row['weight_max_error']=[float(np.max(np.abs(L[i]['Wq']*L[i]['w_scale']-f[f'W{i}']))) for i in range(3)]
        assert all(e<=float(L[i]['w_scale'])/2+1e-6 for i,e in enumerate(row['weight_max_error']))
    audit['models'][name]=row
first=json.loads(Path('results/first_model_hashes.json').read_text())
audit['repeated_training_identical_models']={n:hashlib.sha256(Path(n).read_bytes()).hexdigest()==h for n,h in first.items()}
Path('results/model_audit.json').write_text(json.dumps(audit,indent=2))
print(json.dumps({k:v for k,v in audit.items() if k!='models'},indent=2))
print('8-bit changed predictions:',audit['models']['ptq8']['changed_predictions'])
