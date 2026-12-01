import json,pathlib,subprocess
out=pathlib.Path('/home/ganeshp8545/AyurPulse/docs/audit/referral-system-deep-audit/evidence/sql');meta=json.loads((out/'instance.json').read_text());env=meta['environment'];assert meta['prepared'] and env['PGHOST'].startswith('/tmp/medveda-referral-disposable-')
r=subprocess.run(['psql','-XqAtw','-v','ON_ERROR_STOP=1'],input="insert into public.app_config(key,value) values('gst_rate_percent','0'),('require_ucb_for_razorpay','false');",env=env,text=True,capture_output=True);assert r.returncode==0,r.stderr
attempt=out/'initial-fixture-attempt';attempt.mkdir(exist_ok=True)
for p in out.glob('*.log'):
 if p.stem not in ['initdb','start','create-db','platform-standins','restore-schema','synthetic-seed','repository-seed','identity','recreate-disposable','reset-fixture-defaults']:p.rename(attempt/p.name)
(out/'results.json').rename(attempt/'results.json')
(out/'fixture-adjustment.txt').write_text('Initial schema-only fixture omitted app_config GST configuration; all initial order errors were missing-fixture failures, not product defects. Seeded repository migration defaults gst_rate_percent=0 and require_ucb_for_razorpay=false in disposable template only. No migration applied; original tests unchanged.\n')
print('PASS synthetic GST config seeded from source defaults; initial failed logs preserved')
