"""Reviewed demonstration: synthetic inputs, disposable SQLite, fixed restart probe."""
import json
import sqlite3
import subprocess
import sys
import tempfile
from contextlib import closing
from pathlib import Path
from evaluations.m2_8.parcelproof_local import LocalHistory
from evaluations.m2_8.test_acceptance import no_external_effects

HERE = Path(__file__).resolve().parent
STAMP = '2026-10-29T09:00:00+00:00'
LATER = '2026-10-29T09:01:00+00:00'

def snapshot(directory):
    with closing(sqlite3.connect(str(directory / 'parcelproof.sqlite3'))) as cx:
        return {'operations': cx.execute('SELECT * FROM operations ORDER BY operation_id').fetchall(),
                'events': cx.execute('SELECT * FROM events ORDER BY seq').fetchall(),
                'integrity_check': cx.execute('PRAGMA integrity_check').fetchall(),
                'foreign_key_check': cx.execute('PRAGMA foreign_key_check').fetchall()}

def main():
    trace=[]
    with tempfile.TemporaryDirectory(prefix='pello_m28_') as temp:
        directory=Path(temp)
        with no_external_effects():
            store=LocalHistory(directory)
            before=snapshot(directory)
            created=store.record_operation('op-1','package:synthetic-v1','authorization:synthetic',STAMP)
            trace.append({'scenario':'A','input':['op-1','package:synthetic-v1','authorization:synthetic',STAMP],'output':created,'before':before,'after':snapshot(directory),'state':store.get_operation('op-1')})
            before=snapshot(directory)
            output=store.record_timeout('op-1','timeout-1',LATER,'observation:synthetic-timeout')
            trace.append({'scenario':'B','input':['op-1','timeout-1',LATER,'observation:synthetic-timeout'],'output':output,'before':before,'after':snapshot(directory),'state':store.get_operation('op-1')})
            before=snapshot(directory)
            decision=store.evaluate_repeat('op-1')
            trace.append({'scenario':'C','input':'op-1','output':decision,'before':before,'after':snapshot(directory)})
        probe=subprocess.run([sys.executable,'-B',str(HERE/'restart_probe.py'),str(directory),'op-1'],shell=False,capture_output=True,text=True,check=True,timeout=20)
        trace.append({'scenario':'D','input':'fresh Python reader, same disposable DB','output':json.loads(probe.stdout),'exit_code':probe.returncode,'before':snapshot(directory),'after':snapshot(directory)})
        with no_external_effects():
            before=snapshot(directory)
            store.record_resolution_reference('op-1','note-1',LATER,'document:unvalidated-note')
            trace.append({'scenario':'E','input':'document:unvalidated-note','output':store.evaluate_repeat('op-1'),'before':before,'after':snapshot(directory),'state':store.get_operation('op-1')})
            before=snapshot(directory)
            duplicate=store.record_timeout('op-1','timeout-1',LATER,'observation:synthetic-timeout')
            try:store.record_outcome('op-1','conflict-1','RECEIVED',LATER,'receipt:unaccepted')
            except ValueError as exc:conflict=str(exc)
            else:raise AssertionError('Conflicting state unexpectedly accepted')
            trace.append({'scenario':'F','input':'exact replay plus contradictory receipt','output':{'duplicate_inserted':duplicate,'conflict_rejected':conflict},'before':before,'after':snapshot(directory),'state':store.get_operation('op-1')})
    print(json.dumps({'storage':'temporary SQLite removed after demonstration','scenarios':trace},indent=2))

if __name__=='__main__':main()
