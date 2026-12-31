/* ===== WHAT YOU HEAR WHEN NOTHING HAPPENS: the soundboard's own nature and wind recordings, very quiet, by place, time of day and roof ===== */
const AMB=(function(){
  let bufs={},busy={},V=[],want=[],tm=0;const LEN=30,X=4;
  /* the bed for where the camera is: [recording, loudness, how dull] */
  function pick(){if(!B||!SN.on)return[];const L=listener(),ins=WX.indoor(L.x,L.y),n=S.light==='night',gr=S.site&&S.site.gr||'town',wx=S.wx!=='clear',q=wx?.45:1,green=/grass|woods|farm|rusvil|africa|park/.test(gr),bare=/desert|rocky|mideast/.test(gr),out=WX.K().s||WX.base()>.3?[['winter',.16,9e3]]:green?[[n?'night':'day',.34,14e3],['light',.05,3e3]]:bare?[['windy',.1,2600],['light',.1,6e3]]:[['light',.12,5e3],[n?'night':'day',.12,6e3]];
    /* under a roof: the building itself, and outside only a hint of what is out there */
    return ins?[['in',.085*q,1800],[out[0][0],out[0][1]*.16*q,520]]:out.map(o=>[o[0],o[1]*q,o[2]])}
  function load(k){if(bufs[k]||busy[k]||typeof AMBS==='undefined'||!AMBS[k])return;busy[k]=1;const s=atob(AMBS[k]),a=new Uint8Array(s.length);for(let i=0;i<s.length;i++)a[i]=s.charCodeAt(i);AC.decodeAudioData(a.buffer).then(b=>{bufs[k]=b;tick()}).catch(()=>{})}
  /* one recording that never ends: the next round starts while the last one fades out */
  function lay(v){const b=bufs[v.k],t=Math.max(AC.currentTime,v.next||0),s=AC.createBufferSource(),e=AC.createGain(),d=b.duration-.1;s.buffer=b;e.gain.setValueAtTime(0,t);e.gain.linearRampToValueAtTime(1,t+X);e.gain.setValueAtTime(1,t+d-X);e.gain.linearRampToValueAtTime(0,t+d);s.connect(e);e.connect(v.f);s.start(t,.05);s.stop(t+d);v.s=s;v.next=t+d-X}
  function tick(){if(!AC||!BUS)return;const t=AC.currentTime;want=pick();const lf=LIFE.BD.length?.45:1;want.forEach(([k,g,f])=>{g*=lf;load(k);if(!bufs[k])return;let v=V.find(q=>q.k===k);if(!v){v={k,f:AC.createBiquadFilter(),a:AC.createGain()};v.f.type='lowpass';v.f.frequency.value=f;v.a.gain.value=0;v.f.connect(v.a);v.a.connect(BUS.o);V.push(v)}v.a.gain.setTargetAtTime(g,t,1.4);v.f.frequency.setTargetAtTime(f,t,.8);v.off=0;if(!v.next||v.next<t+1.5)lay(v)});V.forEach(v=>{if(!want.some(w=>w[0]===v.k)){v.a.gain.setTargetAtTime(0,t,1.4);if(v.next&&v.next<t)v.next=0}})}
  /* only looks at where the camera is now and then */
  setInterval(()=>{if(SN.on&&AC&&AC.state==='running'&&!document.hidden)tick()},700);
  return{pick,tick,get v(){return V}}
})();
