"""Unit tests use synthetic board replies only; no measured artifacts are generated."""
import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import patch

import recording_demo as demo
from run_on_board import run_measurements


class FakeBoard:
    def __init__(self,name):
        self.name=name; self.closed=False; self.commands=[]

    def close(self): self.closed=True

    def info(self):
        assert not self.closed
        return dict(model=self.name,kernels='c,ansi,simd',model_type='int8',weight_bits=2,model_bytes=41048)

    def cmd(self,text,timeout=None):
        assert not self.closed
        self.commands.append(text)
        if text.startswith('BENCH '): return 'BENCH avg_us=10 min_us=9 max_us=11'
        return 'OK'

    def stream(self,windows):
        assert not self.closed and len(windows)==120
        return [dict(cls=0,scores=[1,0,0,0,0,0]) for _ in windows],'test fixture'


class RecordingTests(unittest.TestCase):
    def test_existing_connection_runs_all_original_experiments(self):
        board=FakeBoard('ptq2')
        with tempfile.TemporaryDirectory() as temp, contextlib.redirect_stdout(io.StringIO()):
            result=run_measurements(board,4,output_dir=temp)
            saved=json.loads((Path(temp)/'results_ptq2.json').read_text())
        self.assertEqual(result,saved)
        self.assertEqual(len(result['bench']),18)
        self.assertTrue(all(len(a)==120 for a in result['answers'].values()))
        self.assertEqual(board.commands.count('BENCH n=200 cold=0'),9)
        self.assertEqual(board.commands.count('BENCH n=100 cold=1'),9)
        self.assertFalse(board.closed)

    def test_demo_reuses_connection_and_closes_before_upload(self):
        boards=[FakeBoard('ptq2'),FakeBoard('qat2')]
        calls=[]
        def upload(name,port):
            self.assertEqual(name,'qat2')
            self.assertTrue(boards[0].closed)
        def measure(name,board,out):
            self.assertFalse(board.closed)
            self.assertEqual(board.name,name)
            calls.append((name,board,out))
        with tempfile.TemporaryDirectory() as temp, contextlib.redirect_stdout(io.StringIO()):
            with patch.object(demo,'ROOT',Path(temp)), patch.object(demo,'check_files'), \
                 patch.object(demo,'Board',side_effect=boards) as factory, \
                 patch.object(demo,'upload',side_effect=upload), \
                 patch.object(demo,'measure',side_effect=measure), \
                 patch('builtins.input',return_value=''), patch('sys.argv',['recording_demo.py','--port','COM6']):
                demo.main()
            run=json.loads(next(Path(temp).glob('results/video_demo_runs/*/run.json')).read_text())
        self.assertEqual(factory.call_count,2)
        self.assertIs(calls[0][1],boards[0])
        self.assertIs(calls[1][1],boards[1])
        self.assertTrue(all(b.closed for b in boards))
        self.assertTrue(run['passed'])
        self.assertFalse(run['recording_created_by_script'])

    def test_connection_failure_happens_before_recording_prompt(self):
        with tempfile.TemporaryDirectory() as temp:
            with patch.object(demo,'ROOT',Path(temp)), patch.object(demo,'check_files'), \
                 patch.object(demo,'Board',side_effect=OSError('Windows error 31')), \
                 patch('builtins.input') as prompt, patch('sys.argv',['recording_demo.py','--port','COM6']):
                with self.assertRaisesRegex(OSError,'Windows error 31'):
                    demo.main()
                prompt.assert_not_called()
            record=json.loads(next(Path(temp).glob('results/video_demo_runs/*/run.json')).read_text())
            self.assertFalse(record['passed'])

    def test_port_detection_uses_ch343_and_respects_explicit_port(self):
        ports=[SimpleNamespace(device='COM3',vid=None,pid=None),
               SimpleNamespace(device='COM5',vid=0x1A86,pid=0x55D3)]
        with patch.object(demo.list_ports,'comports',return_value=ports):
            self.assertEqual(demo.resolve_port(None),'COM5')
            self.assertEqual(demo.resolve_port('COM9'),'COM9')
        with patch.object(demo.list_ports,'comports',return_value=[ports[1],ports[1]]):
            with self.assertRaisesRegex(RuntimeError,'Expected one CH343'):
                demo.resolve_port(None)


if __name__=='__main__': unittest.main()
