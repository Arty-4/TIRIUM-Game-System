from playwright.sync_api import sync_playwright
import json,re,sys
p=sync_playwright().start(); b=p.chromium.launch(executable_path='/usr/bin/google-chrome'); g=b.new_page(viewport={'width':1480,'height':1000}); er=[]; g.on('pageerror',lambda e:er.append(str(e)[:200])); g.route(lambda u:u.startswith('http'),lambda r:r.abort())
g.add_init_script('delete window.showSaveFilePicker;Object.defineProperty(window,"showSaveFilePicker",{value:undefined})')
g.goto('file:///tmp/sheet_t.html',timeout=90000); g.wait_for_timeout(3500)
E=lambda c:g.evaluate('c=>__E(c)',c)
g.evaluate("()=>{window.__openPortraitCropper=(f,cb)=>{const im=new Image();im.onload=()=>{const c=document.createElement('canvas');c.width=420;c.height=452;c.getContext('2d').drawImage(im,0,0,420,452);cb(c.toDataURL('image/jpeg',.86))};im.src=URL.createObjectURL(f)}}")
CA={'lv':'Spiritus Systems LV-119 Plate Carrier','avs':'Crye Precision AVS','cpc':'Ars Arma CPC MOD.2','heavy':'Heavy Assault Carrier','rat':'Ratnik 6B45 Armored Rig','ciras':'Eagle Industries CIRAS (Multicam)','rig':'BlackRock Chest Rig','kywi':'Esstac Kywi AK Carrier (Camo)','skanda':'Ars Arma A18 Skanda','6b3':'6B3TM-01M Armored Rig','shell':'Shellback Tactical Rampage','snow':'Snowfox Arctic Plate Carrier (Winter Camo)','war':'Warrior Assault Systems Base Plate Carrier (Multicam)','akc':'Eagle Industries AK Assault Carrier'}
PL={'3':'Level III Hard Armor (Steel)','3p':'Level III+ Hard Armor (Ceramic/PE)','4':'Level IV Hard Armor (Ceramic)','3a':'Level IIIA Soft Armor','0':'No Plate'}
HE={'exf':'Team Wendy EXFIL Ballistic','fast':'Ops-Core FAST MT Super High Cut','ech':'Gentex ECH Enhanced Combat Helmet','alt':'Altyn Helmet','ronin':'DEVTAC Ronin Ballistic Helmet','ssh':'SSh-68 Steel Helmet','boonie':'Door Kicker Boonie','bean':'UF Pro Beanie','ulach':'ULACH Lightweight Helmet','ach':'Gentex TC-2002 ACH','0':'No Helmet'}
BE={'2':'Ferro Concepts Slickster Belt','3':'Tactical Tailor Fight Light Battle Belt','4':'First Spear Tubes Operator Belt','1':"Rigger's Belt / Duty Belt",'br':'Armageddon Gear Breacher Belt','med':'North American Rescue Medic Duty Belt','sh':'Shotgun Shell Bandolier Belt'}
# callsign, tag, name, theme, portrait, role, level, stats, STR/DEX bonus, proficiencies, main gun with ammo, magazines and parts, sidearm with parts, melee, helmet, night vision, carrier, plate, belt, pouches, special actions, traits, stats taken while levelling, skills
C=[
 dict(t='ROOK',tag='RK',n='Danny "Rook" Alvarez',th='chimera',im='npc_010',lab='Rifleman',lv=1,at=dict(dex=2,con=1,wis=1),sd=dict(dex=1,str=2),pr=['rifles','rifles'],pri='m16a4',am='FMJ',mg=4,m=dict(optic='x_pr1'),sec='m9a3',sm={},me='bayo_m9',he='ach',nv='',ca='ciras',pl='3',be='2',po=['x_gren2'],sa=['Tactical Reload'],tr=[('Trained shooter','all_atk')],up='dex',sk=['athletics','stealth','perception']),
 dict(t='MARROW',tag='MRW',n='Ilse "Marrow" Brandt',th='bastion',im='npc_161',lab='Medic',lv=6,at=dict(wis=3,int=1),sd=dict(dex=2,str=1),pr=['smg','rifles'],pri='hk53',am='FMJ',mg=5,m=dict(optic='x_rd1',muzzle='x_fh0',grip='x_ag0',rail='x_co0'),sec='g19',sm=dict(rail='x_li3'),me='mk3',he='fast',nv='nvg_mono' ,ca='shell',pl='3p',be='med',po=['mixedgren'],sa=['Combat Lifesaver','Tourniquet Drill','Pull Them Out','Steady Hands'],tr=[('Steady aim','all_atk'),('Quick on the feet','evasion')],up='wis,dex',sk=['medicine','insight','perception','acrobatics']),
 dict(t='TALLOW',tag='TLW',n='Osei "Tallow" Mensah',th='ursus',im='npc_016',lab='Sniper',lv=10,at=dict(wis=2,dex=1,con=1),sd=dict(dex=3),pr=['marksman','marksman'],pri='mrad',am='High-Grain',mg=4,m=dict(optic='x_sc1',muzzle='x_su8',grip='x_bp2',stock='x_ps4',rail='x_ir1'),sec='mk23',sm=dict(muzzle='x_su2',rail='x_la0'),me='fairbairn',he='boonie',nv='',ca='rig',pl='0',be='3',po=['x_spot','smokepouch'],sa=['Hold Breath, Squeeze','Cold Bore Shot','Patient Hunter','Dead Center','Pistol Transition'],tr=[('Long gun','long_atk'),('Ghillie work','stealth')],up='dex,wis',sk=['stealth','perception','survival','navigation']),
 dict(t='HOLLOW',tag='HLW',n='Juno "Hollow" Reyes',th='onyx',im='npc_162',lab='Scout',lv=8,at=dict(dex=3,int=1),sd=dict(dex=2,str=1),pr=['smg','smg'],pri='mp5sd',am='High-Grain',mg=5,m=dict(optic='x_rd3',rail='x_ir2',grip='x_ag1',stock='x_as5'),sec='p226',sm=dict(muzzle='x_su4'),me='stiletto',he='exf',nv='nvg_quad',ca='lv',pl='3p',be='3',po=['flashbangs','lockpicks'],sa=['Silent Takedown','Quiet Step','Knife Fighter','Shadowing Step','Slip Past'],tr=[('Close quarters','cqb_atk'),('Hard to pin down','evasion')],up='dex,str',sk=['stealth','acrobatics','sleight','electronics']),
 dict(t='BRICKLAYER',tag='BRK',n='Tomasz "Bricklayer" Nowak',th='chimera',im='npc_058',lab='Breacher',lv=7,at=dict(str=3,con=1),sd=dict(str=2,dex=1),pr=['shotguns','shotguns'],pri='m1014',am='Buckshot',mg=3,m=dict(optic='x_rd0',rail='x_co5',muzzle='x_su3'),sec='m45a1',sm=dict(rail='x_li0'),me='sledge',he='ronin',nv='',ca='heavy',pl='4',be='br',po=['x_breach','flashbangs'],sa=['Door Kick','Room Domination','Heavy Breach','Point-Blank Shove & Shoot'],tr=[('Door man','melee_atk'),('Thick skin','recoil_mit')],up='str,con',sk=['breaching','athletics','h2h','demolitions']),
 dict(t='MULE',tag='MUL',n='Grete "Mule" Halvorsen',th='bastion',im='npc_037',lab='Machine gunner',lv=12,at=dict(str=3,con=1),sd=dict(str=2,dex=1),pr=['heavy','heavy'],pri='pkm',am='Steel-Core',mg=3,m=dict(optic='x_pr3',grip='x_bp1',rail='x_ir0'),sec='g20',sm={},me='entrench',he='ech',nv='nvg_pvs31a',ca='war',pl='4',be='4',po=['em_13','x_gren2'],sa=['Suppressing Volley','Lane Denial','Walking Fire',"Machine Gunner's Wall",'Heavy Gunner','Hold Position'],tr=[('Belt fed','all_atk'),('Built like a door','recoil_mit'),('Feet planted','evasion')],up='str,con,dex',sk=['athletics','endurance','h2h','tactics']),
 dict(t='VESPER',tag='VSP',n='Anahit "Vesper" Sarkisian',th='onyx',im='npc_095',lab='Knife fighter',lv=4,at=dict(dex=3,cha=1),sd=dict(dex=2,str=1),pr=['smg','handguns'],pri='vector',am='FMJ',mg=5,m=dict(optic='x_rd6',muzzle='x_su2',rail='x_la0'),sec='g18c',sm={},me='karambit',he='bean',nv='',ca='skanda',pl='3a',be='2',po=['smokepouch'],sa=['Knife Fighter','Strike and Retreat','Tactical Sprint'],tr=[('Blade work','melee_atk')],up='dex',sk=['h2h','acrobatics','deception']),
 dict(t='OSTRICH',tag='OST',n='Warren "Ostrich" Pike',th='ursus',im='npc_082',lab='Squad leader',lv=15,at=dict(dex=2,int=1,cha=1),sd=dict(dex=2,str=1),pr=['rifles','rifles'],pri='mcx',am='Armor Piercing',mg=6,m=dict(optic='x_lp2',addon='os2',muzzle='x_su7',grip='x_vg2',stock='x_as6',rail='x_ir5'),sec='p320',sm=dict(optic='x_rd8',rail='x_li0'),me='tomahawk',he='fast',nv='nvg_quad',ca='avs',pl='4',be='4',po=['mixedgren','x_gren2'],sa=['Squad Leader','Focus Fire','Bounding Overwatch','Double Tap Discipline','Fire Team Leader','Rally','Controlled Chaos'],tr=[('Old hand','all_atk'),('Reads the room','evasion'),('Second nature','long_atk')],up='dex,str,wis,con',sk=['tactics','leadership','perception','stealth','navigation']),
 dict(t='PILGRIM',tag='PLG',n='Yusuf "Pilgrim" Haddad',th='chimera',im='npc_048',lab='Rifleman',lv=3,at=dict(con=2,dex=1,wis=1),sd=dict(dex=2,str=1),pr=['rifles','rifles'],pri='akm',am='FMJ',mg=5,m=dict(muzzle='x_br0'),sec='tt',sm={},me='machete',he='ssh',nv='',ca='6b3',pl='3',be='1',po=['u_gren'],sa=['Hip Fire Mastery','Crawl Under Fire'],tr=[('Stubborn','recoil_mit')],up='dex',sk=['endurance','survival','stealth']),
 dict(t='FOXGLOVE',tag='FXG',n='Maeve "Foxglove" Doyle',th='bastion',im='npc_168',lab='Close protection',lv=6,at=dict(dex=2,cha=2),sd=dict(dex=2,str=1),pr=['smg','handguns'],pri='p90',am='Armor Piercing',mg=4,m=dict(optic='x_rd7',muzzle='x_su0',rail='x_ir3'),sec='fiveseven',sm=dict(rail='x_co1'),me='stun_baton',he='exf',nv='nvg_mono',ca='lv',pl='3p',be='3',po=['flashbangs','cuffs'],sa=['Quick Draw','Baton Control','Shield an Ally','Snap Overwatch'],tr=[('Guardian','evasion'),('Fast hands','all_atk')],up='dex',sk=['persuasion','h2h','insight','acrobatics']),
 dict(t='HARROW',tag='HRW',n='Elias "Harrow" Lindqvist',th='ursus',im='npc_011',lab='Assault',lv=11,at=dict(str=2,dex=2),sd=dict(str=2,dex=1),pr=['rifles','rifles'],pri='spear',am='Steel-Core',mg=4,m=dict(optic='x_lp1',muzzle='x_su1',grip='x_ag2',rail='x_ir4',stock='x_as2'),sec='hk45',sm=dict(rail='x_li1'),me='fireaxe',he='ulach',nv='nvg_wp',ca='cpc',pl='4',be='4',po=['x_gren2','smokepouch'],sa=['Fire and Maneuver','Run and Gun','Advance by Bounds','Walk It Off','Mag Juggle','Riposte'],tr=[('Aggressive','all_atk'),('Hard to kill','recoil_mit')],up='dex,str,con',sk=['athletics','h2h','stealth','breaching']),
 dict(t='DOMINO',tag='DMN',n='Rosa "Domino" Quintero',th='onyx',im='npc_078',lab='Shotgunner',lv=5,at=dict(str=1,dex=2,int=1),sd=dict(dex=2,str=1),pr=['shotguns','shotguns'],pri='saiga12',am='Slug',mg=5,m=dict(optic='x_rd14',rail='x_li2'),sec='cz75',sm={},me='crowbar',he='fast',nv='',ca='kywi',pl='3',be='3',po=['x_gren2'],sa=['Dynamic Entry','Corner Slice','Slide to Cover'],tr=[('Up close','cqb_atk'),('Light feet','evasion')],up='dex,str',sk=['mechanics','athletics','stealth']),
 dict(t='MAGPIE',tag='MGP',n='Lin "Magpie" Zhao',th='chimera',im='npc_049',lab='Marksman',lv=9,at=dict(dex=2,wis=2),sd=dict(dex=3),pr=['marksman','marksman'],pri='vss',am='High-Grain',mg=5,m=dict(optic='x_sc4',rail='x_ir2'),sec='pl15',sm=dict(muzzle='x_su4'),me='throwing',he='boonie',nv='',ca='rig',pl='0',be='3',po=['claymore','smokepouch'],sa=['Reposition & Reacquire','Ghost','Thrown Blade','Long Shot Reflex','Eagle Eye'],tr=[('Quiet shooter','long_atk'),('Small target','evasion')],up='dex,wis',sk=['stealth','perception','sleight','survival']),
 dict(t='GRANITE',tag='GRN',n='Viktor "Granite" Oblonsky',th='ursus',im='npc_012',lab='Heavy',lv=13,at=dict(str=2,con=2),sd=dict(str=3),pr=['heavy','shotguns'],pri='rpk16',am='Tungsten Black Tip',mg=4,m=dict(optic='x_rd14',grip='x_vg0',rail='x_la0'),sec='aps',sm={},me='halligan',he='alt',nv='',ca='rat',pl='4',be='4',po=['fraggren','flashbangs'],sa=['Armor Mastery','Brace for Impact','Obstacle Crash','Armor Breaker','Sustained Suppression','Last Stand'],tr=[('Unmovable','recoil_mit'),('Heavy hands','melee_atk'),('Trigger time','all_atk')],up='str,con',sk=['athletics','endurance','breaching','h2h']),
 dict(t='SPARROW',tag='SPW',n='Ada "Sparrow" Whitlock',th='bastion',im='npc_163',lab='Designated marksman',lv=2,at=dict(dex=2,wis=1,int=1),sd=dict(dex=2,str=1),pr=['marksman','rifles'],pri='mk12',am='FMJ',mg=4,m=dict(optic='x_sc7',grip='x_bp3'),sec='g22',sm={},me='folder',he='ach',nv='nvg_pvs7',ca='avs',pl='3',be='2',po=['x_gren2'],sa=['Steady Rest'],tr=[('Range days','long_atk')],up='dex',sk=['perception','stealth','navigation']),
 dict(t='LANTERN',tag='LNT',n='Emeka "Lantern" Obi',th='onyx',im='npc_200',lab='Combat engineer',lv=8,at=dict(int=3,dex=1),sd=dict(dex=2,str=1),pr=['rifles','rifles'],pri='x95',am='Steel-Core',mg=4,m=dict(optic='x_rd5',addon='mg5',muzzle='x_su9',rail='x_co4'),sec='g17',sm={},me='hatchet',he='exf',nv='nvg_envgb',ca='avs',pl='3p',be='4',po=['demo','x_breach','mixedgren'],sa=['Shaped Charge','Quick Breach','Booby Trap','Fade Behind Cover','Tripwire Alarm'],tr=[('Workshop hands','all_atk'),('Keeps low','evasion')],up='int,dex',sk=['demolitions','mechanics','electronics','breaching']),
]
print('start',flush=True); print('missing weapons',E("%s.filter(k=>!WEAPON_PRESETS[k]).join()"%json.dumps([c[k] for c in C for k in('pri','sec')])),'missing parts',E("%s.filter(k=>!ATTACH_BY_ID[k]).join()"%json.dumps([v for c in C for q in('m','sm') for v in c[q].values()])),'melee',E("%s.filter(k=>!MELEE_ROWS.find(r=>r[0]===k)).join()"%json.dumps([c['me'] for c in C])),'nv',E("%s.filter(k=>k&&!HELM_ACCESSORIES.nvg.find(a=>a.id===k)).join()"%json.dumps([c['nv'] for c in C])),'pouches',E("%s.filter(k=>!POUCH_TEMPLATES.find(a=>a.id===k)).join()"%json.dumps([q for c in C for q in c['po']])))
print('skill types',E("Object.keys(SKILL_CATEGORY_LABELS).join()"),'pool',E("STRDEX_BONUS_POINTS"))
ids=g.evaluate("()=>{window.__openPortraitLib({onUse:()=>{}});const r=[...document.querySelectorAll('[data-pl-pick]')].map(b=>b.dataset.plPick);document.getElementById('pl-x').click();return r}"); npc=[i for i in ids if i.startswith('npc')]; print('portraits',npc)
used={c['im'] for c in C}; free=[i for i in npc if i not in used]
for c in C:
    if c['im'] not in ids: c['im']=free.pop(0); 
