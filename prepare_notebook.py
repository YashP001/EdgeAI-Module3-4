"""Fill the four assignment TODOs; preserve the instructor notebook in reference/."""
import json
from pathlib import Path

root = Path(__file__).resolve().parent
path = root / 'doorbell_gesture.ipynb'
nb = json.loads((root/'reference/doorbell_gesture_original.ipynb').read_text(encoding='utf-8'))

def setcell(i, text):
    nb['cells'][i]['source'] = text.strip().splitlines(keepends=True)
    nb['cells'][i]['source'][-1] += '\n'

setcell(1, ''.join(nb['cells'][1]['source']).replace('TEAM = None', 'TEAM = 4'))
setcell(8, '''
def quantise_tensor(W, bits):
    """Round one weight tensor onto a symmetric grid, stored as int8."""
    if not 2 <= bits <= 8:
        raise ValueError('Weight bits must be between 2 and 8')
    W = np.asarray(W, dtype=np.float32)
    qmax = 2 ** (bits - 1) - 1
    peak = float(np.max(np.abs(W)))
    scale = np.float32(peak / qmax if peak > 0 else 1.0)
    Wq = np.clip(np.floor(W / scale + np.float32(0.5)), -qmax, qmax).astype(np.int8)
    return Wq, scale
''')
setcell(11, '''
def calibrate(params, Xcal):
    """Measure the largest absolute input entering each layer, using training data."""
    A = np.asarray(Xcal, dtype=np.float32)
    ranges = []
    for i, (W, b) in enumerate(params):
        ranges.append(float(np.max(np.abs(A))))
        A = A @ W.T + b
        if i < len(params) - 1:
            A = np.maximum(A, 0)
    return ranges


def quantise(params, act_max, bits):
    """Calibrated int8 activations, low-bit weights and accumulator-unit int32 bias."""
    layers = []
    for (W, b), peak in zip(params, act_max):
        Wq, w_scale = quantise_tensor(W, bits)
        in_scale = np.float32(peak / 127 if peak > 0 else 1.0)
        # Bias uses the same units as the sum of activation*weight products.
        units = float(in_scale) * float(w_scale)
        rounded = np.floor(np.asarray(b, dtype=np.float64) / units + 0.5)
        if np.any(rounded < -(2**31)) or np.any(rounded > 2**31-1):
            raise OverflowError('Quantised bias does not fit in int32')
        layers.append(dict(Wq=Wq, w_scale=w_scale, in_scale=in_scale,
                           bq=rounded.astype(np.int32)))
    return layers
''')
setcell(14, '''
def quantise_input(A, in_scale):
    return np.clip(np.floor(A / in_scale + 0.5), -127, 127).astype(np.int8)


def int_forward(layers, Xq):
    """Integer dot products and int32 bias; match the board's float32 requantisation."""
    A = np.asarray(Xq, dtype=np.int8)
    for i, L in enumerate(layers):
        # Casting before multiplication prevents int8 overflow.
        acc = A.astype(np.int32) @ L['Wq'].astype(np.int32).T + L['bq']
        product = float(L['in_scale']) * float(L['w_scale'])
        if i == len(layers) - 1:
            return acc.astype(np.float32) * np.float32(product)
        # The supplied board uses float32 only for this rescaling step.
        M = np.float32(product / float(layers[i+1]['in_scale']))
        A = np.clip(np.floor(acc.astype(np.float32) * M + np.float32(0.5)),
                    0, 127).astype(np.int8)
''')
setcell(20, '''
def fake_quant(x, maxabs, bits):
    """Quantised forward values with identity gradients (straight-through estimator)."""
    qmax = 2 ** (bits - 1) - 1
    peak = torch.as_tensor(maxabs, dtype=x.dtype, device=x.device).detach()
    scale = torch.where(peak > 0, peak / qmax, torch.ones_like(peak))
    q = torch.clamp(torch.floor(x / scale + 0.5), -qmax, qmax) * scale
    return x + (q - x).detach()
''')

# Weight packing does not change the assignment's int32 bias storage.
verdict = ''.join(nb['cells'][35]['source'])
setcell(35, verdict.replace('packed=N_PARAMS * bits // 8 if bits < 32 else N_PARAMS * 4,',
    'packed=sum((W.size * bits + 7) // 8 + b.size * 4 for W, b in P) if bits < 32 else N_PARAMS * 4,'))

# Record results without retraining when hardware measurements arrive later.
nb['cells'].insert(25, dict(cell_type='code', metadata={}, execution_count=None, outputs=[], source='''
from pathlib import Path
summary = dict(team=TEAM, float_accuracy=FLOAT_ACC,
               ptq={str(k): v for k,v in PTQ.items()}, qat={str(k): v for k,v in QAT.items()},
               int8_float_agreement=float((s8.argmax(1)==float_forward(P,Xt).argmax(1)).mean()),
               parameters=N_PARAMS, activation_ranges=ACT_MAX)
Path('results').mkdir(exist_ok=True)
Path('results/training.json').write_text(json.dumps(summary, indent=2))
print(json.dumps(summary, indent=2))
'''.strip().splitlines(keepends=True)))
path.write_text(json.dumps(nb, indent=1), encoding='utf-8')
print('Prepared Team 4 notebook with all four TODO sections implemented.')
