import gi,sys,os,subprocess,time,tempfile
gi.require_version('Gtk','3.0'); gi.require_version('WebKit2','4.1')
from gi.repository import Gtk,WebKit2,GLib
os.environ['TIRIUM_HOME']=tempfile.mkdtemp(prefix='dmwk'); hub=subprocess.Popen(['hubtest/hub','dm.html','x'],stdout=subprocess.DEVNULL); time.sleep(1.5)
w=Gtk.Window(); w.set_default_size(1500,880); v=WebKit2.WebView.new_with_context(WebKit2.WebContext.new_ephemeral()); s=v.get_settings(); s.set_hardware_acceleration_policy(WebKit2.HardwareAccelerationPolicy.NEVER)
v.get_user_content_manager().add_script(WebKit2.UserScript("window.__er=[];addEventListener('error',e=>__er.push(String(e.message)));addEventListener('unhandledrejection',e=>__er.push('P '+e.reason));",WebKit2.UserContentInjectedFrames.ALL_FRAMES,WebKit2.UserScriptInjectionTime.START,None,None))
w.add(v); w.show_all(); v.load_uri('http://127.0.0.1:47312/')
steps=[(9000,"window.dispatchEvent(new KeyboardEvent('keydown',{key:'x'}));1",0),(6000,"'desktop '+document.querySelectorAll('.ico').length+' hub '+MG.up+' '+JSON.stringify(__er)","k1"),
(300,"for(let i=0;i<2;i++){WK.open('gen');document.querySelector('#modal [data-act=dogen]').click()};'squads '+S.squads.length",0),
(500,"WK.setup('combat');1",0),(2500,"'map '+!!document.querySelector('[data-w=map] .leaflet-container')+JSON.stringify(__er)","k2"),
(300,"Object.keys(WK.W).forEach(WK.close);WK.open('trd');1",0),(3500,"window.__F=document.querySelector('#trdhost iframe').contentWindow;'trader '+__F.document.querySelector('#lbar').innerText.replace(/\\s+/g,' ').slice(0,90)+__F.eval('JSON.stringify(__er)')","k3"),
(300,"(()=>{const d=__F.document;d.querySelector('#lin').click();const p=d.querySelector('.lprice');p.value=2222;p.dispatchEvent(new __F.Event('input'));const n=d.getElementById('mn');n.focus();const k=d.execCommand('insertText',false,'Macwren');const r='focus '+(d.activeElement===n)+' typed '+k+' '+n.contentEditable;n.blur();return r})()",0),
(1500,"'reached dashboard '+TRDM.traders()[0].name+' '+TRDM.traders()[0].tabs[0].items[0][2]+__F.eval('JSON.stringify(__er)')","k4"),
(300,"__F.document.querySelector('#ldh')||1;__F.document.querySelector('#lset').click();1",0),(700,"'panel '+__F.eval('JSON.stringify(__er)')",'k7'),(300,"WK.setStyle('aero');1",0),(1500,"'aero '+JSON.stringify(__er)","k5"),(300,"WK.setStyle('crt');Object.keys(WK.W).forEach(WK.close);WK.open('sb');1",0),(3000,"'sound '+document.querySelector('#sbframe').contentDocument.body.innerText.length+JSON.stringify(__er)","k6"),(300,"'saved '+(localStorage.getItem('tirium_dm_v1')||'').length",0)]
def go(i=0):
    if i>=len(steps): Gtk.main_quit(); return
    d,js,shot=steps[i]
    def run():
        def done(o,r):
            try: print('>>',o.evaluate_javascript_finish(r).to_string(),flush=True)
            except Exception as e: print('>> FAIL',js[:70],e,flush=True)
            if shot: subprocess.run(['import','-window','root',f'{shot}.png'],stderr=subprocess.DEVNULL)
            go(i+1)
        v.evaluate_javascript(js,-1,None,None,None,done); return False
    GLib.timeout_add(d,run)
go(); GLib.timeout_add(150000,Gtk.main_quit); Gtk.main(); hub.kill()
