# writes theme-sheet*.css and style-sheet.css. Run it from src/dm-workstation: python3 ws/make_sheet_style.py
import re
A='html[data-dmt="sheet"]'
VAR='--sheet-bg:#0f1215;--cell-bg:#161a1e;--cell-alt:#1c2127;--cell-input:#111418;--header-bg:#232a31;--border-color:#2e3740;--border-bright:#43505c;--accent-green:var(--sp);--accent-amber:#f59e0b;--accent-red:#ef4444;--accent-cyan:#06b6d4;--text-main:#e2e8f0;--text-muted:#94a3b8;--theme-primary:var(--sp);--theme-bg-soft:rgba(var(--spr),.14);--theme-border:rgba(var(--spr),.45);--ok:#34d399;--hurt:#fbbf24;--crit:#fb923c;--dead:#f87171'
GRID='linear-gradient(rgba(46,55,64,.25) 1px,transparent 1px) 0 0/24px 24px,linear-gradient(90deg,rgba(46,55,64,.25) 1px,transparent 1px) 0 0/24px 24px'
HATCH='repeating-linear-gradient(115deg,rgba(255,255,255,.045) 0 2px,transparent 2px 7px),linear-gradient(90deg,#262f38,#1e252c)'
CUT='polygon(0 0,100% 0,100% calc(100% - 7px),calc(100% - 7px) 100%,0 100%)'
MONO="'JetBrains Mono',ui-monospace,monospace"; DISP="'Chakra Petch',sans-serif"
def rules(txt): return '\n'.join(re.sub(r'(^|(?<=\}))\s*&',lambda m:m[1]+A+' ',l) for l in txt.strip().split('\n') if l.strip())+'\n'
main='/* ===== CHARACTER SHEET: the colors and controls inside every window, with the sheet\'s own values ===== */\n'+A+'{'+VAR+';color-scheme:dark;background:#0f1215}\n'+rules(f'''
&body{{background:none;color:#e2e8f0;text-shadow:none}}
&.wkb{{background:{GRID},#0f1215!important;font-family:'Inter',system-ui,sans-serif}}
&::-webkit-scrollbar{{width:10px;height:10px}}&::-webkit-scrollbar-track{{background:#0f1215}}&::-webkit-scrollbar-thumb{{background:#334155;border:2px solid #0f1215;border-radius:4px;box-shadow:none}}&::-webkit-scrollbar-corner{{background:#0f1215}}
&::selection{{background:var(--sp);color:#0b0e10}}
&.btn{{background:#1e252d;color:#e2e8f0;border:1px solid #384452;box-shadow:none;border-radius:0;clip-path:{CUT};font:600 11.5px {MONO};letter-spacing:.02em;padding:6px 12px;text-transform:uppercase;text-shadow:none}}&.btn::before{{display:none}}&.btn::after{{display:none}}
&.btn:hover{{background:#2b3540;border-color:#526377;color:#fff;box-shadow:none}}&.btn:active{{transform:translateY(1px)}}&.btn.sm{{padding:3px 9px;font-size:10.5px}}
&:is(.btn.pri,.btn.on){{background:rgba(var(--spr),.16);border-color:rgba(var(--spr),.5);color:var(--sp);box-shadow:none}}&:is(.btn.pri,.btn.on):hover{{background:rgba(var(--spr),.32);color:#fff}}
&:is(.btn.danger,.btn.fire){{background:rgba(239,68,68,.16);border-color:rgba(239,68,68,.5);color:#f87171;box-shadow:none}}&:is(.btn.danger,.btn.fire):hover{{background:rgba(239,68,68,.32);color:#fff}}
&.btn.amber{{background:rgba(245,158,11,.14);border-color:rgba(245,158,11,.45);color:#fbbf24;box-shadow:none}}&.btn.amber:hover{{background:rgba(245,158,11,.28);color:#fff}}
&.linkbtn{{color:#94a3b8}}&.linkbtn:hover{{color:var(--sp)}}
&:is(input,select,textarea){{background:#111418;color:#f1f5f9;border:1px solid #2e3740;border-radius:3px;box-shadow:none}}&:is(input,select,textarea):focus{{border-color:var(--sp);box-shadow:0 0 0 1px rgba(var(--spr),.3);outline:0}}&:is(input,textarea)::placeholder{{color:#7f8da1}}&input:is([type=checkbox],[type=radio],[type=range]){{accent-color:var(--sp)}}&input[type=range]{{background:none;border:0}}&option{{background:#111418;color:#f1f5f9}}&optgroup{{background:#111418;color:#94a3b8}}
&label.f{{font:600 11px {MONO};color:#94a3b8;letter-spacing:.05em;text-transform:uppercase}}
&:is(.panel,.card,.cmd,.list,.res,.lm-f){{background:#161a1e;border:1px solid #2e3740;border-radius:0;box-shadow:0 4px 12px rgba(0,0,0,.35);color:#e2e8f0;clip-path:none}}&.panel::before{{display:none}}&:is(.panel,.card){{border-top:3px solid var(--sp)}}
&.banner{{background:{HATCH};border:1px solid #43505c;border-radius:0;color:#f8fafc;font:700 14px {DISP};letter-spacing:.14em;text-transform:uppercase;clip-path:none;box-shadow:inset 0 1px 0 rgba(255,255,255,.06)}}&.banner::before{{display:none}}
&.panel>h4{{background:{HATCH};color:#f1f5f9;border-bottom:1px solid #2e3740;font:700 13px {DISP};letter-spacing:.1em;text-transform:uppercase;padding:8px 12px}}&.panel>h4::before{{display:none}}
&.card:hover{{background:#1c2127;border-color:var(--sp)}}&.card h3{{color:#f1f5f9;font:700 14px {DISP};letter-spacing:.06em}}
&.list .it{{border-bottom:1px solid #232a31;color:#e2e8f0}}&.list .it:hover{{background:#1c2127}}&.list .it.on{{background:rgba(var(--spr),.16);color:#fff;border-left:3px solid var(--sp)}}
&.tab{{background:#14181c;color:#94a3b8;border:0;border-top:2px solid transparent;border-right:1px solid #2e3740;border-radius:0}}&.tab:hover{{background:#1c2228;color:#fff}}&:is(.tab.active,.tab.on){{background:#161a1e;color:var(--sp);border-top:2px solid var(--sp)}}
&.cmd :is(.acts,.acts2){{background:#1c2127;border-left:1px solid #2e3740}}
&.bar{{background:#0a0e11;border:1px solid #1e262f;border-radius:2px;height:8px}}&.bg-ok{{background:#10b981}}&.bg-hurt{{background:#f59e0b}}&.bg-crit{{background:#fb923c}}&.bg-dead{{background:#ef4444}}
&.chip{{background:#1c2127;border:1px solid #384452;border-radius:2px;color:#cbd5e1;font:600 11px {MONO}}}&.chip.ok{{background:rgba(16,185,129,.14);border-color:rgba(16,185,129,.45);color:#34d399}}&.chip.hurt{{background:rgba(245,158,11,.14);border-color:rgba(245,158,11,.45);color:#fbbf24}}&.chip.crit{{background:rgba(251,146,60,.14);border-color:rgba(251,146,60,.5);color:#fb923c}}&.chip.dead{{background:rgba(239,68,68,.14);border-color:rgba(239,68,68,.5);color:#f87171}}
&:is(td,th){{border-bottom:1px solid #232a31}}&th{{color:#94a3b8;font:600 11px {MONO};text-transform:uppercase}}&.wkb :is(h1,h2,h3){{color:#f1f5f9;font-family:{DISP};letter-spacing:.06em;text-shadow:none}}
&.enter{{background:rgba(var(--spr),.14);border-color:rgba(var(--spr),.45);color:var(--sp);border-radius:0}}&:is(.lb,code){{background:#0a0e11;color:#cbd5e1;border-radius:2px}}&.npcr:hover{{background:#1c2127}}&.npcr.sel{{background:rgba(var(--spr),.16)}}
&.fpick-panel{{background:#12161a;border:1px solid #43505c;border-radius:0}}&.fpick-btn{{background:#111418;color:#f1f5f9;border:1px solid #2e3740;border-radius:3px}}&.fpick-g{{background:#1c2127;color:#94a3b8}}&.fpick-it:hover{{background:#1c2127}}&.fpick-it.on{{background:rgba(var(--spr),.18);color:#fff}}
&.muted{{color:#94a3b8}}
&.tme{{background:#12161a;color:#e2e8f0;border:1px solid #2e3740;border-radius:0}}&:is(.tme-bar,.tme-foot,.tme-pal){{background:#161a1e;border-color:#2e3740;color:#e2e8f0}}&.tme-b{{background:#1e252d;color:#e2e8f0;border:1px solid #384452;border-radius:0;box-shadow:none;clip-path:none}}&.tme-b:hover{{background:#2b3540;color:#fff}}&.tme-b.on{{background:rgba(var(--spr),.2);color:var(--sp);border-color:var(--sp);box-shadow:none}}&:is(.tme-lab,.tme-hint,.tme-cnt){{color:#94a3b8}}&.tme-dlg{{background:#12161a;color:#e2e8f0;border:1px solid #43505c;border-top:3px solid var(--sp);border-radius:0}}
&.dm-tpm{{background:#12161a!important;border:1px solid #43505c!important;border-radius:0!important}}&.tms-p{{background:#12161a!important;color:#e2e8f0!important;border:1px solid #43505c!important;border-radius:0!important}}
&#ini-hud{{background:#12161a!important;color:#e2e8f0!important;border:1px solid #2e3740!important;border-top:3px solid var(--sp)!important;font-family:{MONO}!important}}&#ini-hud b[style*="#4fd1c5"]{{color:var(--sp)!important}}&#ini-hud [style*="background:#4fd1c5"]{{background:var(--sp)!important}}
&.wkb [style*="color:#ffe600"]{{color:var(--sp)!important}}&.wkb [style*="background:#ffe600"]{{background:var(--sp)!important}}&.wkb [style*="color:#4fd1c5"]{{color:var(--sp)!important}}
&#wk-fight .btn{{height:28px}}
''')
open('ws/theme-sheet.css','w').write(main)
fr=A+'{--bg:#0f1215;--cell:#161a1e;--alt:#1c2127;--input:#111418;--head:#232a31;--bd:#2e3740;--bd2:#43505c;--g:var(--sp)!important;--a:#f59e0b;--r:#ef4444;--c:var(--sp);--t:#e2e8f0;--m:#94a3b8;--clip:'+CUT+';color-scheme:dark;background:#0f1215}\n'+rules(f'''
&body{{background:{GRID},#0f1215;color:#e2e8f0}}
&::-webkit-scrollbar{{width:10px}}&::-webkit-scrollbar-track{{background:#0f1215}}&::-webkit-scrollbar-thumb{{background:#334155;border:2px solid #0f1215;border-radius:4px}}
&.win{{background:none;border:0}}&.win::before{{display:none}}&.bar{{background:{HATCH};border:1px solid #2e3740;border-top:3px solid var(--sp)}}&.bar h1{{color:#f1f5f9}}
&button{{background:#1e252d;color:#e2e8f0;border-radius:0;clip-path:var(--clip);box-shadow:none;border:1px solid #384452}}&button:hover{{background:#2b3540;border:1px solid #526377;box-shadow:none;color:#fff}}
&.tabs{{background:#14181c;gap:0;padding:0}}&.tab{{background:#14181c;border:0;border-top:2px solid transparent;border-right:1px solid #2e3740;color:#94a3b8;clip-path:none;box-shadow:none;padding:9px 15px;font-weight:700}}&.tab:hover{{background:#1c2228;border:0;border-top:2px solid transparent;border-right:1px solid #2e3740}}&.tab.on{{background:#161a1e;color:var(--sp);border-top:2px solid var(--sp);box-shadow:none}}
&:is(.tile,.npcp){{background:#161a1e;border:1px solid #2e3740;border-top:3px solid var(--sp);border-radius:0;clip-path:none}}&.tile:hover{{background:#1c2127}}&.tile.live{{background:rgba(var(--spr),.13);border-color:var(--sp)}}
&:is(.tile .go,.go.env.sel){{background:rgba(var(--spr),.16);border:1px solid rgba(var(--spr),.5);color:var(--sp)}}&:is(.tile .go,.go.env.sel):hover{{background:rgba(var(--spr),.32);color:#fff}}&:is(.tile .go.stop,.go.trig){{background:rgba(239,68,68,.16);border:1px solid rgba(239,68,68,.5);color:#f87171}}
&:is(input,select,textarea){{background:#111418;color:#f1f5f9;border:1px solid #2e3740;border-radius:3px}}&input[type=range]{{background:none;border:0;accent-color:var(--sp)}}
&.pin{{background:none;border:0;clip-path:none}}&.dock{{background:#12161a;border-top:1px solid #43505c}}&.sechL{{border-bottom:2px solid var(--sp)}}
''')
open('ws/theme-sheet-fr.css','w').write(fr)
tr="/* the trader tools; the players' view keeps each trader's own look */\n"+rules(f'''
&#switch{{background:#12161a;border:1px solid #2e3740}}&#switch div{{color:#94a3b8;font:700 12px {MONO}}}&#switch div.a{{background:rgba(var(--spr),.18);color:var(--sp)}}
&#dm{{--rgb:var(--spr);--amber:var(--sp);--amber2:#f1f5f9;--line:#2e3740;--dim:#94a3b8;--ok:#34d399;--bad:#f87171;--txt:#e2e8f0;color:#e2e8f0;background:{GRID},#0f1215;font-family:'Inter',system-ui,sans-serif}}
&#dm :is(input,select,textarea){{background:#111418!important;color:#f1f5f9!important;border:1px solid #2e3740!important;border-radius:3px}}&#dm input[type=range]{{border:0!important;background:none!important;accent-color:var(--sp)}}
&#dm button{{background:#1e252d;color:#e2e8f0;border:1px solid #384452;border-radius:0}}&#dm button:hover{{background:#2b3540;color:#fff}}
&#dm .card{{background:#161a1e;border:1px solid #2e3740;border-top:3px solid var(--sp);border-radius:0}}&#dm .card h3{{color:#f1f5f9;font-family:{DISP}}}&#dm :is(.fld label,.gen label.c){{color:#94a3b8}}
&#dm .tl:hover{{background:#1c2127}}&#dm .tl.a{{background:rgba(var(--spr),.18);border-color:var(--sp);color:#fff}}
''')
open('ws/theme-sheet-trd.css','w').write(tr)
# ---- the shell
K='html[data-wk=sheet]'
sh=f'''
/* ===== Character Sheet: the player sheet's own look, in any of its seven colors ===== */
&{{--ui:'Inter',WSUI,system-ui,sans-serif;--face:#161a1e;--ink:#e2e8f0;--ttl:var(--sp);--hi:#2e3740;--lo:#2e3740;--dk:#2e3740}}
& #wk-desk{{background:{GRID},radial-gradient(circle at 60% 42%,rgba(var(--spr),.13),transparent 58%),#0f1215}}& #wk[data-wall=seal] #wk-desk::before{{filter:grayscale(.85) brightness(.75);opacity:.55}}
& .ico{{font:600 12px {MONO};color:#cbd5e1}}& .ico img{{image-rendering:auto}}& .ico:hover{{background:#1c2127b0;border-color:#43505c;color:#fff}}& :is(.ico.on,.ico:focus-visible){{background:rgba(var(--spr),.16);border:1px solid var(--sp)}}
& .wk{{background:#12161a;border:1px solid #2e3740;border-top:3px solid #43505c;box-shadow:0 10px 30px #000a;padding:0}}& .wk.front{{border-color:#43505c;border-top-color:var(--sp)}}
& .wt{{height:32px;background:{HATCH}!important;color:#94a3b8;border-bottom:1px solid #2e3740;padding:0 5px 0 10px}}& .wk.front>.wt{{color:#f8fafc}}& .wt b{{font:700 13px {DISP};letter-spacing:.12em;text-transform:uppercase}}
& .wt button{{width:28px;height:21px;border:1px solid #384452;background:#1e252d}}& .wt button:hover{{background:#2b3540;border-color:#526377}}& .wt button[data-wb=close]:hover{{background:#7f1d1d;border-color:#ef4444}}& .wt i{{filter:invert(.88)}}
& .wkb{{margin:0;border:0}}& .wg{{padding:0;margin:0;gap:0;background:#14181c;border-bottom:1px solid #2e3740}}& .wg button{{background:#14181c;color:#94a3b8;border:0;border-top:2px solid transparent;border-right:1px solid #2e3740;border-radius:0;font:700 12px {MONO};letter-spacing:.05em;text-transform:uppercase;padding:8px 15px;margin:0}}& .wg button:hover:not(.on){{background:#1c2228;color:#fff}}& .wg button.on{{background:#161a1e;color:var(--sp);border-top-color:var(--sp);padding-bottom:8px}}
& #wk-bar{{min-height:44px;background:{HATCH};border-top:1px solid #43505c;box-shadow:none}}& :is(#wk-bar>button,#wk-quick button,.task){{height:31px;background:#1e252d;color:#e2e8f0;border:1px solid #384452;box-shadow:none;font:600 11.5px {MONO}}}& :is(#wk-bar>button,#wk-quick button,.task):hover{{background:#2b3540;border-color:#526377}}& :is(.task.on,#wk-quick button:active){{background:rgba(var(--spr),.16);color:var(--sp);border-color:rgba(var(--spr),.5);box-shadow:none}}& #wk-sb{{text-transform:uppercase;letter-spacing:.08em}}& #wk-sb.on{{background:rgba(var(--spr),.32);color:#fff;border-color:var(--sp);box-shadow:none}}& :is(#wk-quick,#wk-tray){{border-color:#2e3740}}& #wk-tray{{background:#0f1215;height:31px}}
& #wk #dm-strip{{font-family:{MONO}!important}}& #wk #dm-strip b.g{{color:#34d399}}& #wk #dm-strip b.r{{color:#f87171}}
& #wk-start{{bottom:47px;border:1px solid #43505c;border-top:3px solid var(--sp);background:#12161a;box-shadow:0 14px 40px #000c;padding:0}}& .sm-side{{background:{HATCH};color:var(--sp);font-family:{DISP};letter-spacing:.14em;border-left:1px solid #2e3740}}& #wk-q{{background:#111418;color:#fff;border:1px solid #2e3740;border-radius:3px}}& #wk-q:focus{{border-color:var(--sp);outline:0}}& #wk-list h5{{color:var(--sp);font:700 11px {MONO};letter-spacing:.08em;text-transform:uppercase}}& :is(#wk-list button:hover,#wk-list button.on,#wk-list button:focus-visible,#wk-ctx button:hover){{background:rgba(var(--spr),.18);color:#fff}}& #wk-list .sm-s{{color:#94a3b8}}& #wk-ctx{{background:#12161a;border:1px solid #43505c;border-top:3px solid var(--sp)}}
& #toast{{background:#12161a!important;color:#fff!important;border:1px solid #43505c!important;border-left:4px solid var(--sp)!important}}& .ghost{{border:2px solid var(--sp);background:rgba(var(--spr),.1)}}& .disp fieldset{{border:1px solid #2e3740;box-shadow:none;background:#161a1e}}& .disp legend{{font:700 12px {DISP};letter-spacing:.08em;text-transform:uppercase;color:var(--sp)}}& .sty button{{border-color:#2e3740}}
& #exe-titlebar{{background:#12161a!important;border-color:#2e3740!important}}
#wk-boot.b-sheet{{background:{GRID},#0f1215}}#wk-boot.b-sheet .splash{{background:none;gap:3vh}}#wk-boot.b-sheet img{{height:38vh;filter:grayscale(.7);animation:wkf .5s ease-out}}#wk-boot.b-sheet .splash::after{{content:"DM DASHBOARD // CONNECTING";color:#94a3b8;font:700 13px {MONO};letter-spacing:.14em}}#wk-boot.b-sheet .band{{border:1px solid #43505c;height:12px;background:#0a0e11}}#wk-boot.b-sheet .band i{{background:repeating-linear-gradient(90deg,var(--sp) 0 9px,transparent 9px 12px)}}
.pv-sheet{{background:{GRID},#0f1215}}.pv-sheet::before{{background:linear-gradient(var(--sp) 0 6%,#262f38 6% 26%,#161a1e 26%);border:1px solid #43505c}}.pv-sheet::after{{background:#1e252c;border-top:1px solid #43505c}}
.tones{{display:flex;flex-wrap:wrap;gap:8px}}.tones button{{display:flex;align-items:center;gap:7px;padding:5px 11px 5px 7px;background:#1e252d;border:1px solid #384452;color:#e2e8f0;font:600 12px {MONO}}}.tones button i{{width:16px;height:16px;background:var(--t)}}.tones button.on{{border-color:var(--t);box-shadow:inset 0 0 0 1px var(--t)}}
.sty{{grid-template-columns:repeat(6,minmax(0,1fr))}}@media(max-width:1200px){{.sty{{grid-template-columns:repeat(3,minmax(0,1fr))}}}}
'''.replace('& ',K+' ').replace('\n&{','\n'+K+'{')
open('ws/style-sheet.css','w').write(sh)
hue={'oberon':'0deg','onyx':'-54deg','bastion':'163deg','monarch':'217deg','ursus':'-29deg'}
I=lambda t:f'{K}[data-sheetcolor={t}] :is(.ico,.wt,.task,#wk-list) img:not(.own)'
open('ws/style-sheet.css','a').write(I('chimera')+'{filter:hue-rotate(106deg) saturate(.85)}'+''.join(I(t)+'{filter:hue-rotate('+h+')}' for t,h in hue.items())+I('ivory')+'{filter:saturate(.18) brightness(1.12)}\n')
