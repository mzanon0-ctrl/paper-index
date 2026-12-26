"""Tests run only on a temporary copy with a private Unix socket."""
from pathlib import Path
import tempfile,subprocess as sp,sys,shutil,http.client,os,socket,signal,time,hashlib
assert sys.version_info>=(3,11) and not sys.flags.optimize
base=Path(__file__).parent.resolve()
with tempfile.TemporaryDirectory(dir='/tmp') as td:
 d=Path(td);shutil.copytree(base/'site',d/'site')
 arg=[sys.executable,'-IB',str(base/'library.py')]
 def call(*args,ok=True):
  r=sp.run(arg+list(args),cwd=d,text=True,capture_output=True)
  assert (r.returncode==0)==ok,(args,r.stderr[-250:])
  return r.stdout.strip()
 first=call('publish');assert first==call('publish')==call('check')
 q=d/'site/pc-04.html'
 def launch(group=False):
  extra=[]
  if group:
   os.chown(d/'socket',-1,os.getegid())
   (d/'socket').chmod(0o750)
   extra=[str((d/'socket').resolve())]
  worker=sp.Popen(arg+['serve']+extra,cwd=d,stdout=sp.DEVNULL)
  for _ in range(120):
   if (d/'socket/pages.sock').exists():return worker
   assert worker.poll() is None,'Unable to start private Unix reader'
   time.sleep(.025)
  worker.terminate();raise TimeoutError
 def get(n,expect=200):
  with socket.socket(socket.AF_UNIX) as s:
   s.settimeout(4);s.connect(str(d/'socket/pages.sock'))
   s.sendall(('GET /'+n+' HTTP/1.1\r\nHost: localhost\r\nConnection: close\r\n\r\n').encode())
   response=http.client.HTTPResponse(s);response.begin()
   assert response.status==expect and response.getheader('Set-Cookie')==None
   assert "script-src 'none'" in response.getheader('Content-Security-Policy')
   return response.read()
 def stop(proc):
  proc.send_signal(signal.SIGINT);proc.wait(timeout=4)
 try:
  worker=launch()
  assert get('')==get('index.html')==(d/'site/index.html').read_bytes()
  assert b'Drawer B' in get(q.name)
  for n in ('absent','private/','index.html?x=1','CURRENT','socket/','library.py'):get(n,404)
  q.write_text(q.read_text().replace('Drawer B','Drawer C').replace('</ol>','<li>Moved to drawer C.</li></ol>'))
  second=call('publish')
  assert first!=second and b'Drawer C' in get(q.name)
  (d/'site/new.txt').write_text('unexpected')
  call('publish',ok=False)
  (d/'site/new.txt').unlink()
  q.write_text('<script src="remote.js"></script>'+q.read_text())
  call('publish',ok=False)
  assert second==call('check') and b'Drawer C' in get(q.name)
  assert call('restore',first)==first and b'Drawer B' in get(q.name)
  (d/'editions'/second/q.name).write_text('damaged edition')
  call('restore',second,ok=False)
  assert call('check')==first
  stop(worker);worker=launch()
  assert b'Drawer B' in get(q.name)
  assert hashlib.sha256(get('SHA256SUMS')).hexdigest()==first
  stop(worker)
  worker=launch(True)
  assert (d/'socket/pages.sock').stat().st_mode & 0o777==0o660
  assert b'Drawer B' in get(q.name)
  worker.terminate()
  assert worker.wait(timeout=5)==0 and not (d/'socket/pages.sock').exists()
  (d/'socket').chmod(0o755)
  call('serve',str((d/'socket').resolve()),ok=False)
  shutil.copyfile(base/'site/pc-04.html',q)
  idx=d/'site/index.html'
  idx.write_text(idx.read_text().replace('href="pc-04.html"','href="index.html"'))
  call('publish',ok=False)
  assert call('check')==first
  print('PASS',sys.version.split()[0],first,'fresh publish, replay, local links, refusal, changed edition, restore and restart')
 finally:
  if 'worker' in locals() and worker.poll() is None:stop(worker)
