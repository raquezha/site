"""Exercise both valid paths and failures of the adaptive join."""
import copy
import importlib.util
from pathlib import Path

spec = importlib.util.spec_from_file_location('guard', Path(__file__).with_name('adaptive-guard.py'))
guard = importlib.util.module_from_spec(spec)
spec.loader.exec_module(guard)
ok = lambda artifact: {'result':'success','outputs':{'artifact':artifact,'manifest':'a'*64,'inputs':'b'*64}}
skip = {'result':'skipped','outputs':{}}
serial = {'preflight':{'result':'success','outputs':{'mode':'serial'}},'serial':ok('1'),'browser':skip,'legacy':skip}
parallel = {'preflight':{'result':'success','outputs':{'mode':'parallel'}},'serial':skip,'browser':ok('1'),'legacy':ok('2')}
assert guard.validate(serial) and guard.validate(parallel)
cases = []
for base in (serial, parallel):
    for name in base:
        case = copy.deepcopy(base)
        del case[name]
        cases.append(case)
for state in ('failure','cancelled','skipped'):
    for name in ('browser','legacy'):
        case = copy.deepcopy(parallel)
        case[name]['result'] = state
        cases.append(case)
for key in ('artifact','manifest','inputs'):
    case = copy.deepcopy(parallel)
    case['browser']['outputs'].pop(key)
    cases.append(case)
case = copy.deepcopy(parallel); case['legacy']['outputs']['artifact']='1'; cases.append(case)
case = copy.deepcopy(parallel); case['legacy']['outputs']['inputs']='c'*64; cases.append(case)
case = copy.deepcopy(serial); case['serial']['result']='skipped'; cases.append(case)
case = copy.deepcopy(serial); case['serial']['outputs'].pop('manifest'); cases.append(case)
case = copy.deepcopy(serial); case['browser']=ok('2'); cases.append(case)
case = copy.deepcopy(parallel); case['preflight']['outputs']['mode']='unexpected'; cases.append(case)
assert all(not guard.validate(case) for case in cases)
print('Adaptive join rejected', len(cases), 'invalid results')
