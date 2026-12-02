"""Check edge cases independently of training and board measurements."""
import json
from pathlib import Path
import numpy as np
import torch

nb = json.loads(Path('doorbell_gesture.ipynb').read_text(encoding='utf-8'))
scope = dict(np=np, torch=torch)
for i in [8, 11, 14, 20]:
    exec(''.join(nb['cells'][i]['source']), scope)
qt, quant, forward, fq = [scope[k] for k in ['quantise_tensor','quantise','int_forward','fake_quant']]

for bits in [8,6,4,3,2]:
    q,s = qt(np.zeros((3,4),np.float32),bits)
    assert q.dtype == np.int8 and np.all(q==0) and s>0
    W=np.array([-1., -.5, 0., .5, 1.],np.float32)
    q,s=qt(W,bits)
    assert np.max(np.abs(q.astype(int))) == 2**(bits-1)-1
    assert np.max(np.abs(q*s-W)) <= float(s)/2+1e-6

# Tie handling must match floor(v+0.5), including negative half values.
q,s=qt(np.array([-1.,-.5,.5,1.],np.float32),2)
assert q.tolist()==[-1,0,1,1]

# Both hidden and final layers: accumulation must exceed int8 range safely.
params=[(np.array([[1.,1.],[1.,-1.]],np.float32),np.array([.25,0],np.float32)),
        (np.array([[1.,-1.],[-1.,1.]],np.float32),np.zeros(2,np.float32))]
layers=quant(params,[1.,2.25],8)
x=np.array([[127,127],[-127,127]],np.int8)
scores=forward(layers,x)
assert scores.dtype==np.float32 and scores.shape==(2,2)
assert scores[0,0]>2 and scores[0,1]<-2
assert all(L['bq'].dtype==np.int32 for L in layers)

x=torch.tensor([-1.,-.5,.2,.5,1.],requires_grad=True)
out=fq(x,1.,2)
assert torch.equal(out.detach(),torch.tensor([-1.,0.,0.,1.,1.]))
out.sum().backward()
assert torch.equal(x.grad,torch.ones_like(x))
assert torch.isfinite(fq(torch.zeros(3),0.,2)).all()
print('Quantiser checks passed: zero tensors, all bit widths, tie rounding, int32 accumulation, STE gradients.')
