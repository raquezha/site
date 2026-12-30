from pathlib import Path
import subprocess
wf=Path('.github/workflows/parity-timing.yml').read_text()
expr=wf.split("jq -e '")[-1].split("'")[0]
assert 'if: always()' in wf
for change in ['.', 'del(.browser)', 'del(.legacy.outputs.artifact)', '.legacy.outputs.artifact="1"', '.legacy.outputs.inputs=("b"*64)', '.browser.result="skipped"', '.legacy.result="cancelled"', '.legacy.result="failure"']:
    data=subprocess.check_output(['jq','-n','{browser:{result:"success",outputs:{artifact:"1",inputs:("a"*64),manifest:("c"*64)}}} | .legacy=.browser | .legacy.outputs.artifact="2" | '+change])
    r=subprocess.run(['jq','-e',expr],input=data,capture_output=True)
    assert (r.returncode==0)==(change=='.'), change
    print(change, r.returncode)
