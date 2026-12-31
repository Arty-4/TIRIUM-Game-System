"""The Combat Board inside the Dashboard in WebKit, the engine Macs use: the computer plays both sides for a while.
Run like webkit_mac.py (see run.sh), in the folder that run.sh prints."""
import gi,sys,os,subprocess,time,tempfile
gi.require_version('Gtk','3.0'); gi.require_version('WebKit2','4.1')
from gi.repository import Gtk,WebKit2,GLib
os.environ['TIRIUM_HOME']=tempfile.mkdtemp(prefix='dmwk'); hub=subprocess.Popen(['hubtest/hub','dm.html','x'],stdout=subprocess.DEVNULL); time.sleep(1.5)
w=Gtk.Window(); w.set_default_size(1500,880); v=WebKit2.WebView.new_with_context(WebKit2.WebContext.new_ephemeral()); v.get_settings().set_hardware_acceleration_policy(WebKit2.HardwareAccelerationPolicy.NEVER)
v.get_user_content_manager().add_script(WebKit2.UserScript("window.__er=[];addEventListener('error',e=>__er.push(String(e.message)+' '+e.lineno));addEventListener('unhandledrejection',e=>__er.push('P '+e.reason));",WebKit2.UserContentInjectedFrames.ALL_FRAMES,WebKit2.UserScriptInjectionTime.START,None,None))
w.add(v); w.show_all(); v.load_uri('http://127.0.0.1:47312/')
E="document.getElementById('cbframe').contentWindow.eval"
st=E+"(\"JSON.stringify([S.round,S.live,U.length,U.filter(u=>u.hp<=0).length,__er])\")"
steps=[(9000,"window.dispatchEvent(new KeyboardEvent('keydown',{key:'x'}));1",0),(5000,"WK.open('board');'open'",0),(12000,"'board '+"+E+"(\"typeof S+' '+typeof newFight+' '+JSON.stringify(__er)\")","b1"),
(300,E+"(\"S.lay='office';S.seed=7;S.en=5;S.squad=[0,1,2,3].filter(i=>OPS[i]);newFight();begin(true);'fight '+U.length\")",0)]+[(20000,st,'b%d'%i) for i in range(2,6)]+[(100,"JSON.stringify(__er)",0)]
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
go(); GLib.timeout_add(170000,Gtk.main_quit); Gtk.main(); hub.kill()
