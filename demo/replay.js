// SPDX-License-Identifier: Apache-2.0
// This file is part of Anabranch Core and is licensed under Apache-2.0 (see LICENSE and NOTICE).
// Displays Java-generated records. No selection algorithm runs in the browser.
const lang = document.documentElement.lang.startsWith('en') ? 'en' : 'zh';
const words = lang === 'en' ? {
  play: 'Play', pause: 'Pause', yes: 'Yes', no: 'Excluded', step: 'Step',
  selected: 'Select mirror', retry: 'Retry the same source', switch: 'Switch source', disable: 'Disable source',
  failed: 'The trace could not be verified. Reload the page, or inspect the linked source records below.',
  attempt: 'Attempt', chunk: 'Chunk', stop: 'Replay paused'
} : {
  play: '播放', pause: '暂停', yes: '是', no: '已排除', step: '步骤',
  selected: '选择镜像', retry: '原地重试', switch: '切换来源', disable: '禁用来源',
  failed: '轨迹未能通过校验。请重新载入，或阅读下方链接中的源码与固定记录。',
  attempt: '尝试', chunk: '分块', stop: '回放已暂停'
};
const byId = id => document.getElementById(id);
const scenarioSelect = byId('scenario');
const policySelect = byId('policy');
const position = byId('position');
let scenarios = [];
let scenario;
let frameIndex = 0;
let timer = null;
const languageLink = byId('language');
function languageUrl() {
  const target = new URL(lang === 'en' ? '/' : '/en/', location.origin);
  target.search = location.search;
  target.hash = location.hash;
  languageLink.href = target.href;
}
languageUrl();
const frames = () => scenario.runs[policySelect.value];
function stop() {
  if (timer !== null) clearInterval(timer);
  timer = null;
  byId('play').textContent = words.play;
  byId('play').setAttribute('aria-pressed', 'false');
}
function setUrl() {
  const url = new URL(location.href);
  url.searchParams.set('scenario', scenario.id);
  url.searchParams.set('policy', policySelect.value);
  url.searchParams.set('step', String(frameIndex + 1));
  history.replaceState(null, '', url);
  languageUrl();
}
function element(tag, text, className = '') {
  const item = document.createElement(tag);
  if (text !== undefined) item.textContent = String(text);
  if (className) item.className = className;
  return item;
}
function render(updateUrl = true) {
  const records = frames();
  const frame = records[frameIndex];
  position.max = String(records.length - 1);
  position.value = String(frameIndex);
  position.setAttribute('aria-valuetext', words.step + ' ' + (frameIndex + 1) + ' / ' + records.length);
  byId('step-count').textContent = (frameIndex + 1) + ' / ' + records.length;
  byId('scenario-description').textContent = scenario.description[lang];
  byId('call-kind').textContent = frame.operation === 'failure' ? 'Policy.onFailure' : 'Policy.pick';
  byId('previous').disabled = frameIndex === 0;
  byId('next').disabled = frameIndex === records.length - 1;
  const rows = frame.inputs.map(input => {
    const selected = input.id === frame.output.source;
    const row = element('tr', undefined, 'source-' + input.id + (selected ? ' selected' : '') + (!input.candidate ? ' excluded' : ''));
    const name = element('td');
    name.append(element('span', input.id, 'mirror'));
    row.append(name);
    const values = [input.weight, input.emaBytesPerSec / 1048576, input.inFlight, input.consecutiveFailures, input.candidate ? words.yes : words.no];
    values.forEach((value, index) => row.append(element('td', value, index === 4 && !input.candidate ? 'candidate-no' : '')));
    return row;
  });
  byId('sources').replaceChildren(...rows);
  const badge = byId('result-source');
  badge.textContent = frame.output.source;
  badge.className = 'source-badge source-' + frame.output.source;
  byId('chunk-label').textContent = words.chunk + ' ' + (frame.chunk.index + 1) + '\n' +
    frame.chunk.start.toLocaleString(lang) + '–' + frame.chunk.endInclusive.toLocaleString(lang);
  const decision = {RETRY_SAME: words.retry, SWITCH_SOURCE: words.switch, DISABLE_SOURCE: words.disable}[frame.output.decision];
  byId('result-label').textContent = decision ? decision + ' · ' + words.attempt + ' ' + frame.attempt : words.selected + ' ' + frame.output.source;
  byId('reason').textContent = frame.reason[lang];
  byId('next-input').textContent = frame.nextInput[lang];
  byId('timeline').replaceChildren(...records.map((record, index) => {
    const button = element('button', undefined, 'source-' + record.output.source);
    button.type = 'button';
    button.append(element('span', words.step + ' ' + (index + 1)));
    button.append(element('strong', record.output.source));
    if (index === frameIndex) button.setAttribute('aria-current', 'step');
    const result = record.output.decision || record.output.source;
    button.setAttribute('aria-label', words.step + ' ' + (index + 1) + ': ' + result);
    button.addEventListener('click', () => { stop(); frameIndex = index; render(); });
    return button;
  }));
  document.documentElement.dataset.scenario = scenario.id;
  document.documentElement.dataset.policy = policySelect.value;
  document.documentElement.dataset.frame = String(frameIndex + 1);
  if (updateUrl) setUrl();
}
function choose() {
  stop();
  scenario = scenarios.find(item => item.id === scenarioSelect.value);
  frameIndex = 0;
  render();
}
scenarioSelect.addEventListener('change', choose);
policySelect.addEventListener('change', choose);
byId('previous').addEventListener('click', () => { stop(); frameIndex = Math.max(0, frameIndex - 1); render(); });
byId('next').addEventListener('click', () => { stop(); frameIndex = Math.min(frames().length - 1, frameIndex + 1); render(); });
byId('reset').addEventListener('click', () => { stop(); frameIndex = 0; render(); });
position.addEventListener('input', () => { stop(); frameIndex = Number(position.value); render(); });
byId('play').addEventListener('click', () => {
  if (timer !== null) { stop(); return; }
  if (frameIndex === frames().length - 1) { frameIndex = 0; render(); }
  byId('play').textContent = words.pause;
  byId('play').setAttribute('aria-pressed', 'true');
  timer = setInterval(() => {
    frameIndex = Math.min(frames().length - 1, frameIndex + 1);
    render();
    if (frameIndex === frames().length - 1) stop();
  }, 1000);
});
document.addEventListener('visibilitychange', () => { if (document.hidden) stop(); });
addEventListener('pagehide', stop);

