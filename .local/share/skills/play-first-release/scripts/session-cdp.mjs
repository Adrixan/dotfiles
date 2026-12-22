// Minimal CDP helper: export or import all cookies of a Chromium instance.
// Usage: node session-cdp.mjs export <port> <outfile> | import <port> <infile> | check <port> <url>
// Never prints cookie values. check: CLOSE=1 closes Chromium cleanly afterwards.
import { readFileSync, writeFileSync } from 'node:fs';

const [mode, port, arg] = process.argv.slice(2);
if (!['export', 'import', 'check'].includes(mode) || !port || !arg) {
  console.error('usage: node session-cdp.mjs export|import|check <port> <file|url>');
  process.exit(2);
}

async function browserWs() {
  for (let i = 0; i < 40; i++) {
    try {
      const r = await fetch(`http://127.0.0.1:${port}/json/version`);
      return (await r.json()).webSocketDebuggerUrl;
    } catch { await new Promise((r) => setTimeout(r, 500)); }
  }
  throw new Error('CDP endpoint not reachable');
}

function client(url) {
  const ws = new WebSocket(url);
  let id = 0;
  const pending = new Map();
  const events = [];
  ws.onmessage = (m) => {
    const msg = JSON.parse(m.data);
    if (msg.id && pending.has(msg.id)) {
      const { res, rej } = pending.get(msg.id);
      pending.delete(msg.id);
      msg.error ? rej(new Error(msg.error.message)) : res(msg.result);
    } else if (msg.method) events.push(msg);
  };
  const ready = new Promise((res, rej) => { ws.onopen = res; ws.onerror = rej; });
  const send = (method, params = {}, sessionId) => new Promise((res, rej) => {
    const msgId = ++id;
    pending.set(msgId, { res, rej });
    ws.send(JSON.stringify({ id: msgId, method, params, ...(sessionId ? { sessionId } : {}) }));
  });
  return { ready, send, close: () => ws.close() };
}

const c = client(await browserWs());
await c.ready;
if (mode === 'export') {
  const { cookies } = await c.send('Storage.getCookies');
  writeFileSync(arg, JSON.stringify(cookies), { mode: 0o600 });
  const hosts = new Set(cookies.map((k) => k.domain));
  console.log(`exported ${cookies.length} cookies from ${hosts.size} domains`);
} else if (mode === 'import') {
  const cookies = JSON.parse(readFileSync(arg, 'utf8')).map((k) => {
    const o = { name: k.name, value: k.value, domain: k.domain, path: k.path, secure: k.secure,
      httpOnly: k.httpOnly, sameSite: k.sameSite, priority: k.priority, sourceScheme: k.sourceScheme,
      sourcePort: k.sourcePort };
    if (!k.session && k.expires > 0) o.expires = k.expires;
    if (k.partitionKey) o.partitionKey = k.partitionKey;
    Object.keys(o).forEach((x) => o[x] === undefined && delete o[x]);
    return o;
  });
  await c.send('Storage.setCookies', { cookies });
  const { cookies: now } = await c.send('Storage.getCookies');
  console.log(`imported ${cookies.length}, store now holds ${now.length}`);
  // Clean shutdown so the cookie store is flushed to disk.
  await c.send('Browser.close').catch(() => {});
} else {
  const { targetId } = await c.send('Target.createTarget', { url: arg });
  await new Promise((r) => setTimeout(r, 12000));
  const { targetInfos } = await c.send('Target.getTargets');
  const t = targetInfos.find((x) => x.targetId === targetId);
  const { sessionId } = await c.send('Target.attachToTarget', { targetId, flatten: true });
  const { result } = await c.send('Runtime.evaluate', {
    expression: `JSON.stringify({title: document.title, signin: !!document.querySelector('input[type=email]'), text: document.body.innerText.slice(0, 400).replace(/\\S+@\\S+/g, '<email>')})`,
    returnByValue: true }, sessionId);
  console.log(JSON.stringify({ url: t.url, ...JSON.parse(result.value) }));
  if (process.env.CLOSE === '1') await c.send('Browser.close').catch(() => {});
}
c.close();
