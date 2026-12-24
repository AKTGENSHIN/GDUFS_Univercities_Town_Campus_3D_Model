// Node 22. Control messages stay on a local pipe, separate from the website.
import { spawn } from 'node:child_process';
import { createHash } from 'node:crypto';
import { lstat, open } from 'node:fs/promises';
import { createServer } from 'node:http';
import { connect, createServer as createPipe } from 'node:net';
import { networkInterfaces, tmpdir } from 'node:os';
import { extname, join } from 'node:path';
import { pipeline } from 'node:stream/promises';
import { parseArgs } from 'node:util';
import { createGzip } from 'node:zlib';

const { values: options } = parseArgs({ options: {
  lan: { type: 'boolean' }, start: { type: 'boolean' }, status: { type: 'boolean' },
  stop: { type: 'boolean' }, port: { type: 'string', default: '8787' }
} });
const port = Number(options.port);
if (!Number.isInteger(port) || port < 1 || port > 65535 ||
    [options.start, options.status, options.stop].filter(Boolean).length > 1) {
  throw Error('Usage: node server.mjs [--start | --status | --stop] [--lan] [--port 8787]');
}
const root = join(import.meta.dirname, 'public');
const id = createHash('sha256').update(root).digest('hex').slice(0, 24);
const pipeName = `gd-tour-${id}-${port}`;
const pipe = process.platform === 'win32' ? '\\\\.\\pipe\\' + pipeName : join(tmpdir(), pipeName + '.sock');

const types = new Map(Object.entries({
  '.html': 'text/html', '.css': 'text/css', '.js': 'text/javascript',
  '.json': 'application/json', '.txt': 'text/plain', '.svg': 'image/svg+xml',
  '.webp': 'image/webp', '.png': 'image/png', '.jpg': 'image/jpeg',
  '.woff2': 'font/woff2', '.ico': 'image/x-icon', '.bin': 'application/octet-stream'
}));

// Validate the raw path before any browser-style URL normalization can remove "..".
// Reject Windows drive paths, streams, device names, hidden files and 8.3 aliases.
function asset(url) {
  let path;
  try { path = decodeURIComponent(url.split('?')[0]); } catch { return; }
  if (path === '/') path = '/index.html';
  if (!path.startsWith('/') || path.length > 1024) return;
  const parts = path.slice(1).split('/');
  if (parts.some(part => !/^[\p{L}\p{N}_@+ -][\p{L}\p{N}_@+. -]*$/u.test(part)
    || /[. ]$/.test(part) || /^(con|prn|aux|nul|com\d|lpt\d)(\.|$)/i.test(part))) return;
  const ext = extname(path);
  if (!types.has(ext) || (ext === '.html' && parts.at(-1) !== 'index.html')) return;
  return { parts, ext };
}

async function regular(path) {
  const stat = await lstat(path);
  return stat.isFile() && stat.nlink === 1 ? stat : null;
}

async function locate({ parts, ext }, compressed) {
  let path = root;
  for (const segment of parts) {
    // lstat does not follow symlinks or Windows junctions.
    if (!(await lstat(path)).isDirectory()) return;
    path = join(path, segment);
  }
  const stat = await regular(path);
  if (!stat) return;
  if (compressed && ext === '.bin') {
    const zipped = await regular(path + '.gz').catch(() => null);
    if (zipped && zipped.mtimeMs >= stat.mtimeMs) return { path: path + '.gz', stat: zipped, zipped: true };
  }
  return { path, stat };
}

function acceptsGzip(header = '') {
  const weights = new Map(header.toLowerCase().split(',').map(entry => {
    const [name, weight = '1'] = entry.trim().split(/\s*;\s*q\s*=\s*/);
    return [name, Number(weight)];
  }));
  return (weights.get('gzip') ?? weights.get('*') ?? 0) > 0;
}

