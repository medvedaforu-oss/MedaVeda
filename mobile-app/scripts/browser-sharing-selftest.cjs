const assert = require('node:assert/strict');
const { load } = require('./ui-harness.cjs');
const links = require('../src/features/question-papers/questionPaperLinks.js');
const id = '11111111-1111-4111-8111-111111111111';
async function run(navigator, failure) {
  const shared = [], copied = [], alerts = [];
  if (navigator?.share) navigator.share = async value => { shared.push(value); if (failure) throw failure; };
  const service = load('mobile-app/src/features/sharing/shareLink.ts', {
    'react-native': { Platform: { OS: 'web' }, Share: { share() { throw Error('React Native web Share must never be called'); } }, Alert: { alert: value => alerts.push(value) } },
    'expo-clipboard': { setStringAsync: async value => copied.push(value) },
  }, { navigator });
  for (const type of ['note', 'quiz']) {
    const url = links.contentShareUrl(type, id);
    await service.shareLink('MedVeda', links.contentShareMessage(type, id, 'Title'), url);
  }
  return { shared, copied, alerts };
}
(async () => {
  const supported = await run({ share() {} });
  assert.equal(supported.shared.length, 2, 'supported browsers must use the Web Share API');
  assert.equal(supported.alerts.length, 0);
  for (const [index, type] of ['note', 'quiz'].entries()) {
    assert.equal(supported.shared[index].url, links.contentShareUrl(type, id));
    assert.match(supported.shared[index].text, /Title/);
    assert.deepEqual(Object.keys(supported.shared[index]).sort(), ['text', 'title', 'url']);
  }
  for (const browser of [undefined, {}, { canShare: () => false, share() {} }]) {
    const result = await run(browser);
    assert.equal(result.copied.length, 2, 'unsupported browsers copy the canonical link');
  }
  const cancelled = await run({ share() {} }, Object.assign(new Error('cancel'), { name: 'AbortError' }));
  assert.equal(cancelled.alerts.length, 0); assert.equal(cancelled.copied.length, 0);
  const blocked = await run({ share() {} }, Object.assign(new Error('policy'), { name: 'NotAllowedError' }));
  assert.equal(blocked.copied.length, 2, 'browser policy denial offers clipboard recovery');
  console.log('PASS browser Note/Quiz Web Share payloads, unsupported APIs, policy denial and cancellation');
})().catch(error => { console.error(error); process.exitCode = 1; });
