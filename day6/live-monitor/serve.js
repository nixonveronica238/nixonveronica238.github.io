import {createServer} from 'node:http';
import {readFile} from 'node:fs/promises';
import {check_room} from './service/backend.js';
const html=await readFile(new URL('./index.html',import.meta.url));
const http={async request({url,headers}) {
  const response=await fetch(url,{headers,signal:AbortSignal.timeout(10000),redirect:'error'});
  return {status:response.status,body:await response.text()};
}};
createServer(async (req,res)=>{
  const url=new URL(req.url,'http://localhost');
  if(req.method!=='GET'){res.writeHead(405);return res.end();}
  if(url.pathname==='/api/room'){
    const data=await check_room(Object.fromEntries(url.searchParams),{http});
    res.writeHead(200,{'Content-Type':'application/json; charset=utf-8','Cache-Control':'no-store'});
    return res.end(JSON.stringify(data));
  }
  if(url.pathname!=='/' && url.pathname!=='/index.html'){res.writeHead(404);return res.end();}
  res.writeHead(200,{'Content-Type':'text/html; charset=utf-8'});res.end(html);
}).listen(8765,'127.0.0.1',()=>console.log('直播监控已就绪 http://127.0.0.1:8765'));