async function handle(req, res) {
  res.setHeader('X-Content-Type-Options', 'nosniff');
  res.setHeader('Referrer-Policy', 'no-referrer');
  if (req.method !== 'GET' && req.method !== 'HEAD') {
    return res.writeHead(405, { Allow: 'GET, HEAD' }).end();
  }
  const item = asset(req.url);
  const gzip = acceptsGzip(req.headers['accept-encoding']);
  const file = item && await locate(item, gzip).catch(() => null);
  if (!file) return res.writeHead(404).end();

  const { stat, path, zipped } = file;
  const mime = types.get(item.ext);
  const isText = mime.startsWith('text/') || item.ext === '.json' || item.ext === '.svg';
  const compress = gzip && !zipped && stat.size > 512 && (isText || item.parts.at(-1) === 'walk.bin');
  const etag = `W/"${stat.size}-${stat.mtimeMs}-${zipped || compress ? 'gzip' : 'raw'}"`;
  res.setHeader('Vary', 'Accept-Encoding');
  res.setHeader('Cache-Control', 'public, no-cache');
  res.setHeader('ETag', etag);
  if (req.headers['if-none-match'] === etag) return res.writeHead(304).end();
  res.setHeader('Content-Type', mime + (isText ? '; charset=utf-8' : ''));
  if (compress || zipped) res.setHeader('Content-Encoding', 'gzip');
  if (!compress) res.setHeader('Content-Length', stat.size);
  if (req.method === 'HEAD') return res.end();
  const handle = await open(path, 'r');
  try {
    const source = handle.createReadStream({ autoClose: false });
    if (compress) await pipeline(source, createGzip({ level: 4 }), res);
    else await pipeline(source, res);
  } finally {
    await handle.close();
  }
}

// Only bind specific private IPv4 interfaces when explicitly requested.
function addresses(lan) {
  const result = new Set(['127.0.0.1']);
  if (lan) for (const nic of Object.values(networkInterfaces()).flat()) {
    if (nic.family === 'IPv4' && !nic.internal &&
        /^(10\.|192\.168\.|172\.(1[6-9]|2\d|3[01])\.)/.test(nic.address)) result.add(nic.address);
  }
  return result;
}
const sites = new Map();
const status = () => Array.from(sites.keys(), ip => `http://${ip}:${port}/`).join('\n');
function listen(server, target) {
  return new Promise((resolve, reject) => {
    server.once('error', reject).listen(target, () => {
      server.off('error', reject);
      resolve();
    });
  });
}
async function serve(lan) {
  for (const ip of addresses(lan)) {
    if (sites.has(ip)) continue;
    const site = createServer((req, res) => {
      handle(req, res).catch(() => {
        if (!res.headersSent) res.writeHead(500);
        res.end();
      });
    });
    try {
      await listen(site, { host: ip, port });
      sites.set(ip, site);
    } catch (error) {
      if (ip === '127.0.0.1') throw error;
      console.warn(`Cannot listen on ${ip} (${error.code})`);
    }
  }
}
async function run() {
  function stop() {
    for (const site of sites.values()) {
      site.close();
      site.closeAllConnections();
    }
    control.close();
  }
  const control = createPipe(socket => {
    socket.setTimeout(1500, () => socket.destroy());
    socket.on('error', () => socket.destroy());
    socket.once('data', async data => {
      switch (data.toString()) {
        case 'stop': stop(); return socket.end('Stopped.');
        case 'lan': await serve(true); return socket.end(status());
        case 'status': return socket.end(status());
        default: socket.destroy();
      }
    });
  });
  await serve(options.lan);
  try { await listen(control, pipe); } catch (error) { stop(); throw error; }
  process.once('SIGINT', stop);
  process.once('SIGTERM', stop);
  console.log(status());
  if (process.send) {
    process.send(status());
    process.disconnect();
  }
}
function request(command) {
  return new Promise(resolve => {
    const socket = connect(pipe, () => socket.write(command));
    let result = '';
    socket.setTimeout(2500, () => socket.destroy());
    socket.on('error', () => socket.destroy());
    socket.on('data', data => result += data);
    socket.on('close', () => resolve(result));
  });
}
function launch() {
  return new Promise((resolve, reject) => {
    const args = [import.meta.filename, '--port', String(port)];
    if (options.lan) args.push('--lan');
    const child = spawn(process.execPath, args, {
      detached: true, windowsHide: true, stdio: ['ignore', 'ignore', 'ignore', 'ipc']
    });
    child.once('message', result => { child.unref(); resolve(result); });
    child.once('error', reject);
    child.once('exit', () => reject(Error(`Could not start the campus website on port ${port}. Is it in use?`)));
  });
}
try {
  if (options.start || options.stop || options.status) {
    const result = await request(options.stop ? 'stop' : options.start && options.lan ? 'lan' : 'status');
    if (result) console.log(result);
    else if (options.start) console.log(await launch());
    else {
      console.log('Campus website is not running.');
      process.exitCode = 1;
    }
  } else await run();
} catch (error) {
  console.error(error.message);
  process.exitCode = 1;
}
