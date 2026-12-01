// Read-only public signing metadata, environment metadata and remote version.
// No private keystore fields, environment values, mutations or build requests.
const fs = require('node:fs');
const path = require('node:path');
const base = '/usr/local/lib/node_modules/eas-cli/build';
const out = path.join(__dirname, 'eas-public-current.json');
if (fs.existsSync(out)) throw Error('Evidence already exists; refusing repeat query.');
const query = `query ApprovedPostCleanupPreflight($appId: String!) {
 app { byId(appId: $appId) {
  id fullName
  builds(offset: 0, limit: 20, filter: {platform: ANDROID}) { id status buildProfile appVersion appBuildVersion createdAt }
  latestAppVersionByPlatformAndApplicationIdentifier(platform: ANDROID, applicationIdentifier: "in.medveda.app") {
   id storeVersion buildVersion
  }
  androidAppCredentials(filter: {applicationIdentifier: "in.medveda.app"}) {
   id applicationIdentifier isLegacy
   androidAppBuildCredentialsList { id name isDefault isLegacy androidKeystore {
    id type keyAlias sha1CertificateFingerprint sha256CertificateFingerprint createdAt updatedAt
   } }
  }
  production: environmentVariables(environment: "production") { name type visibility environments }
  ownerAccount { name
   production: environmentVariables(environment: "production") { name type visibility environments linkedEnvironments(appId: $appId) }
  }
 } }
}`;
fs.writeFileSync(path.join(__dirname, 'eas-public-current.graphql'), query+'\n');
async function main() {
 const Session = require(base+'/user/SessionManager').default;
 const { createGraphqlClient } = require(base+'/commandUtils/context/contextUtils/createGraphqlClient');
 const { withErrorHandlingAsync } = require(base+'/graphql/client');
 const gql = require('/usr/local/lib/node_modules/eas-cli/node_modules/graphql-tag');
 const session = new Session();
 const client = createGraphqlClient({accessToken:session.getAccessToken(), sessionSecret:session.getSessionSecret()});
 const data = await withErrorHandlingAsync(client.query(gql(query), {
  appId:'2d642c70-8ec1-4d7b-a388-2f2f99e8a8df'
 }, {noRetry:true, requestPolicy:'network-only'}).toPromise());
 if (data.app.byId.id !== '2d642c70-8ec1-4d7b-a388-2f2f99e8a8df' ||
     data.app.byId.ownerAccount.name !== 'ganeshp0305') throw Error('Project identity mismatch');
 const result = {observed_at:new Date().toISOString(), private_fields_requested:false,
  remote_writes:0, app:data.app.byId};
 fs.writeFileSync(out, JSON.stringify(result,null,2)+'\n');
 console.log(JSON.stringify(result,null,2));
}
main().catch(e => {
 const result = {observed_at:new Date().toISOString(),status:'UNAVAILABLE_NO_RETRY',
  error_class:e.constructor.name,raw_error_omitted:true,remote_writes:0};
 fs.writeFileSync(out,JSON.stringify(result,null,2)+'\n');
 console.log(JSON.stringify(result));process.exitCode=1;
});
