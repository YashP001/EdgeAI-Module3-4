"""Export, build, upload and measure each saved model, retaining repeated trials."""
import argparse
from datetime import datetime
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parent
CLI=Path.home()/'AppData/Local/Programs/Arduino IDE/resources/app/lib/backend/resources/arduino-cli.exe'
FQBN='esp32:esp32:esp32s3:USBMode=hwcdc,CDCOnBoot=cdc,PSRAM=opi,FlashSize=16M'

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--port',default='COM6')
    ap.add_argument('--models',nargs='+',default=['float','ptq8','ptq2','qat2'])
    ap.add_argument('--repeats',type=int,default=2)
    args=ap.parse_args()
    if args.repeats<1: ap.error('repeats must be positive')
    out=ROOT/'results'/('hardware_'+datetime.now().strftime('%Y%m%d_%H%M%S'))
    out.mkdir()
    audit=dict(port=args.port,fqbn=FQBN,steps=[],complete=False,models={})
    def persist(): (out/'workflow.json').write_text(json.dumps(audit,indent=2))
    def run(label,cmd):
        print('START',label,flush=True)
        with (out/(label+'.log')).open('w',encoding='utf-8') as log:
            result=subprocess.run(cmd,cwd=ROOT,stdout=log,stderr=subprocess.STDOUT)
        audit['steps'].append(dict(label=label,returncode=result.returncode)); persist()
        if result.returncode:
            print((out/(label+'.log')).read_text(encoding='utf-8',errors='replace')[-3000:],flush=True)
            raise RuntimeError(label+' failed; later steps not attempted')
        print('PASS',label,flush=True)
    for name in args.models:
        model=ROOT/f'model_{name}.npz'
        audit['models'][name]=dict(sha256=hashlib.sha256(model.read_bytes()).hexdigest())
        run(name+'_export',[sys.executable,'export_model.py',str(model)])
        (out/f'model_{name}.h').write_bytes((ROOT/'doorbell_gesture/model.h').read_bytes())
        # Reuse the demo build directory's compiled core; only the header changes.
        run(name+'_build',[str(CLI),'compile','--fqbn',FQBN,'--build-path',str(ROOT/'build/demo'),'doorbell_gesture'])
        archive=ROOT/'build/firmware'/name
        archive.mkdir(parents=True,exist_ok=True)
        for binary in (ROOT/'build/demo').glob('*.bin'):
            (archive/binary.name).write_bytes(binary.read_bytes())
        (archive/'model.h').write_bytes((ROOT/'doorbell_gesture/model.h').read_bytes())
        run(name+'_upload',[str(CLI),'upload','--fqbn',FQBN,'--port',args.port,'--input-dir',str(ROOT/'build/demo'),'--verify','doorbell_gesture'])
        time.sleep(2)
        for trial in range(1,args.repeats+1):
            run(f'{name}_trial{trial}',[sys.executable,'-u','run_on_board.py','--team','4','--port',args.port])
            result=ROOT/f'results_{name}.json'
            data=json.loads(result.read_text())
            assert data['info']['model']==name
            assert data['team']==4 and len(data['answers']['c'])==120
            (out/f'results_{name}_trial{trial}.json').write_bytes(result.read_bytes())
    audit['complete']=True; persist()
    print('ALL MODELS MEASURED:',out,flush=True)

if __name__=='__main__': main()
