// Uses installed EAS auth/client with a public-only credential projection.
// Intentionally never imports AndroidKeystoreFragment (contains private material).
const fs = require('node:fs');
const path = require('node:path');
const base = '/usr/local/lib/node_modules/eas-cli/build';
const SessionManager = require(base+'/user/SessionManager').default;
const {createGraphqlClient} = require(base+'/commandUtils/context/contextUtils/createGraphqlClient');
const {withErrorHandlingAsync} = require(base+'/graphql/client');
const gql = require('/usr/local/lib/node_modules/eas-cli/node_modules/graphql-tag');
const projectId='2d642c70-8ec1-4d7b-a388-2f2f99e8a8df';
const root='/home/ganeshp8545/AyurPulse/mobile-app';
const out=__dirname;
if(fs.existsSync(path.join(out,'eas-public-evidence.json'))) {
  throw Error('Approved public evidence collection already recorded; no repeat query.');
}
const config=JSON.parse(fs.readFileSync(path.join(root,'eas.json'),'utf8'));
const names=['EXPO_PUBLIC_SUPABASE_URL','EXPO_PUBLIC_SUPABASE_ANON_KEY',
  'MEDVEDA_PAYMENT_PROVIDER','MEDVEDA_BUILD_TARGET','MEDVEDA_DISTRIBUTION',
  'MEDVEDA_NONPLAY_TEST_ENVIRONMENT','GOOGLE_SERVICES_JSON'];
const query = `query OwnerApprovedPublicAndroidEvidence($appId:String!, $names:[String!]) {
  app { byId(appId:$appId) {
    id fullName
    androidAppCredentials(filter:{applicationIdentifier:"in.medveda.app"}) {
      id applicationIdentifier isLegacy
      androidAppBuildCredentialsList { id name isDefault isLegacy androidKeystore {
        id type keyAlias sha1CertificateFingerprint sha256CertificateFingerprint createdAt updatedAt
      } }
    }
    production:environmentVariables(environment:"production") {name type visibility environments}
    preview:environmentVariables(environment:"preview") {name type visibility environments}
    productionPublic:environmentVariables(environment:"production",filterNames:$names) {name type visibility value}
    previewPublic:environmentVariables(environment:"preview",filterNames:$names) {name type visibility value}
    ownerAccount {name
      production:environmentVariables(environment:"production") {name type visibility environments linkedEnvironments(appId:$appId)}
      preview:environmentVariables(environment:"preview") {name type visibility environments linkedEnvironments(appId:$appId)}
      productionPublic:environmentVariables(environment:"production",filterNames:$names) {name type visibility value}
      previewPublic:environmentVariables(environment:"preview",filterNames:$names) {name type visibility value}
    }
  } }
}`;
fs.writeFileSync(path.join(out,'eas-public-query.graphql'),query+'\n');
async function main(){
  const session=new SessionManager();
  const auth={accessToken:session.getAccessToken(),sessionSecret:session.getSessionSecret()};
  if(!auth.accessToken && !auth.sessionSecret) throw Error('Existing EAS session unavailable');
  const client=createGraphqlClient(auth);
  const data=await withErrorHandlingAsync(client.query(gql(query),{appId:projectId,names},{noRetry:true,requestPolicy:'network-only'}).toPromise());
  const app=data.app.byId;
  if(app.id!==projectId || app.ownerAccount.name!=='ganeshp0305') throw Error('Project owner mismatch');
  const result={observed_at:new Date().toISOString(),project:{id:app.id,fullName:app.fullName,owner:app.ownerAccount.name},
    credential_query_private_fields_requested:false,private_signing_material_downloaded:false,
    credentials:app.androidAppCredentials,environments:{}};
  for(const [environment,profileName] of [['production','play-billing-production'],['preview','preview']]){
    const profile=config.build[profileName];
    const remotePublic=[...app.ownerAccount[environment+'Public'],...app[environment+'Public']];
    const values=Object.fromEntries(remotePublic.filter(x=>x.value!==null).map(x=>[x.name,x.value]));
    const effective={...values,...profile.env};
    const metadata=[...app.ownerAccount[environment].map(x=>({...x,source:'account'})),...app[environment].map(x=>({...x,source:'project'}))];
    const forbidden=metadata.filter(x=>/^(?:EXPO_PUBLIC_)?(?:RAZORPAY_|SUPABASE_SERVICE_ROLE_KEY$|SUPABASE_SECRET_KEY$|GOOGLE_PLAY_SERVICE_ACCOUNT)/.test(x.name));
    const google=remotePublic.filter(x=>x.name==='GOOGLE_SERVICES_JSON');
    const local=path.join(root,'google-services.json');
    let firebase={local_file_present:fs.existsSync(local),remote_file_variable_present:google.length>0,
      remote_file_content_inspected:false};
    if(fs.existsSync(local)){
      const association=require(path.join(root,'scripts/firebase-config.cjs')).validateFirebaseConfig(local,'in.medveda.app');
      firebase={...firebase,local_package:association.packageName,local_project:association.projectId,local_validation:'PASS'};
    }
    result.environments[environment]={profile:profileName,selected_environment:profile.environment||'preview',
      project_variables:app[environment],account_variables:app.ownerAccount[environment],
      public_input_checks:{supabase_url_matches_approved_project:effective.EXPO_PUBLIC_SUPABASE_URL===config.build['play-billing-production'].env.EXPO_PUBLIC_SUPABASE_URL,
      publishable_key_matches_profile:effective.EXPO_PUBLIC_SUPABASE_ANON_KEY===profile.env.EXPO_PUBLIC_SUPABASE_ANON_KEY,
      publishable_key_format_valid:effective.EXPO_PUBLIC_SUPABASE_ANON_KEY?.startsWith('sb_publishable_')===true,
      provider:effective.MEDVEDA_PAYMENT_PROVIDER||'razorpay',build_target:effective.MEDVEDA_BUILD_TARGET||'production',
      distribution:effective.MEDVEDA_DISTRIBUTION||'standard',
      forbidden_variable_names:forbidden.map(x=>x.name),
      nonplay_test_environment_present:!!effective.MEDVEDA_NONPLAY_TEST_ENVIRONMENT},firebase};
  }
  fs.writeFileSync(path.join(out,'eas-public-evidence.json'),JSON.stringify(result,null,2)+'\n');
  console.log(JSON.stringify(result,null,2));
}
main().catch(e=>{
  const result={status:'UNAVAILABLE_NO_RETRY',error_class:e.constructor.name,raw_error_omitted:true,observed_at:new Date().toISOString()};
  fs.writeFileSync(path.join(out,'eas-public-evidence.json'),JSON.stringify(result,null,2)+'\n');
  console.log(JSON.stringify(result)); process.exitCode=1;
});
