// Focused read-only build quota query; omits unrelated detailed usage/invoice queries.
const fs = require('node:fs');
const base = '/usr/local/lib/node_modules/eas-cli';
const Session = require(base+'/build/user/SessionManager').default;
const {createGraphqlClient} = require(base+'/build/commandUtils/context/contextUtils/createGraphqlClient');
const {withErrorHandlingAsync} = require(base+'/build/graphql/client');
const gql = require(base+'/node_modules/graphql-tag');
const query = `query ApprovedBuildQuota($date: DateTime!) {
 account { byName(accountName: "ganeshp0305") {
  id name subscription { name recurringCents }
  usageMetrics { EAS_BUILD: byBillingPeriod(date: $date, service: BUILDS) {
   billingPeriod { start end }
   planMetrics { serviceMetric metricType value limit platformBreakdown { android { value limit } ios { value limit } } }
   overageMetrics { serviceMetric metricType value totalCost }
   totalCost
  } }
 } }
}`;
async function main() {
 const session = new Session();
 const client = createGraphqlClient({accessToken:session.getAccessToken(),sessionSecret:session.getSessionSecret()});
 const data = await withErrorHandlingAsync(client.query(gql(query),{date:new Date().toISOString()},
   {noRetry:true,requestPolicy:'network-only'}).toPromise());
 const result = {observed_at:new Date().toISOString(),read_only:true,...data};
 fs.writeFileSync(__dirname+'/eas-build-quota-focused.json',JSON.stringify(result,null,2)+'\n',{flag:'wx'});
 console.log(JSON.stringify(result,null,2));
}
main().catch(e=>{console.error(e.constructor.name, e.message);process.exitCode=1;});