async function loadTrace() {
  const controller = new AbortController();
  const deadline = Date.now() + 8000;
  const timeout = setTimeout(() => controller.abort(), 8000);
  let reader;
  try {
    const response = await fetch('/traces.json', {signal: controller.signal, credentials: 'omit', redirect: 'error', cache: 'no-cache'});
    if (!response.ok || !response.headers.get('content-type')?.includes('application/json') || !response.body) throw new Error('Trace response');
    reader = response.body.getReader();
    const chunks = [];
    let size = 0;
    while (true) {
      if (Date.now() >= deadline || controller.signal.aborted) throw new Error('Trace deadline');
      const part = await reader.read();
      if (part.done) break;
      size += part.value.length;
      if (size > 262144) throw new Error('Trace size');
      chunks.push(part.value);
    }
    const data = new Uint8Array(size);
    let offset = 0;
    for (const chunk of chunks) { data.set(chunk, offset); offset += chunk.length; }
    const digest = Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256', data)), byte => byte.toString(16).padStart(2, '0')).join('');
    if (Date.now() >= deadline || controller.signal.aborted || digest !== document.documentElement.dataset.traceSha) throw new Error('Trace digest or deadline');
    const trace = JSON.parse(new TextDecoder('utf-8', {fatal: true}).decode(data));
    if (trace.schemaVersion !== 1 || trace.execution !== 'build-time-java-policy' || trace.transferPerformed !== false ||
        !Array.isArray(trace.scenarios) || trace.scenarios.length !== 3) throw new Error('Trace contract');
    scenarios = trace.scenarios;
    scenarioSelect.replaceChildren(...scenarios.map(item => {
      const option = element('option', item.name[lang]); option.value = item.id; return option;
    }));
    const query = new URL(location.href).searchParams;
    scenario = scenarios.find(item => item.id === query.get('scenario')) || scenarios[0];
    scenarioSelect.value = scenario.id;
    if (query.get('policy') === 'weighted') policySelect.value = 'weighted';
    const requested = Number(query.get('step'));
    frameIndex = Number.isInteger(requested) && requested >= 1 && requested <= frames().length ? requested - 1 : 0;
    for (const id of ['scenario', 'policy', 'position', 'play', 'next', 'previous', 'reset']) byId(id).disabled = false;
    render(false);
    document.documentElement.dataset.replayReady = 'true';
  } catch (error) {
    controller.abort();
    if (reader) await reader.cancel().catch(() => {});
    byId('result-label').textContent = words.failed;
    byId('result-label').classList.add('error');
    document.documentElement.dataset.replayReady = 'error';
    console.error('Policy replay could not load its verified trace:', error);
  } finally {
    clearTimeout(timeout);
    if (reader) reader.releaseLock();
  }
}
loadTrace();
