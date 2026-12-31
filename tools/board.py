"""The combat board inside the Dashboard and the Character Sheet. build_dm.py and build_sheet.py call this; nothing to run by hand.
The board is one page (src/dm-workstation/ideas/combat-board: index.src.html and its scripts). It travels as inert text (#cb-src) and is opened in a frame.
src/board/dash.js and src/board/sheet.js connect the frame to the hub. Messages: type 'cbx' both ways, see net.js."""
import re,os,glob
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); CB=ROOT+'/src/dm-workstation/ideas/combat-board'
R=lambda p:open(p,encoding='utf8').read()
def page():
    s=R(CB+'/index.src.html').replace('@@FONTS@@',R(CB+'/fonts.css'))
    def inl(m):
        f=m.group(1); p=CB+'/'+f
        if not os.path.exists(p): raise SystemExit('board script missing: '+f)
        return '<script>'+re.sub(r'</script','<\\/script',R(p),flags=re.I)+'</script>'
    s=re.sub(r'<script src="([^"]+)"></script>',inl,s)
    v={os.path.basename(f)[:-3]:R(f) for f in sorted(glob.glob(CB+'/voice/*.js'))}
    vs=''.join('<script type="text/plain" id="voice-%s">%s</script>'%(k,re.sub(r'</script','<\\/script',t,flags=re.I)) for k,t in v.items())
    A=sorted(glob.glob(CB+'/amb/*.js')); assert len(A)==9,'run tools/shrink_amb.py first'
    vs+=''.join('<script type="text/plain" id="amb-%s">%s</script>'%(os.path.basename(f)[:-3],R(f)) for f in A)
    i=s.index('<script>'); s=s[:i]+vs+s[i:]
    return s
def block(): return '<script type="text/plain" id="cb-src">'+re.sub(r'</script','<~/script',page(),flags=re.I)+'</script>'
def one(t,a,b):
    assert t.count(a)==1,('board hook changed',t.count(a),a[:80]); return t.replace(a,b)
def sheet(t):
    J=R(ROOT+'/src/board/sheet.js')
    t=one(t,"function mgHandle(b) {\n",J+"function mgHandle(b) {\n    if (b && b.type === 'cbx') { try { CBX.recv(b.m); } catch (e) { console.error(e); } return false; }\n") if "function mgHandle(b) {\n" in t else one(t,"function mgHandle(b) {\r\n",J+"function mgHandle(b) {\n    if (b && b.type === 'cbx') { try { CBX.recv(b.m); } catch (e) { console.error(e); } return false; }\n")
    i=t.rindex('</body>'); return t[:i]+block()+t[i:]
def dash(t):
    t=one(t,"else if (b.type === 'cbatk') {","else if (b.type === 'cbx') { try { WK.FN.board.recv(r.cid, b.m); } catch (e) { console.error(e); } }\n            else if (b.type === 'cbatk') {")
    t=one(t,"['cb', 'Player Combat', 'a:cbdlg', [42, 76]],","['cb', 'Player Combat', 'a:cbdlg', [42, 76]], ['board', 'Combat Board', 'f', [84, 94]],")
    t=one(t,"['combat', 'Combat', 'combat', ['combat', 'menu', 'ini', 'cb', 'log']],","['combat', 'Combat', 'combat', ['combat', 'menu', 'ini', 'cb', 'log']], ['board', 'Combat Board', 'combat', ['board']],")
    t=one(t,'\nWK.start();</script>','\n'+R(ROOT+'/src/board/char.js').replace('@@BANDS@@',R(ROOT+'/src/board/bands.json'))+'\n'+R(ROOT+'/src/board/loot.js').replace('@@MAGS@@',R(ROOT+'/src/board/mags.json'))+'\n'+R(ROOT+'/src/board/dash.js')+'\nWK.start();</script>')
    t=one(t,"document.querySelectorAll('iframe').forEach(f => { try { const dc = f.contentDocument;","document.querySelectorAll('iframe').forEach(f => { try { if (f.id === 'cbframe') return; const dc = f.contentDocument;")
    i=t.rindex('</body>'); return t[:i]+block()+t[i:]
