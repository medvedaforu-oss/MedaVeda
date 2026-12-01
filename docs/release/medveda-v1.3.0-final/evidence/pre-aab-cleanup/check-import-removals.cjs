// Local, non-mutating comparison using the installed application compiler.
const fs = require('node:fs');
const path = require('node:path');
const crypto = require('node:crypto');
const root = path.resolve(__dirname, '../../../../..');
const mobile = path.join(root, 'mobile-app');
const babel = require(path.join(mobile, 'node_modules/@babel/core'));
const ts = require(path.join(mobile, 'node_modules/typescript'));
const generate = require(path.join(mobile, 'node_modules/@babel/generator')).default;
const names = ['ContinueLearningCard', 'GradientBackground', 'Skeleton', 'ProgressRing', 'StreakBadge', 'OptionCard', 'YearCard'];
const hash = value => crypto.createHash('sha256').update(value).digest('hex');
const results = [];
function normalize(code) {
  const ast = babel.parseSync(code, {configFile: false, babelrc: false});
  for (const node of ast.program.body) {
    if (node.type === 'ImportDeclaration' && node.source.value === 'react') {
      node.specifiers = node.specifiers.filter(s => !(s.type === 'ImportDefaultSpecifier' && s.local.name === 'React'));
      if (!node.specifiers.length) throw Error('React module edge would be removed');
    }
  }
  return generate(ast, {comments: false, compact: true}).code;
}
for (const name of names) {
  const file = `mobile-app/src/components/${name}.tsx`;
  const filename = path.join(root, file);
  const current = fs.readFileSync(filename, 'utf8');
  // Supports verification before or after the import-only cleanup without a
  // source backup: reconstruct only the single redundant import specifier.
  const before = current.includes('import React, {') ? current : current.replace(/^import \{/, 'import React, {');
  const after = before.replace('import React, {', 'import {');
  if (before === after) throw Error(`Missing expected import: ${file}`);
  const ast = ts.createSourceFile(file, before, ts.ScriptTarget.Latest, true, ts.ScriptKind.TSX);
  let references = 0;
  function visit(node) {
    if (ts.isImportDeclaration(node)) return;
    if (ts.isIdentifier(node) && node.text === 'React') references++;
    ts.forEachChild(node, visit);
  }
  visit(ast);
  if (references) throw Error(`React reference remains: ${file}`);
  const comparisons = [];
  for (const platform of ['android', 'ios', 'web']) {
    for (const development of [false, true]) {
      const options = {filename, cwd: mobile, envName: development ? 'development' : 'production',
        caller: {name: 'metro', platform, isDev: development, isServer: false,
          supportsStaticESM: true, supportsDynamicImport: true, supportsExportNamespaceFrom: true},
        sourceMaps: false, comments: false};
      const a = babel.transformSync(before, options).code;
      const b = babel.transformSync(after, options).code;
      const normalizedBefore = normalize(a), normalizedAfter = normalize(b);
      comparisons.push({platform, development, identical_except_unused_default_binding: normalizedBefore === normalizedAfter,
        before_sha256: hash(a), after_sha256: hash(b), normalized_sha256: hash(normalizedBefore)});
      if (normalizedBefore !== normalizedAfter) throw Error(`Unexpected compiler output difference: ${file} ${platform} ${development}`);
    }
  }
  results.push({file, classification: 'SAFE TO REMOVE', symbol: 'React default import binding only',
    non_import_identifier_references: references, retained_react_named_import: true,
    bytes_removed: Buffer.byteLength(before) - Buffer.byteLength(after),
    before_sha256: hash(before), after_sha256: hash(after), comparisons});
}
fs.writeFileSync(path.join(__dirname, 'import-removal-proof.json'), JSON.stringify({
  scope: 'Single-file compiler equivalence, not full Metro export or native compilation',
  babel_version: babel.version, results}, null, 2) + '\n');
console.log(`PASS ${results.length} unused bindings, ${results.length * 6} installed Expo/Babel comparisons identical except removed unused default import`);
