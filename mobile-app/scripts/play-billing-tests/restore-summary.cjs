const assert = require('node:assert/strict');
const { harness, load, jsx, nodes, tick } = require('../ui-harness.cjs');
function setup() {
  const h = harness();
  const s = { owner: 'owner', epoch: 0, loads: 0, calls: 0, destination: null };
  const refresh = () => s.loads++;
  s.reply = async () => ({ confirmed: 0, pending: 0, failed: 0, skipped: 0, recoverableErrors: 0 });
  const mocks = {
    react: h.react, 'react/jsx-runtime': jsx,
    'react-native': { View: 'View', Text: 'Text', FlatList: 'List', ActivityIndicator: 'Spinner', StyleSheet: { create: x => x } },
    '@react-navigation/native': { useFocusEffect: fn => h.react.useEffect(fn, [fn]), useNavigation: () => ({ navigate: name => s.destination = name }) },
    '../../hooks/usePurchaseResource': { __esModule: true, default: () => ({ value: [], loading: false, error: null, refresh }) },
    '../../services/authState': { getCurrentUser: () => ({ id: s.owner }), getAuthEpoch: () => s.epoch },
    '../../services/purchaseNavigation': {fetchPurchaseDestinations:async()=>{throw Error('Unexpected navigation');}},
    '../../services/purchasesService': {}, '../../services/paymentService': {},
    '../../config/paymentProvider': { paymentProvider: 'play' },
    '../../services/playBillingService': { restorePlayPurchases: async () => { s.calls++; return s.reply(); } },
  };
  for (const name of ['EmptyState','ErrorState','BottomNav','CustomButton']) mocks['../../components/' + name] = { __esModule: true, default: name };
  for (const [file,key] of [['colors','COLORS'],['fonts','FONT'],['spacing','SPACING'],['radius','RADIUS'],['shadows','SHADOW']]) mocks['../../theme/' + file] = { [key]: {} };
  const Screen = load('mobile-app/src/screens/purchases/MyPurchasesScreen.tsx', mocks).default;
  s.render = () => h.render(Screen); s.text = () => JSON.stringify(s.render()); s.close = () => h.unmount();
  return s;
}
(async () => {
  let count = 0;
  for (const [summary, expected, retry] of [
    [{ confirmed: 0 }, /No Google Play purchases waiting/, false],
    [{ confirmed: 1 }, /Purchase verified/, false],
    [{ pending: 1 }, /awaiting confirmation.*do not pay again/, true],
    [{ failed: 1 }, /needs review.*before paying again/, true],
    [{ pending: 1, recoverableErrors: 1 }, /recovery is unavailable.*do not pay again/, true],
  ]) {
    const s = setup(); s.reply = async () => ({ confirmed: 0, pending: 0, failed: 0, recoverableErrors: 0, ...summary });
    s.render(); await tick(); assert.match(s.text(), expected);
    const buttons = nodes(s.render()).filter(n => n.type === 'CustomButton');
    assert.equal(buttons.length, 2);
    assert.equal(s.loads, 2, "Every restore refreshes pending/failed status as well as grants");
    if (retry) {
      buttons.find(n => n.props.title === 'Contact support').props.onPress(); assert.equal(s.destination, 'Contact');
      buttons.find(n => n.props.title === 'Retry Play restore').props.onPress(); s.render(); await tick(); assert.equal(s.calls, 2);
    }
    s.close(); count++;
  }
  const s = setup(); s.reply = async () => { throw Error('native unavailable'); };
  s.render(); await tick(); assert.match(s.text(), /recovery is unavailable/); s.close(); count++;
  for (const changed of ['account','epoch','unmount']) {
    const s = setup(); let resolve; s.reply = () => new Promise(r => resolve = r);
    s.render(); await tick();
    if (changed === 'account') s.owner = 'other';
    if (changed === 'epoch') s.epoch++;
    if (changed === 'unmount') s.close();
    resolve({ confirmed: 1, pending: 0, failed: 0, recoverableErrors: 0 }); await tick();
    assert.equal(s.loads, 1); if (changed !== 'unmount') { assert.doesNotMatch(s.text(), /Purchase verified/); s.close(); }
    count++;
  }
  console.log(`PASS ${count} actual restore-screen verified/empty/pending/error/retry/support and account/epoch/unmount cases`);
})().catch(error => { console.error(error); process.exitCode = 1; });
