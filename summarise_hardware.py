"""Check actual board predictions and summarise repeated timing trials."""
import json
from pathlib import Path
import numpy as np
from team_motion import GESTURES,get_window,test_list

root=Path(__file__).resolve().parent
nb=json.loads((root/'doorbell_gesture.ipynb').read_text(encoding='utf-8'))
scope={'np':np}
exec(''.join(nb['cells'][14]['source']),scope)
raw=np.array([get_window(4,w,test=True) for w,_ in test_list(4)])
labels=np.array([GESTURES.index(g) for _,g in test_list(4)])
summary={}
workflow=sorted((root/'results').glob('hardware_*/workflow.json'))[-1]
assert json.loads(workflow.read_text())['complete'],'Hardware workflow is incomplete'
for name in ['float','ptq8','ptq2','qat2']:
    model=np.load(root/f'model_{name}.npz')
    X=((raw-model['mu'])/model['sd']).reshape(120,-1).astype(np.float32)
    if name=='float':
        scores=X
        for i in range(3):
            scores=scores@model[f'W{i}'].T+model[f'b{i}']
            if i<2: scores=np.maximum(scores,0)
    else:
        layers=[{k:model[f'{k}{i}'] for k in ['Wq','bq','in_scale','w_scale']} for i in range(3)]
        scores=scope['int_forward'](layers,scope['quantise_input'](X,layers[0]['in_scale']))
    data=json.loads((root/f'results_{name}.json').read_text())
    assert data['model']==name and data['team']==4
    for answers in data['answers'].values(): assert len(answers)==120
    agreement=int(np.sum(np.array(data['answers']['c'])==scores.argmax(1)))
    assert agreement==120,(name,agreement)
    one=json.loads((workflow.parent/f'results_{name}_trial1.json').read_text())
    two=json.loads((workflow.parent/f'results_{name}_trial2.json').read_text())
    variation=[]
    for a,b in zip(one['bench'],two['bench']):
        assert (a['place'],a['kernel'],a['cold'])==(b['place'],b['kernel'],b['cold'])
        variation.append(dict(place=a['place'],kernel=a['kernel'],cold=a['cold'],
                              first_us=a['avg_us'],second_us=b['avg_us'],
                              percent=100*(b['avg_us']/a['avg_us']-1)))
    best=min((r for r in data['bench'] if not r['cold']),key=lambda r:r['avg_us'])
    summary[name]=dict(c_correct=int(np.sum(np.array(data['answers']['c'])==labels)),
        python_c_agreement=agreement,info=data['info'],accuracy=data['accuracy'],best=best,
        nn_c_agreement={k:int(np.sum(np.array(a)==np.array(data['answers']['c']))) for k,a in data['answers'].items()},
        repeat_max_absolute_percent=max(abs(v['percent']) for v in variation),variation=variation)
(root/'results/hardware_summary.json').write_text(json.dumps(summary,indent=2))
print(json.dumps({n:{k:v for k,v in s.items() if k not in ['info','variation']} for n,s in summary.items()},indent=2))
