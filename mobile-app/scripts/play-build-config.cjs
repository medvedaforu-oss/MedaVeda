const { build } = require('../eas.json');

function assertPlayBuild(env) {
  const profiles = ['play-billing-testing', 'play-billing-production'];
  const play = env.MEDVEDA_PAYMENT_PROVIDER === 'play' ||
    ['google-play-testing', 'google-play-production'].includes(env.MEDVEDA_DISTRIBUTION) ||
    profiles.includes(env.EAS_BUILD_PROFILE);
  if (!play) return false;
  const profile = env.MEDVEDA_DISTRIBUTION === 'google-play-production'
    ? 'play-billing-production' : 'play-billing-testing';
  const expected = build[profile].env;
  if (Object.entries(expected).some(([key, value]) => env[key] !== value) ||
      (env.EAS_BUILD_PROFILE && env.EAS_BUILD_PROFILE !== profile) ||
      (env.EAS_BUILD_PLATFORM && env.EAS_BUILD_PLATFORM !== 'android') ||
      env.MEDVEDA_NONPLAY_TEST_ENVIRONMENT ||
      Object.entries(env).some(([key,value]) => value && /^(?:EXPO_PUBLIC_)?(?:RAZORPAY_|SUPABASE_SERVICE_ROLE_KEY$|SUPABASE_SECRET_KEY$|GOOGLE_PLAY_SERVICE_ACCOUNT)/.test(key))) {
    throw new Error('Play Billing requires the exact production or isolated testing configuration and public credentials only.');
  }
  return true;
}
module.exports = { assertPlayBuild };
