"""Paper Index · reference static publication. Unix only. Python 3.11+."""
from pathlib import Path
from http.server import BaseHTTPRequestHandler
from socketserver import UnixStreamServer
import os,sys,stat,re,hashlib,tempfile,shutil,fcntl,html.parser,signal
ROOT=Path.cwd()
NAMES=('index.html','paper.css','pc-04.html')
def require(ok):
 if not ok: raise ValueError('Refused an invalid local release')
class ReaderMarkup(html.parser.HTMLParser):
 def __init__(self):
  super().__init__()
  self.links=[]
 def handle_starttag(self,k,attrs):
  require(k in 'html head meta title link body main header span h1 h2 p nav a ol li section footer article div strong small ul b em'.split())
  require(len(dict(attrs))==len(attrs))
  if k=='link':
   require(dict(attrs)=={'rel':'stylesheet','href':'paper.css'})
  if k=='a':
   link=dict(attrs).get('href')
   require(link in ('index.html','pc-04.html','pc-04.html#history'))
   self.links.append(link)
  for n,v in attrs:
   require(n in ('href','id','class','lang','charset','name','content','rel','aria-label','aria-hidden'))
   if n=='href':require(k in ('a','link'))
def bundle(folder,archive=False):
 require(not folder.is_symlink() and folder.is_dir())
 require({f.name for f in folder.iterdir()}==set(NAMES+ (('SHA256SUMS',) if archive else ())))
 data={}
 for n in NAMES+ (('SHA256SUMS',) if archive else ()):
  f=folder/n; s=f.lstat()
  require(stat.S_ISREG(s.st_mode) and s.st_nlink==1 and 0<s.st_size<=131072)
  data[n]=f.read_bytes()
  text=data[n].decode('utf-8')
  if n.endswith('html'):
   check=ReaderMarkup();check.feed(text);check.close()
   require(check.links==(['pc-04.html','pc-04.html#history'] if n=='index.html' else ['index.html']))
   require(text.count('<h1>')==1 and 'PC-04' in text)
  if n.endswith('css'):require('\\' not in text and not re.search(r'url\s*\(|@|expression|image-set|/\*',text,re.I))
 require(b'pc-04.html' in data['index.html'] and b'id="history"' in data['pc-04.html'])
 sums=''.join(hashlib.sha256(data[n]).hexdigest()+'  '+n+'\n' for n in NAMES).encode()
 if archive:require(sums==data['SHA256SUMS'])
 data['SHA256SUMS']=sums
 return hashlib.sha256(sums).hexdigest(),data
def verify(version):
 require(re.fullmatch('[0-9a-f]{64}',version))
 require(not (ROOT/'editions').is_symlink())
 found,files=bundle(ROOT/'editions'/version,True)
 require(found==version)
 return files
def install(version=None):
 path=ROOT/'editions';path.mkdir(exist_ok=True,mode=0o700)
 require(path.resolve()==path)
 lock=os.open(path,os.O_RDONLY)
 try:
  fcntl.flock(lock,fcntl.LOCK_EX)
  if version is None:
   version,objects=bundle(ROOT/'site')
   if not (path/version).exists():
    pending=Path(tempfile.mkdtemp(dir=path))
    try:
     for n,b in objects.items():(pending/n).write_bytes(b)
     require(bundle(pending,True)[0]==version)
     pending.rename(path/version)
    finally:
     if pending.exists():shutil.rmtree(pending)
  verify(version)
  current=ROOT/'CURRENT'
  require(not current.is_symlink() and (not current.exists() or bool(re.fullmatch('[0-9a-f]{64}\\n',current.read_text()))))
  with tempfile.NamedTemporaryFile(dir=ROOT,delete=False) as f:
   f.write((version+'\n').encode());f.flush();os.fsync(f.fileno())
  os.replace(f.name,current)
  print(version)
 finally:os.close(lock)
def active():
 require(not (ROOT/'CURRENT').is_symlink())
 return verify((ROOT/'CURRENT').read_text().strip())
class Page(BaseHTTPRequestHandler):
 def log_message(self,*a):pass
 def log_error(self,*a):pass
 def send_error(self,code,*args):self.reply(code)
 def reply(self,status,data=b'',mime='text/plain'):
  self.send_response_only(status)
  for n,x in [('Content-Type',mime+'; charset=utf-8'),('Content-Length',str(len(data))),('Cache-Control','no-store'),('Referrer-Policy','no-referrer'),('X-Content-Type-Options','nosniff'),('Content-Security-Policy',"default-src 'none'; script-src 'none'; style-src 'self'; base-uri 'none'; frame-ancestors 'none'; form-action 'none'"),('Connection','close')]:self.send_header(n,x)
  self.end_headers()
  if self.command=='GET':self.wfile.write(data)
 def do_GET(self):
  raw=self.requestline.split()[1]
  n='index.html' if raw=='/' else raw[1:]
  if raw!='/' and raw not in ['/'+k for k in (*NAMES,'SHA256SUMS')]:return self.reply(404)
  try:
   complete=active()
   self.server.last=complete
  except (OSError,ValueError):complete=self.server.last
  self.reply(200,complete[n],'text/html' if n.endswith('.html') else 'text/css' if n.endswith('.css') else 'text/plain')
 do_HEAD=do_GET
class Local(UnixStreamServer):
 def get_request(self):
  c,addr=super().get_request();c.settimeout(4);return c,addr
 def handle_error(self,*a):pass
def serve(directory=None):
 require(os.geteuid()!=0)
 run=Path(directory) if directory else ROOT/'socket'
 if not directory:run.mkdir(mode=0o700,exist_ok=True)
 require(run.is_absolute() and run.resolve()==run and run.stat().st_uid==os.geteuid())
 require(stat.S_IMODE(run.stat().st_mode)==(0o750 if directory else 0o700))
 if directory:require(run.stat().st_gid in [os.getegid(),*os.getgroups()])
 sock=run/'pages.sock'
 snapshot=active()
 signal.signal(signal.SIGTERM,signal.default_int_handler)
 with Local(str(sock),Page) as httpd:
  httpd.last=snapshot
  try:
   if directory:
    os.chown(sock,-1,run.stat().st_gid)
    os.chmod(sock,0o660)
   httpd.serve_forever()
  except KeyboardInterrupt:pass
  finally:sock.unlink(missing_ok=True)
if __name__=='__main__':
 os.umask(0o077)
 match sys.argv[1:]:
  case ['publish']:install()
  case ['restore',version]:install(version)
  case ['check']:print(hashlib.sha256(active()['SHA256SUMS']).hexdigest())
  case ['serve']:serve()
  case ['serve',directory]:serve(directory)
  case _:raise SystemExit('publish | check | serve [ABSOLUTE_SOCKET_DIR] | restore SHA256')
