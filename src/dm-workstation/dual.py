#!/usr/bin/env python3
"""Puts the legacy Dashboard (the base page as it is) and the desktop version into one page. The page decides which one to build when it loads.
usage: dual.py <base.html> <desktop.html> <out.html>   (tools/build_dm.py calls this)
Parts that are the same in both stay as they are. Parts that differ are kept as inert text and written into the page while it loads,
so each version gets exactly the page it would have had as its own file. The big main script is stored once, with a short list of changes for legacy.
Setting: localStorage tirium_dm_ui = 'legacy' (anything else means desktop). window.__uiSwitch(mode) changes it."""
import re,sys,json,difflib
R=lambda p:open(p,encoding='utf8',newline='').read()
A,B=R(sys.argv[1]),R(sys.argv[2])
rx=re.compile(r'(<script\b[^>]*>.*?</script\s*>|<style\b[^>]*>.*?</style\s*>)',re.S|re.I); cut=lambda t:[x for x in rx.split(t) if x]
a,b=cut(A),cut(B); u16=lambda s:len(s.encode('utf-16-le'))//2
def same(x,i,y,j,most):
    lo,hi=0,most
    while lo<hi:
        m=(lo+hi+1)//2
        if x[i:i+m]==y[j:j+m]: lo=m
        else: hi=m-1
    return lo
def delta(src,dst):
    """dst written as pieces copied from src [start, length] and new text"""
    ops=[]; i=j=0
    while j<len(dst):
        n=same(src,i,dst,j,min(len(src)-i,len(dst)-j))
        if n: ops.append([i,n]); i+=n; j+=n
        if j>=len(dst): break
        k=0; hit=-1                                        # find the next place where both run together again
        while j+k<len(dst):
            pr=dst[j+k:j+k+48]; hit=src.find(pr,i,i+3000000)
            if hit>=0 and len(pr)==48: break
            hit=-1; k+=1 if k<4000 else 16
        if hit<0: ops.append(dst[j:]); break
        if k: ops.append(dst[j:j+k])
        i=hit; j+=k
    assert ''.join(o if isinstance(o,str) else src[o[0]:o[0]+o[1]] for o in ops)==dst
    out=[]; at=u=0                                         # browsers count in UTF-16 units
    for o in ops:
        if isinstance(o,str): out.append(o); continue
        if o[0]>=at: u+=u16(src[at:o[0]])
        else: u=u16(src[:o[0]])
        n=u16(src[o[0]:o[0]+o[1]]); out.append([u,n]); at=o[0]+o[1]; u+=n
    return out
js=lambda o:json.dumps(o,ensure_ascii=False).replace('<','\\u003c')
BOOT='''<script>/* legacy or desktop: see src/dm-workstation/dual.py */
(function(){var L=null,u='desktop';try{L=localStorage}catch(e){}
/* the Mac app puts back the data it read at start-up whenever the page loads again, so a reload has to carry the current data with it */
try{var n=String(window.name||''),w=sessionStorage.getItem('tirium_keep');sessionStorage.removeItem('tirium_keep');
if(n.indexOf('TIRK')===0){window.name='';var o=JSON.parse(n.slice(4));if(w===o.t){Object.keys(o.d).forEach(function(k){if(L.getItem(k)!==o.d[k])L.setItem(k,o.d[k])});for(var i=L.length-1;i>=0;i--)if(!(L.key(i) in o.d))L.removeItem(L.key(i));w=null}}
if(w){document.write('<body style="background:#15181b;color:#e6e8ea;font:16px system-ui;padding:60px">Please close the Dashboard and open it again. Your campaign is saved.</body>');window.stop&&window.stop();return}}catch(e){console.error(e)}
try{if(L.getItem('tirium_dm_ui')==='legacy')u='legacy'}catch(e){}window.__UI=u;
window.__keepReload=function(){var d={},t=String(Date.now());for(var i=0;i<L.length;i++)d[L.key(i)]=L.getItem(L.key(i));window.name='TIRK'+JSON.stringify({t:t,d:d});sessionStorage.setItem('tirium_keep',t);location.reload()};
window.__uiSwitch=function(m){if(window.__sw)return;window.__sw=1;try{save()}catch(e){}var c=document.createElement('div');c.style.cssText='position:fixed;inset:0;z-index:2147482000;background:#101316;color:#e6e8ea;display:grid;place-items:center;font:600 16px system-ui';c.textContent=m==='legacy'?'Opening the legacy Dashboard\\u2026':'Opening the updated Dashboard\\u2026';document.body.appendChild(c);
/* give the trader page and the hard copy a moment to write what was just changed */
setTimeout(function(){L.setItem('tirium_dm_ui',m);L.setItem('tirium_dm_uinote','1');window.__keepReload()},2200)};
window.__V=function(v){var s=document.currentScript,p=s.previousElementSibling;s.remove();if(v&&v!==u){p.remove();return}var t=JSON.parse(p.textContent);p.remove();document.write(t)};
window.__D=function(){var s=document.currentScript,o=s.previousElementSibling,m=o.previousElementSibling;s.remove();var t=m.textContent;if(u==='legacy')t=JSON.parse(o.textContent).map(function(x){return typeof x==='string'?x:t.substr(x[0],x[1])}).join('');o.remove();m.remove();document.write('<scr'+'ipt>'+t+'</scr'+'ipt>')}})();
</script>'''
inert=lambda t:'<script type="text/plain">'+t+'</script>'
out=[]; nd=0
def put(xs,v):
    if xs: out.append(inert(js(''.join(xs)))+"<script>__V('%s')</script>"%v)
for op,i,i2,j,j2 in difflib.SequenceMatcher(None,a,b,False).get_opcodes():
    if op=='equal': out+=a[i:i2]
    elif op=='replace' and i2-i==1 and j2-j==1 and a[i].startswith('<script>\n') and b[j].startswith('<script>\n'):
        x,y=a[i][8:-9],b[j][8:-9]; assert '\r' not in x+y and '\0' not in x+y and not re.search(r'</script[\s/>]',x+y,re.I)
        d=delta(y,x); out.append(inert(y)+inert(js(d))+'<script>__D()</script>'); nd+=1; print('shared script',len(y)//1024,'KB, legacy changes',len(js(d))//1024,'KB in',len(d),'pieces')
    else: put(a[i:i2],'legacy'); put(b[j:j2],'desktop')
k=out[0].index('<meta charset="utf-8">')+22
out[0]=out[0][:k]+BOOT+out[0][k:]; t=''.join(out); open(sys.argv[3],'w',encoding='utf8',newline='').write(t); print('one page with both:',len(t.encode())//1048576,'MB')
