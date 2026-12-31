# the background sounds inside the shipped pages: every recording is there, beds and the radio really play, on the Dashboard and on a player's sheet
#   python3 combat_ambience.py <rel>
import sys,re
src=open('combat_board.py').read().split("    if '--ubgl' in sys.argv:\n        i=0;")[0]
sys.argv=[sys.argv[0],sys.argv[1],'office','0']
src=src.replace("S.seed=7;S.en=4;","S.seed=7;S.en=4;S.rad=true;S.espn='edge';")
C="""()=>{const L=LIFE,bt=[];return{packs:L.packs,playing:L.BD.filter(v=>v.a.gain.value>.001).map(v=>v.n+' '+v.a.gain.value.toFixed(3)),radio:(B.radios||[]).map(r=>[r.o.name,r.n,!!r._v,r._v&&r._v.a?+r._v.a.gain.value.toFixed(3):0]),ac:AC&&AC.state}}"""
src+='''
    dm.wait_for_timeout(9000); print('DM',H.evaluate(C)); [print('player',f.evaluate(C)) for f in F]
    print('missing recordings',H.evaluate("""()=>{for(const k of['radio','birds','valve','storm','town','wind','nature','machines','indoor'])if(!LIFE.packs[k]){const e=document.getElementById('amb-'+k);if(e){const s=document.createElement('script');s.textContent=e.textContent;document.head.append(s)}}const have=n=>LIFE.raw[n]!==undefined||LIFE.bufs[n],bad=new Set();for(const gr of['','town','desert','woods','africa','favela','soviet'])for(const bt of['office','house','warehouse','factory','mall','police','hospital','station','bunker','cave','church','garage','favela','r_server'])for(const ins of[0,1])for(const n of[0,1])for(const r of[0,1])for(const off of[0,1]){const q={L:{x:1,y:1},ins:!!ins,gr,bt,k:{w:1.2,r,s:0},n:!!n,ab:!!off,off:!!off,snow:0,green:/town|woods|soviet/.test(gr),woods:gr==='woods',dry:gr==='desert',hot:gr==='africa',slum:gr==='favela',city:/town|soviet/.test(gr),ind:0,under:/bunker|station|cave|garage/.test(bt),wood:/house|church/.test(bt),tin:0};LIFE.beds(q).forEach(b=>have(b[0])||bad.add(b[0]));LIFE.around(q).forEach(a=>a[1].forEach(x=>have(x)||bad.add(x)))}return[...bad]}"""))
    print('errors',er[:5])
finally: hub.kill()
'''
exec(src)