SA={}
for m in re.finditer(r'\["((?:[^"\\]|\\.)+)","([a-z]+)","((?:[^"\\]|\\.)*)","((?:[^"\\]|\\.)*)"',open('/home/claude/cb/salib.js').read()): SA[m.group(1)]=m.group(4)
print('unknown actions',[s for c in C for s in c['sa'] if s not in SA])
if '--check' in sys.argv: b.close(); sys.exit()
only=sys.argv[1:] ; out=[]
for i,c in enumerate(C):
    if only and c['tag'] not in only: continue
    if out: E("requestNewCharacter();0"); g.wait_for_timeout(500)
    else: g.evaluate("document.getElementById('btn-new-character').click()"); g.wait_for_timeout(900)
    for s in ['#exp-skip','[id^=exp-]:has-text("without")','[id^=exp-]:has-text("Skip")','[id^=exp-]:has-text("Continue")']:
        if g.locator(s).count() and g.locator(s).first.is_visible(): g.locator(s).first.click(); g.wait_for_timeout(400); break
    trail=[]
    for k in range(22):
        st=E("wiz?WIZ_STEPS[wiz.step]:'done'")
        if st=='done': break
        J=json.dumps
        if st=='identity':
            E(f"Object.assign(wiz,{{callsignTitle:{J(c['t'])},callsignTag:'{c['tag']}',name:{J(c['n'])},subHeaderTitle:{J('TEST OPERATOR, '+c['lab'].upper())},theme:'{c['th']}'}});0")
            E("window.__openPortraitLib({meta:null,onUse:(u,m)=>{wiz.portraitDataUrl=u;wiz.portraitLib=m;renderWizard()}});0"); g.wait_for_timeout(120)
            g.evaluate("i=>document.querySelector('[data-pl-pick=\"'+i+'\"]').click()",c['im']); g.wait_for_timeout(200)
            g.evaluate("()=>{const f=document.querySelector('[data-pl-frame=\"bust\"]');if(f)f.click()}"); g.wait_for_timeout(500)
            g.evaluate("()=>document.getElementById('pl-use').click()")
            for _ in range(30):
                g.wait_for_timeout(150)
                if E("(wiz.portraitDataUrl||'').length")>0: break
            else: print('no portrait')
        if st=='origin': E("wiz.nat='US';wiz.res='no';renderWizard();0")
        if st=='attributes': E(f"Object.assign(wiz.attrs,{J(c['at'])});Object.assign(wiz.sd,{J(c['sd'])});renderWizard();0")
        if st=='outcome': E("wiz.outcome='numeric';renderWizard();0")
        if st=='build': E(f"wiz.freeAction={{name:{J(c['sa'][0])},desc:{J(SA.get(c['sa'][0],''))}}};wiz.skills=[{{name:{J(c['tr'][0][0])},type:'{c['tr'][0][1]}',bonus:2,desc:''}}];renderWizard();0")
        if st=='prof': E(f"wiz.profs={J(c['pr'])};renderWizard();0")
        if st=='skillpts': E("wiz.sk={};(L=>{let n=3;for(const k of L.concat(Object.keys(SKILL_BY_ID)))if(n&&!wiz.sk[k]&&wizTot(SKILL_BY_ID[k].stat)>=1){wiz.sk[k]=1;n--}})(%s);renderWizard();0"%J(c['sk']))
        if st=='weapons':
            for key in('pri','sec'): g.evaluate("([k,v])=>{const s=document.querySelector('select[data-wpreset=\"'+k+'\"]');s.value=v;s.dispatchEvent(new Event('change',{bubbles:true}))}",[key,c[key]]); g.wait_for_timeout(200)
            E(f"wiz.pri.mags={c['mg']};wiz.pri.ammo='{c['am']}';Object.assign(wiz.pri.mods,{J(c['m'])});wiz.sec.mags=2;Object.assign(wiz.sec.mods,{J(c['sm'])});wiz.melee={{id:'{c['me']}'}};renderWizard();0")
        if st=='armor': E(f"(()=>{{const a=wiz.armor,q=(T,n)=>T.find(r=>r[0]===n),C=q(CARRIER_PRESETS,{J(CA[c['ca']])}),P=q(PLATE_PRESETS,{J(PL[c['pl']])}),H=q(HELMET_PRESETS,{J(HE[c['he']])}),B=q(BELT_PRESETS,{J(BE[c['be']])});a.carrierName=C[0];a.carrierArmor=C[1];a.carrierWeight=C[2];a.carrierErgo=C[3];a.carrierSlots=C[4];a.plateName=P[0];a.plateArmor=P[1];a.plateWeight=P[2];a.platePenalty=P[3];a.helmetName=H[0];a.helmet=H[1];a.beltName=B[0];a.beltSlots=B[1];a.beltWeight=B[2];a.helmetMods.nvg=H[3]?{J(c['nv'])}:'';a.helmetMods.ears='comtac_xpi';renderWizard()}})();0")
        if st=='supplies': E("".join(f"(t=>wiz.extraKits.push({{tid:t.id,slotItem:t.slotItem,label:t.label||t.slotItem,note:t.note||'',custom:false,pack:false,mount:t.mount||'',items:t.items.map(([kind,name,qty])=>({{kind,name,qty}}))}}))(POUCH_TEMPLATES.find(x=>x.id==='{q}'));" for q in c['po'])+"renderWizard();0")
        g.wait_for_timeout(100); h=E("validateWizStep()")
        while h and st in('armor','supplies') and re.search('slots|pouch',h,re.I) and E("wiz.extraKits.length")>0:
            E("wiz.extraKits.splice(Math.max(0,wiz.extraKits.findIndex(k=>!/Medical|Med|Aid|IFAK/i.test(k.label+k.slotItem))),1);renderWizard();0") if st=='armor' else E("wiz.extraKits.pop();renderWizard();0"); h=E("validateWizStep()"); trail.append('dropped a pouch')
        trail.append(st+':'+h if h else '')
        g.evaluate("document.getElementById('portrait-lib')&&document.getElementById('pl-x').click()"); g.evaluate("document.getElementById('wiz-next').click()"); g.wait_for_timeout(250)
        if h: g.screenshot(path='/tmp/stuck.png'); break
    print(c['t'],[t for t in trail if t]); g.wait_for_timeout(900)
    # levels, one at a time, with the sheet's own level-up window. Special actions and traits take turns
    acts=c['sa'][1:]; trs=c['tr'][1:]; ups=c['up'].split(',')
    for L in range(2,c['lv']+1):
        E(f"openLevelUpModal({L});0"); stat=ups[(L-2)%len(ups)]
        if L%2==0 and acts: a=acts.pop(0); E(f"Object.assign(lvlUpDraft,{{statPick:'{stat}',outcomeType:'action',newActionName:{J(a)},newActionDesc:{J(SA.get(a,''))}}});0")
        elif trs: t=trs.pop(0); E(f"Object.assign(lvlUpDraft,{{statPick:'{stat}',outcomeType:'trait',newSkillName:{J(t[0])},newSkillType:'{t[1]}'}});0")
        elif acts: a=acts.pop(0); E(f"Object.assign(lvlUpDraft,{{statPick:'{stat}',outcomeType:'action',newActionName:{J(a)},newActionDesc:{J(SA.get(a,''))}}});0")
        else: E(f"(u=>Object.assign(lvlUpDraft,{{statPick:'{stat}',outcomeType:'upgrade',upgradeIdx:u.sort((a,b)=>a.s.bonus-b.s.bonus)[0].idx}}))(levelUpUpgradeableSkills());0")
        E("confirmLevelUpWizard();0"); g.wait_for_timeout(60)
    E(f"(()=>{{let n=profPointsTotal()-profPointsSpent();const G={J(c['pr'])};for(let i=0;n>0&&i<30;i++){{const k=G[i%2];if(profRank(k)<PROF_MAX_RANK){{state.profRanks[k]=profRank(k)+1;n--}}}}state.proficiencies=Object.keys(state.profRanks);state.skillPtsAwarded=(Number(state.skillPtsAwarded)||0)+{(c['lv']-1)//2};let m=skillPtsLeft();const S={J(c['sk'])};for(let i=0;m>0&&i<40;i++){{const k=S[i%S.length];if(skillRank(k)<SKILL_MAX_RANK){{state.skillRanks[k]=skillRank(k)+1;m--}}}}state.targets=[];state.z0=0;saveAndRender()}})();0")
    # full strength
    E("(()=>{try{state.currentVitality=undefined}catch(e){}})();0"); g.wait_for_timeout(500)
    g.evaluate("document.querySelectorAll('[data-toast],.toast').forEach(e=>e.remove())")
    s=json.loads(E("JSON.stringify(state)")); out.append(s)
    s['_role']=c['lab']; s['_c']={k:c[k] for k in('pri','sec','me','tag','nv')}
    s['_grids']=g.evaluate('''()=>{const R=[];document.querySelectorAll('#gear-slots-tbody .pouch-tile').forEach(t=>{const T={name:(t.querySelector('.pt-name')||{}).textContent||'',front:!!t.dataset.frontZone,img:(t.querySelector('.pt-top img')||{}).src||'',grids:[]};t.querySelectorAll('.gt-grid').forEach(q=>{const st=q.style,G={cols:+st.getPropertyValue('--cols'),rows:+st.getPropertyValue('--rows'),id:q.dataset.gtGrid,items:[]};q.querySelectorAll('.gt').forEach(e=>{const c=e.style,sp=v=>{const m=/(\\d+)\\s*\\/\\s*span\\s*(\\d+)/.exec(v)||[0,1,1];return[+m[1],+m[2]]},x=sp(c.gridColumn),y=sp(c.gridRow);if(/gt-cut/.test(e.className))return;G.items.push({cls:e.className,t:e.dataset.gtT,i:e.dataset.gtI,x:x[0],w:x[1],y:y[0],h:y[1],img:(e.querySelector('.tir-ic')||{}).src||'',badge:(e.querySelector('.tir-badge')||{}).src||'',n:(e.querySelector('.gt-n')||{}).textContent||'',title:e.title})});T.grids.push(G)});R.push(T)});return R}''')
    s['_wimg']={k:g.evaluate("i=>(document.getElementById(i)||{}).src||''",k+'-tic') for k in('pri','sec')}
    s['_fire']={}
    for pre in('pri','sec'):
        E(f"window.tiriumApp.openFireModal({'true' if pre=='pri' else 'false'});0"); g.wait_for_timeout(200); s['_fire'][pre]={}
        for bd in ['Contact','Close','Near','Far','Extreme']:
            g.evaluate("b=>document.querySelector('#fire-modal-range-btns [data-range='+b+']').click()",bd); g.wait_for_timeout(30)
            s['_fire'][pre][bd]=g.evaluate("[document.getElementById('fire-modal-formula-preview').textContent,document.getElementById('fire-modal-subbreakdown').textContent,document.getElementById('fire-modal-max-rof').textContent,document.getElementById('fire-modal-range-pen-label').textContent]")
        s['_fire'][pre]['ref']=E("fireModalState.ref||0"); E("window.tiriumApp.closeFireModal();0")
    s['_der']=json.loads(E("JSON.stringify({vit:maxVitality?maxVitality():state.totalVitality})")) if E("typeof maxVitality")=='function' else {}
    json.dump(out,open('/tmp/ops2.json','w')); print({k:s.get(k) for k in ['level','totalVitality','evasion','str','dex','con','int','wis','baseArmor','helmetArmor','priName','secName','armorCarrierName','profRanks']},[x['name'] for x in s['skills']]); g.screenshot(path='/tmp/op_%s.png'%c['tag'])
json.dump(out,open('/tmp/ops2.json','w')); print(len(out),er[:4])
if not only:
    # every character file he can load into his own sheet
    g.click('#btn-library'); g.wait_for_timeout(500)
    with g.expect_download(timeout=20000) as dl: g.evaluate("document.getElementById('btn-export-all').click()")
    dl.value.save_as('/tmp/export_roster.bin'); print('export',dl.value.suggested_filename)
b.close()
