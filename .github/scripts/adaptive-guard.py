"""Validate the mutually exclusive adaptive gate results."""
import json
import os
import re

def valid_evidence(job):
    output = job.get('outputs') or {}
    return (job.get('result') == 'success' and
            re.fullmatch(r'[0-9]+', output.get('artifact') or '') is not None and
            re.fullmatch(r'[a-f0-9]{64}', output.get('manifest') or '') is not None)

def validate(needs):
    if set(needs) != {'preflight', 'serial', 'browser', 'legacy'}:
        return False
    prep = needs['preflight']
    if prep.get('result') != 'success':
        return False
    mode = (prep.get('outputs') or {}).get('mode')
    serial, browser, legacy = (needs[k] for k in ('serial', 'browser', 'legacy'))
    if mode == 'serial':
        return valid_evidence(serial) and browser.get('result') == legacy.get('result') == 'skipped'
    if mode == 'parallel':
        if serial.get('result') != 'skipped' or not valid_evidence(browser) or not valid_evidence(legacy):
            return False
        a, b = browser['outputs'], legacy['outputs']
        return (a['artifact'] != b['artifact'] and
                re.fullmatch(r'[a-f0-9]{64}', a.get('inputs') or '') is not None and
                a['inputs'] == b.get('inputs'))
    return False

if __name__ == '__main__':
    if not validate(json.loads(os.environ['NEEDS'])):
        raise SystemExit('Adaptive parity dependencies are incomplete or inconsistent')
    print('Adaptive parity dependencies passed')
