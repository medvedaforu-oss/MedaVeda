import subprocess,json,os,time,sys
from pathlib import Path
E=Path(__file__).resolve().parent;R=E.parents[3]
env={k:os.environ[k] for k in ['PATH','HOME','LANG','DENO_DIR'] if k in os.environ};env.update(EXPO_NO_DOTENV='1',CI='1',DENO_NO_UPDATE_CHECK='1')
mode=sys.argv[1];out=E/mode;out.mkdir(exist_ok=False);records=[]
def run(name,cmd,cwd=R):
 t=time.monotonic();r=subprocess.run(cmd,cwd=cwd,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,timeout=300);(out/(name+'.log')).write_text(r.stdout);records.append(dict(name=name,command=cmd,cwd=str(cwd),exit=r.returncode,seconds=round(time.monotonic()-t,2)));(out/'results.json').write_text(json.dumps(records,indent=2)+'\n');print(name,r.returncode,flush=True)
 if r.returncode:print(r.stdout[-1500:])
if mode.startswith('reruns'):
 run('closed-testing',['node','mobile-app/scripts/closed-testing-selftest.cjs'])
 run('build-inputs',['node','mobile-app/scripts/play-billing-tests/build-inputs.cjs'])
 run('runner-guards',['python3','supabase/tests/play_prepared_runner_test.py'])
 run('website-catalog',['node','website/scripts/question-paper-catalog-selftest.mjs'])
 run('website-papers',['node','website/scripts/question-paper-selftest.cjs'])
elif mode.startswith('independent-probes'):run('probes',['node',str(E/'independent-probes.cjs')])
elif mode.startswith('decode-artifact'):run('decode-manifest',['python3',str(E/'decode-aab-manifest.py')])
elif mode=='artifact-dependencies':
 run('aab-inspection',['python3','mobile-app/scripts/inspect-android-bundle.py','build/medveda-remediation-20261126/MedVeda-1.2.3-17-remediation.aab','--output',str(out/'aab-inspection.json'),'--manifest','docs/audit/billing-remediation-20261126/native-manifest.xml','--release-config','docs/audit/billing-remediation-20261126/resolved-play-config.json','--play-testing','--expect-optimized'])
 run('aab-elf-config',['python3','build/medveda-remediation-20261126/verify-artifact.py','build/medveda-remediation-20261126/MedVeda-1.2.3-17-remediation.aab','docs/audit/billing-remediation-20261126/native-manifest.xml',str(out/'aab-extra.json')])
 run('jar-signature',['jarsigner','-verify','build/medveda-remediation-20261126/MedVeda-1.2.3-17-remediation.aab'])
 run('signer',['keytool','-printcert','-jarfile','build/medveda-remediation-20261126/MedVeda-1.2.3-17-remediation.aab'])
 for folder in ['mobile-app','admin-panel','tooling']:
  run(folder+'-npm-audit-offline',['npm','audit','--offline','--ignore-scripts','--package-lock-only','--json'],R/folder)
 run('diff-check',['git','diff','--check'])
