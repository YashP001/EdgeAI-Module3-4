"""Real two-model video demo. Screen/camera recording is external.

--prepare uploads PTQ2 before recording. The live run checks PTQ2, measures it,
uploads QAT2, shows its INFO and measures it. New results use a separate folder.
"""
import argparse
from datetime import datetime
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time

from board_link import Board

ROOT=Path(__file__).resolve().parent
CLI=Path.home()/'AppData/Local/Programs/Arduino IDE/resources/app/lib/backend/resources/arduino-cli.exe'
FQBN='esp32:esp32:esp32s3:USBMode=hwcdc,CDCOnBoot=cdc,PSRAM=opi,FlashSize=16M'

def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()

def check_files():
    manifest=json.loads((ROOT/'results/video_firmware_manifest.json').read_text())
    for name,files in manifest.items():
        for rel,digest in files.items():
            path=ROOT/rel
            if not path.is_file() or sha(path)!=digest:
                raise RuntimeError(f'{name}: missing or changed local file: {rel}')
    if not CLI.is_file(): raise FileNotFoundError(CLI)

def upload(name,port):
    print(f'UPLOAD {name}',flush=True)
    subprocess.run([str(CLI),'upload','--fqbn',FQBN,'--port',port,'--input-dir',
                    str(ROOT/'build/firmware'/name),'--verify',str(ROOT/'doorbell_gesture')],check=True)
    time.sleep(2)

def info(name,port):
    board=Board(port)
    try: values=board.info()
    finally: board.close()
    if values.get('model')!=name:
        raise RuntimeError(f'Expected {name}, found {values.get("model")}; run --prepare before recording')
    print('INFO',flush=True)
    for key,value in values.items(): print(f'{key:14s} {value}',flush=True)
    return values

def measure(name,port,out):
    subprocess.run([sys.executable,'-u',str(ROOT/'run_on_board.py'),'--team','4','--port',port],
                   cwd=out,check=True)
    result=json.loads((out/f'results_{name}.json').read_text())
    assert result['model']==name and result['team']==4
    assert all(len(a)==120 for a in result['answers'].values())
    assert len(result['bench'])==18 and not result['place_errors']
    print(f'{name.upper()} RUN COMPLETE',flush=True)

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--port',default='COM6')
    mode=ap.add_mutually_exclusive_group()
    mode.add_argument('--prepare',action='store_true')
    mode.add_argument('--check',action='store_true',help='Validate local firmware files only; no hardware access')
    args=ap.parse_args()
    check_files()
    if args.check:
        print('LOCAL FILE CHECK PASSED - NO HARDWARE RUN',flush=True)
        return
    if args.prepare:
        upload('ptq2',args.port); info('ptq2',args.port)
        print('PTQ2 READY',flush=True)
        return
    input('SESSION READY > ')
    out=ROOT/'results/video_demo_runs'/datetime.now().strftime('%Y%m%d_%H%M%S')
    out.mkdir(parents=True)
    record=dict(team=4,passed=False,recording_created_by_script=False)
    try:
        record['ptq2_info']=info('ptq2',args.port)
        input('PTQ2 RUN READY > ')
        measure('ptq2',args.port,out)
        input('QAT2 UPLOAD READY > ')
        upload('qat2',args.port)
        record['qat2_info']=info('qat2',args.port)
        input('QAT2 RUN READY > ')
        measure('qat2',args.port,out)
        input('SESSION COMPLETE > ')
        record['passed']=True
        print('TWO-MODEL HARDWARE CHECKS PASSED',flush=True)
        print('Evidence:',out,flush=True)
    except Exception as exc:
        record['error']=repr(exc)
        raise
    finally: (out/'run.json').write_text(json.dumps(record,indent=2))

if __name__=='__main__': main()
