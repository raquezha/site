from pathlib import Path
import subprocess

for workflow in ('.github/workflows/parity-timing.yml', '.github/workflows/blood-web-parity.yml'):
    text = Path(workflow).read_text()
    expression = text.split("jq -e '")[-1].split("'")[0]
    assert 'if: always()' in text
    for change in ('.', 'del(.browser)', 'del(.legacy.outputs.artifact)',
                   '.legacy.outputs.artifact="1"', '.legacy.outputs.inputs=("b"*64)',
                   '.browser.result="skipped"', '.legacy.result="cancelled"',
                   '.legacy.result="failure"', 'del(.browser.outputs.manifest)'):
        data = subprocess.check_output([
            'jq', '-n', '{browser:{result:"success",outputs:{artifact:"1",inputs:("a"*64),manifest:("c"*64)}}} | .legacy=.browser | .legacy.outputs.artifact="2" | '+change
        ])
        result = subprocess.run(['jq', '-e', expression], input=data, capture_output=True)
        assert (result.returncode == 0) == (change == '.'), (workflow, change)
        print(workflow, change, result.returncode)
