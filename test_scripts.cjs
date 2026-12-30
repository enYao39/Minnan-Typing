// Run with Node.js and jsdom installed. Exercises the bundled offline page.
const assert = require('node:assert/strict');
const {readFileSync} = require('node:fs');
const {JSDOM} = require('jsdom');

const html = readFileSync(__dirname + '/docs/index.html', 'utf8');
function load(preference) {
  return new JSDOM(html, {
    url: 'https://example.test/', runScripts: 'dangerously',
    beforeParse(window) {
      window.matchMedia = () => ({matches: false});
      if (preference) window.localStorage.setItem('e3.simplified', preference);
    }
  }).window;
}
const window = load();
const document = window.document;
const get = id => document.getElementById(id);
const click = id => get(id).click();
const text = id => get(id).textContent;
const first = () => document.querySelector('.choice span').textContent;
function type(keys) {
  get('raw').value = keys;
  get('raw').dispatchEvent(new window.Event('input'));
}

assert.equal(get('article').selectedOptions[0].text, '北風佮日頭');
click('withWords');
type('ouzivkaupaihcukaylivdtsaazia');
click('space');
const remaining = get('raw').value;
click('simplifiedMode');
assert.equal(get('raw').value, remaining);
assert.equal(get('article').selectedOptions[0].text, '北风佮日头');
assert.ok(document.querySelector('.glyph.current, .glyph.queued'));
while (get('raw').value) {
  const before = get('raw').value;
  click('space');
  assert.notEqual(get('raw').value, before);
}
assert.equal(text('committed'), '有一工北风佮日头相争');
assert.equal(get('storyNext').disabled, false);
click('traditional');
assert.equal(text('committed'), '有一工北風佮日頭相爭');
assert.equal(get('storyNext').disabled, false);
click('han');
type('lyqkzdyplu');
assert.equal(first(), '來去');
click('simplifiedMode');
assert.equal(first(), '来去');
click('space');
assert.equal(first(), '食饭');
click('space');
assert.equal(text('committed'), '来去食饭');
click('traditional');
assert.equal(text('committed'), '來去食飯');
click('undo');
assert.equal(get('raw').value, 'zdyplu');
click('simplifiedMode');
assert.equal(text('committed'), '来去');
assert.equal(text('result'), 'tsiah-perng');
click('story');
assert.equal(text('committed'), '有一工北风佮日头相争');
assert.equal(get('storyNext').disabled, false);
click('han');
type('ty');
const candidates = [];
for (;;) {
  for (const word of document.querySelectorAll('.choice span')) candidates.push(word.textContent);
  if (get('nextPage').disabled) break;
  click('nextPage');
}
assert.equal(candidates.filter(word => word === '台').length, 1);
assert.equal(candidates.length, new Set(candidates).size);
const restarted = load(window.localStorage.getItem('e3.simplified'));
assert.equal(restarted.document.querySelector('#article option').text, '北风佮日头');
restarted.close();
window.close();
console.log('Script switching passed');
