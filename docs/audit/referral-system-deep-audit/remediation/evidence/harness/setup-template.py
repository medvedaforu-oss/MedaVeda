import json,subprocess,pathlib
out=pathlib.Path(__file__).resolve().parents[1]
env=json.loads((out/'sql/instance.json').read_text())['environment']
assert env['PGHOST']=='/tmp/medveda-referral-disposable-p7k9s9zf/socket'
r=subprocess.run(['psql','-XqAtw','-v','ON_ERROR_STOP=1','-d','postgres'],input='create database ap_ci_referral_remediation_template template ap_ci_referral_template;',env=env,text=True,capture_output=True)
(out/'sql/setup-template.log').write_text(r.stdout+r.stderr)
assert r.returncode==0,r.stderr
print('PASS separate synthetic remediation template cloned; owner DB untouched')
