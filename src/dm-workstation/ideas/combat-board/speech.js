/* ===== WHO IS TALKED ABOUT: his rule. Your own character is always "you", never a he or a she, and everybody else is "they". The rest of the code writes "Marrow throws his knife", this turns it into "You throw your knife" on Marrow's screen.
   "@ turns it away" stands for the person named at the start of the line ===== */
const SP=(function(){
  const IR={is:'are',was:'were',has:'have',does:'do',goes:'go',"isn't":"aren't"},ADV='(?:only |never |still |just |now |already |also |always |then |not )?',
    VS=new Set('throws fires sees moves goes dashes sprints uses treats loads reloads opens closes takes hits misses holds keeps gets gives drops loses stays puts watches comes picks is has was does runs steps strikes knows pulls slides turns covers makes burns chokes stands lands falls collapses catches walks pushes blows lets tries wakes draws kicks smashes breaks switches searches looks shoots helps drags lowers raises lies places sets climbs jumps shouts calls marks spots aims rests starts stops spends bleeds passes screams dies charges leaves ducks knocks'.split(' ')),
    base=v=>IR[v]||(/^(can|could|will|would|may|must|should|did|had)$/.test(v)||!/s$/.test(v)||/ss$/.test(v)?v:/[^aeiou]ies$/.test(v)&&v.length>4?v.slice(0,-3)+'y':/(sh|ch|x|ss|zz|o)es$/.test(v)?v.slice(0,-2):v.slice(0,-1)),
    X=s=>s.replace(/[.*+?^${}()|[\]\\]/g,'\\$&');
  const more=t=>t.replace(/\b(and|but|or|then) ([a-z]+)\b/g,(m,a,v)=>VS.has(v)?a+' '+base(v):m);
  /* he, his, him: into you or they */
  function pro(t,you){const a=you?'you':'they',o=you?'you':'them',p=you?'your':'their',r=you?'yourself':'themselves',C=(m,w)=>m[0]<'a'?w[0].toUpperCase()+w.slice(1):w;let hit=false;
    t=t.replace(new RegExp('\\b([Hh]e|@) ('+ADV+")([a-z']+)",'g'),(m,h,ad,v)=>{hit=true;return(h==='@'?'@':C(h,a))+' '+ad+base(v)}).replace(/\b([Hh]e)\b/g,m=>C(m,a)).replace(/\b[Hh]imself\b/g,m=>C(m,r)).replace(/\b[Hh]is\b/g,m=>C(m,p)).replace(/\b[Hh]im\b/g,m=>C(m,o));return hit&&!you?more(t):t}
  const me=()=>{const u=typeof S!=='undefined'&&S.sel;return u&&(NET.cl||!NET.ho&&S.view==='player'&&!S.watch)&&isPl(u)?u.name:''};
  function fix(t){t=String(t==null?'':t);if(/^Initiative/.test(t))return t;const n=me(),N=n&&X(n);let mine=false;
    return t.replace(/([.!?]) /g,'$1\u0001').split('\u0001').map((s,i)=>{const at=/@ [a-z]/.test(s);if(at)s=s.replace(/@ ([a-z']+)/g,(m,v)=>(mine?'You ':'They ')+base(v));
      if(n&&new RegExp('^'+N+"(?=[ ':,.]|$)").test(s)){mine=true;return more(pro(s.replace(new RegExp('^'+N+"'s?\\b"),'Your').replace(new RegExp('^'+N+' ('+ADV+")([a-z']+)"),(m,ad,v)=>'You '+ad+base(v)).replace(new RegExp('^'+N),'You'),true).replace(new RegExp('\\b'+N+"'s?\\b",'g'),'your'))}
      if(n)s=s.replace(new RegExp('\\b'+N+"'s\\b",'g'),'your').replace(new RegExp('\\b'+N+'\\b','g'),'you').replace(/^you/,'You').replace(/^your/,'Your').replace(/\byou (is|was|has)\b/g,(m,v)=>'you '+IR[v]);
      return at&&mine?more(pro(s,true)):pro(s,false)}).join(' ')}
  return{fix,they:t=>pro(String(t||''),false),base}
})();
