const assert = require('node:assert/strict');
const fs = require('node:fs');
const {load, jsx, nodes} = require('./ui-harness.cjs');
const inventory = load('mobile-app/src/constants/privacyInventory.ts', {}).PRIVACY_INVENTORY;
const legal = load('mobile-app/src/constants/legal.ts', {});
const expected = 'Google Play production releases use Google Play Billing for digital Notes. Applicable non-Play releases use Razorpay.';
for (const screen of ['privacy/PrivacyScreen', 'terms/TermsScreen']) {
  const mocks = {
    react: {}, 'react/jsx-runtime': jsx,
    'react-native': {ScrollView:'ScrollView', View:'View', Text:'Text', StyleSheet:{create:x=>x}},
    '../../config/paymentProvider': {paymentProvider:'play'},
    '../../constants/privacyInventory': {PRIVACY_INVENTORY:inventory},
    '../../components/WebLink': {default:'Link'}, '../../constants/legal':legal,
    '../../theme/colors': {COLORS:{}}, '../../theme/fonts': {FONT:{}}, '../../theme/spacing':{SPACING:{}},
  };
  const Screen = load('mobile-app/src/screens/'+screen+'.tsx', mocks).default;
  const text = nodes(Screen()).filter(n=>n.type==='Text').map(n=>n.props.children).flat(Infinity).join(' ');
  assert.ok(text.includes(expected), screen+' must disclose production Play and non-Play routes');
  assert.ok(!/limited to dedicated testing|Standard Android builds use Razorpay/.test(text));
}
const google = inventory.find(r=>r.category==='Google Play');
const razorpay = inventory.find(r=>r.category==='Razorpay');
assert.ok(google.purpose.includes('Google Play Billing in applicable releases'));
assert.ok(razorpay.purpose.includes('applicable non-Play payments'));
for (const page of ['privacy-policy','terms','download']) {
  const source=fs.readFileSync('website/_src/pages/'+page+'.html','utf8');
  const generated=fs.readFileSync('website/'+page+'.html','utf8');
  assert.ok(!/limited to dedicated testing builds/.test(source+generated),page+' has stale testing-only disclosure');
  // Layout expands tokens such as {{SUPPORT_EMAIL}}; literal body fragments
  // must survive in their original order in the generated public page.
  let cursor=0;
  for(const fragment of source.replace(/^<!--META\s*[\s\S]*?-->\s*/,'').split(/\{\{[^}]+\}\}/)) {
    const index=generated.indexOf(fragment,cursor);
    assert.ok(index>=0,page+' generated body differs from source');
    cursor=index+fragment.length;
  }
  if(page==='terms')assert.ok(source.includes(expected));
  if(page==='privacy-policy') {
    assert.ok(source.includes(google.purpose));assert.ok(source.includes(razorpay.purpose));
  }
}
console.log('PASS rendered Privacy/Terms, distribution-specific provider disclosures, privacy inventory and three generated website pages');
