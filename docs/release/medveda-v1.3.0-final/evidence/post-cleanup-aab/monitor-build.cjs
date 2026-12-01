// Monitors one existing build. This script has no build-creation or mutation call.
const fs = require('node:fs');
const path = require('node:path');
const base = '/usr/local/lib/node_modules/eas-cli';
const Session = require(base+'/build/user/SessionManager').default;
const {createGraphqlClient} = require(base+'/build/commandUtils/context/contextUtils/createGraphqlClient');
const {withErrorHandlingAsync} = require(base+'/build/graphql/client');
const gql = require(base+'/node_modules/graphql-tag');
const query = `query ApprovedSingleBuildStatus($id: ID!) {
 builds { byId(buildId: $id) {
  id status platform buildProfile appIdentifier appVersion appBuildVersion
  createdAt updatedAt completedAt queuePosition estimatedWaitTimeLeftSeconds
  app { id slug ownerAccount { name } }
  error { errorCode message docsUrl }
  artifacts { buildUrl applicationArchiveUrl buildArtifactsUrl }
  logFiles metrics { buildWaitTime buildQueueTime buildDuration }
 } }
}`;
async function main() {
 const id = process.argv[2];
 if (!/^[0-9a-f-]{36}$/.test(id || '')) throw Error('Exact existing build ID required');
 const session = new Session();
 const client = createGraphqlClient({accessToken:session.getAccessToken(),sessionSecret:session.getSessionSecret()});
 const directory = path.join(__dirname,'build-status'); fs.mkdirSync(directory,{recursive:true});
 while (true) {
  const data = await withErrorHandlingAsync(client.query(gql(query),{id},
    {noRetry:true,requestPolicy:'network-only'}).toPromise());
  const b = data.builds.byId;
  if (b.id !== id || b.app.id !== '2d642c70-8ec1-4d7b-a388-2f2f99e8a8df') throw Error('Build identity mismatch');
  const observed = new Date().toISOString();
  const result = {observed_at:observed,build:b};
  fs.writeFileSync(path.join(directory,observed.replace(/[:.]/g,'-')+'.json'),JSON.stringify(result,null,2)+'\n',{flag:'wx'});
  fs.writeFileSync(path.join(__dirname,'build-latest.json'),JSON.stringify(result,null,2)+'\n');
  console.log(JSON.stringify({observed_at:observed,id:b.id,status:b.status,profile:b.buildProfile,
    version:b.appVersion,code:b.appBuildVersion,queue_position:b.queuePosition,error:b.error}));
  if (['FINISHED','ERRORED','CANCELED'].includes(b.status)) break;
  await new Promise(resolve=>setTimeout(resolve,45000));
 }
}
main().catch(e=>{console.error(e.constructor.name,e.message);process.exitCode=1;});
