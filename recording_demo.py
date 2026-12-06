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
import time
import traceback

from board_link import Board
from run_on_board import run_measurements
from serial.tools import list_ports

ROOT=Path(__file__).resolve().parent
CLI=Path.home()/'AppData/Local/Programs/Arduino IDE/resources/app/lib/backend/resources/arduino-cli.exe'
FQBN='esp32:esp32:esp32s3:USBMode=hwcdc,CDCOnBoot=cdc,PSRAM=opi,FlashSize=16M'

def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()

def resolve_port(requested):
    if requested:
        return requested
    ports=[p.device for p in list_ports.comports() if p.vid==0x1A86 and p.pid==0x55D3]
    if len(ports)!=1:
        raise RuntimeError(f'Expected one CH343 board, found {ports}; connect it or specify --port')
    return ports[0]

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

def info(name,board):
    values=board.info()
    if values.get('model')!=name:
        raise RuntimeError(f'Expected {name}, found {values.get("model")}; run --prepare before recording')
    print('INFO',flush=True)
    for key,value in values.items(): print(f'{key:14s} {value}',flush=True)
    return values

def measure(name,board,out):
    run_measurements(board,team=4,output_dir=out)
    result=json.loads((out/f'results_{name}.json').read_text())
    assert result['model']==name and result['team']==4
    assert all(len(a)==120 for a in result['answers'].values())
    assert len(result['bench'])==18 and not result['place_errors']
    print(f'{name.upper()} RUN COMPLETE',flush=True)

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--port',help='Serial port; defaults to the single connected CH343 board')
    mode=ap.add_mutually_exclusive_group()
    mode.add_argument('--prepare',action='store_true')
    mode.add_argument('--check',action='store_true',help='Validate local firmware files only; no hardware access')
    args=ap.parse_args()
    check_files()
    if args.check:
        print('LOCAL FILE CHECK PASSED - NO HARDWARE RUN',flush=True)
        return
    args.port=resolve_port(args.port)
    print('PORT',args.port,flush=True)
    if args.prepare:
        upload('ptq2',args.port)
        board=Board(args.port)
        try: info('ptq2',board)
        finally: board.close()
        print('PTQ2 READY',flush=True)
        return
    out=ROOT/'results/video_demo_runs'/datetime.now().strftime('%Y%m%d_%H%M%S')
    out.mkdir(parents=True)
    record=dict(team=4,port=args.port,passed=False,recording_created_by_script=False)
    def stage(name):
        record['phase']=name
        (out/'run.json').write_text(json.dumps(record,indent=2))
    board=None
    try:
        stage('connecting')
        board=Board(args.port)
        ready=board.info()
        if ready.get('model')!='ptq2':
            raise RuntimeError(f'Expected ptq2, found {ready.get("model")}; run --prepare before recording')
        print('PTQ2 CONNECTION VERIFIED',flush=True)
        record['preflight_info']=ready
        stage('waiting_for_recording')
        input('SESSION READY > ')
        record['ptq2_info']=info('ptq2',board)
        stage('waiting_for_ptq2_run')
        input('PTQ2 RUN READY > ')
        stage('running_ptq2')
        measure('ptq2',board,out)
        stage('waiting_for_qat2_upload')
        input('QAT2 UPLOAD READY > ')
        board.close(); board=None
        stage('uploading_qat2')
        upload('qat2',args.port)
        board=Board(args.port)
        record['qat2_info']=info('qat2',board)
        stage('waiting_for_qat2_run')
        input('QAT2 RUN READY > ')
        stage('running_qat2')
        measure('qat2',board,out)
        stage('waiting_for_closing')
        input('SESSION COMPLETE > ')
        record['passed']=True
        stage('complete')
        print('TWO-MODEL HARDWARE CHECKS PASSED',flush=True)
        print('Evidence:',out,flush=True)
    except Exception as exc:
        record['error']=repr(exc)
        record['traceback']=traceback.format_exc()
        raise
    finally:
        (out/'run.json').write_text(json.dumps(record,indent=2))
        if board is not None: board.close()

if __name__=='__main__': main()
