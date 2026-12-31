const http=require('http'),fs=require('fs'),path=require('path');const root=process.argv[2];
http.createServer((q,r)=>{let f=path.join(root,decodeURIComponent(q.url.split('?')[0]));if(f.endsWith('/'))f+='index.html';
fs.stat(f,(e,st)=>{if(e){r.writeHead(404);return r.end();}const ct=f.endsWith('.mp4')?'video/mp4':f.endsWith('.json')?'application/json':f.endsWith('.jpg')?'image/jpeg':'text/html';
const rg=q.headers.range;if(rg){const m=/bytes=(\d*)-(\d*)/.exec(rg);const s=+m[1]||0,en=m[2]?+m[2]:st.size-1;r.writeHead(206,{'Content-Range':`bytes ${s}-${en}/${st.size}`,'Accept-Ranges':'bytes','Content-Length':en-s+1,'Content-Type':ct});fs.createReadStream(f,{start:s,end:en}).pipe(r);}
else{r.writeHead(200,{'Content-Length':st.size,'Content-Type':ct,'Accept-Ranges':'bytes'});fs.createReadStream(f).pipe(r);}});}).listen(8765,'127.0.0.1');
