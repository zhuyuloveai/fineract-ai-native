import http from 'node:http';
import { createReadStream } from 'node:fs';
import { stat } from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const root=fileURLToPath(new URL('./web/', import.meta.url));
const mime={html:'text/html; charset=utf-8',js:'text/javascript',mjs:'text/javascript',css:'text/css',json:'application/json',svg:'image/svg+xml',ico:'image/x-icon',png:'image/png',jpg:'image/jpeg',webp:'image/webp',woff:'font/woff',woff2:'font/woff2',wasm:'application/wasm',webmanifest:'application/manifest+json'};
const port=Number(process.env.APP_PORT);
const localHost='127.0.0.1:'+port;
const origin='http://'+localHost;
http.createServer(async (req,res)=>{
  const error=(code)=>{res.writeHead(code);res.end(http.STATUS_CODES[code])};
  if(req.headers.host!==localHost || (req.headers.origin && req.headers.origin!==origin))return error(403);
  if(!req.url.startsWith('/')||req.url.startsWith('//'))return error(400);
  if(req.url.startsWith('/api/')){
    const headers={...req.headers,host:'127.0.0.1:18443','x-forwarded-proto':'https','x-forwarded-for':'127.0.0.1'};
    for(const h of ['forwarded','x-forwarded-host','x-forwarded-port','x-forwarded-prefix'])delete headers[h];
    const upstream=http.request({host:'127.0.0.1',port:18443,method:req.method,path:'/fineract-provider'+req.url,headers},r=>{
      res.writeHead(r.statusCode,r.headers);
      r.pipe(res);
    });
    upstream.on('error',e=>{console.error(e.message);if(!res.headersSent)error(502);else res.destroy()});
    req.pipe(upstream);
    return;
  }
  if(!['GET','HEAD'].includes(req.method))return error(405);
  let pathname;
  try{pathname=decodeURIComponent(new URL(req.url,origin).pathname)}catch{return error(400)}
  const ext=path.extname(pathname).slice(1).toLowerCase();
  const file=path.resolve(root,'.'+(ext?pathname:'/index.html'));
  if(!file.startsWith(root)||file.includes('\0'))return error(400);
  let info;
  try{info=await stat(file)}catch(e){if(e.code==='ENOENT')return error(404);console.error(e);return error(500)}
  if(!info.isFile())return error(404);
  res.writeHead(200,{'Content-Type':mime[ext||'html']||'application/octet-stream','Content-Length':info.size,'Cache-Control':'no-cache','X-Content-Type-Options':'nosniff','X-Frame-Options':'DENY','Referrer-Policy':'no-referrer'});
  if(req.method==='HEAD')return res.end();
  createReadStream(file).on('error',e=>res.destroy(e)).pipe(res);
}).listen(port,'0.0.0.0',()=>console.log(origin));
