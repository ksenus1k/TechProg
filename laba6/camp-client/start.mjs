import { createServer, request } from 'node:http';
import { readFile } from 'node:fs/promises';

const types = {
  html: 'text/html; charset=utf-8',
  js: 'text/javascript',
  css: 'text/css',
  png: 'image/png',
  webp: 'image/webp',
};
const campPort = Number(process.env.CAMP_PORT || 3000);
const gamePort = Number(process.env.GAME_PORT || 8080);
const hosts = new Set([`localhost:${campPort}`, `127.0.0.1:${campPort}`]);
const server = createServer(async (req, res) => {
  const { host, origin } = req.headers;
  if (!hosts.has(host) || (origin && origin !== 'http://' + host)) {
    res.writeHead(403).end();
    return;
  }
  const path = req.url.split('?')[0];
  if (path.startsWith('/api/v1/')) {
    if (!['GET', 'POST'].includes(req.method)) {
      res.writeHead(405).end();
      return;
    }
    const upstream = request(
      {
        hostname: '127.0.0.1',
        family: 4,
        port: gamePort,
        path: req.url,
        method: req.method,
        headers: {
          accept: 'application/json',
          ...(req.headers['content-type'] && { 'content-type': req.headers['content-type'] }),
        },
      },
      (response) => {
        res.writeHead(response.statusCode, response.headers);
        response.pipe(res);
      },
    );
    upstream.on('error', () => {
      if (res.headersSent) return res.destroy();
      res.writeHead(502, { 'content-type': 'application/json; charset=utf-8' });
      res.end(
        JSON.stringify({
          message: `Нет связи с игрой. Запустите сервер игры на 127.0.0.1:${gamePort}.`,
        }),
      );
    });
    req.pipe(upstream);
    return;
  }
  const file = path === '/' ? 'index.html' : path.slice(1);
  if (req.method !== 'GET' || !/^(index\.html|assets\/[\w.-]+)$/.test(file)) {
    res.writeHead(404).end();
    return;
  }
  try {
    const data = await readFile(new URL('./dist/' + file, import.meta.url));
    res.writeHead(200, {
      'content-type': types[file.split('.').pop()] || 'application/octet-stream',
    });
    res.end(data);
  } catch {
    res.writeHead(404).end();
  }
});
server.on('error', (error) => {
  console.error(error.code === 'EADDRINUSE' ? `Порт ${campPort} уже занят.` : error.message);
  process.exitCode = 1;
});
server.listen(campPort, '127.0.0.1', () =>
  console.log(`Лагерь открыт на http://127.0.0.1:${campPort}`),
);
