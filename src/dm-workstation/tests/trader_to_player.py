src=open('session.py').read().split("    # real flow")[0]
src+='''
    E("WK.open('trd')"); W(2500); f=[x for x in g.frames if x.parent_frame and x.evaluate("!!document.getElementById('lbar')")][0]; F=f.evaluate
    E("(()=>{const t=TRDM.traders()[0];TRDM.moveTo(t.id,51.5007,-0.1246,true)})()"); W(1500); tp=lambda:[x for x in got['pa'] if x['type']=='trpos'][-1]['list'][0]; v0=tp(); print('live',v0['name'],v0['ver'],F("$('llive').textContent"))
    f.click('#lin'); f.locator('.lprice').first.fill('2222'); f.locator('.lsl').fill('Evening.'); W(2200); v1=tp(); print('version sent to players',v0['ver'],'->',v1['ver'])
    post('/reply?cid=pa&name=Mason',{'type':'trreq','ids':[v1['id']],'sc':1}); W(5000); print(sorted({x['type'] for x in got['pa']}),er); k=[x for x in got['pa'] if x['type']=='trpkg'][-1]['packs'][0]['trader']; print('player got',k['tabs'][0]['items'][0][:3],k['lines']['open'])
    f.click('[data-m=try]'); W(2300); F("D.player.w.USD=99999"); f.click('#apGo'); W(300); f.locator('.cart:not([disabled])').first.click(); f.click('#dealbtn'); W(1500); print('try leaks',tp()['ver']-v1['ver'],E("TRDM.traders()[0].tabs[0].items[0][4]"))
    post('/reply?cid=pa&name=Mason',{'type':'trrep','kind':'receipt','who':'Mason','r':{'tid':v1['id'],'time':'1','trader':'Wren','lines':[],'tt':'$1'},'stock':[{'tab':k['tabs'][0]['id'],'i':0,'d':-1}]}); W(5000); print('real sale during try: mode',F("LE.mode"),'stock',k['tabs'][0]['items'][0][4],'->',F("CUR.tabs[0].items[0][4]"),'receipts',F("D.receipts.length"))
    f.click('#lun'); W(1500); print('undo keeps live',F("CUR.live"),tp()['lat'],er); b.close()
finally:
  run[0]=0; hub.kill()
'''
exec(src)
