from pathlib import Path
import json
import yaml
class Loader(yaml.SafeLoader): pass
Loader.add_multi_constructor('!', lambda loader, suffix, node: {suffix:loader.construct_scalar(node)})
root=Path(__file__).resolve().parents[1]
t=yaml.load((root/'template.yaml').read_text(),Loader=Loader)
r=t['Resources']; a=r['ResumeApi']['Properties']['Auth']; f=r['ResumeFunction']['Properties']; d=r['ResumeTable']['Properties']
assert a['ApiKeyRequired'] is True
assert a['UsagePlan']['Throttle']['RateLimit']>0
assert {x['KeyType'] for x in d['KeySchema']}=={'HASH','RANGE'}
assert f['Events']['GetSection']['Properties']['Path']=='/resume/{section}'
assert (root/f['CodeUri']/'handler.py').exists()
assert set(json.loads((root/'src/resume.json').read_text()))=={'personal','experience','education','skills'}
print('PASS: template structure, API key, throttling, table keys, route, handler and JSON checks')
