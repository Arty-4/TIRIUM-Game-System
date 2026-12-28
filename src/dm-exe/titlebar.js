(function(){
if(window.top!==window)return; // only the app window gets a title bar, never the framed tools
function build(){
 if(document.getElementById('exe-titlebar'))return;
 var st=document.createElement('style');
 st.textContent='#exe-titlebar{position:fixed;top:0;left:0;right:0;height:36px;background:#0e0f11;z-index:2147483000;display:flex;align-items:center;justify-content:space-between;border-bottom:1px solid #3b3e43;font:700 12px "Chakra Petch",Inter,sans-serif;color:#ecebe6;user-select:none;-webkit-user-select:none}'+
 '#exe-titlebar .t{flex:1;height:100%;display:flex;align-items:center;padding-left:12px;letter-spacing:.2em;text-transform:uppercase;gap:10px}'+
 '#exe-titlebar .t:before{content:"DM";display:grid;place-items:center;width:24px;height:24px;background:#ffe600;color:#000;font:700 10.5px "Chakra Petch",sans-serif;letter-spacing:0;clip-path:polygon(0 0,100% 0,100% 70%,70% 100%,0 100%)}'+
 '#exe-titlebar .t:after{content:"// TERMINAL";color:#85888d;font-weight:600;font-size:10.5px}'+
 '#exe-titlebar button{width:46px;height:100%;background:transparent;border:0;color:#cbd5e1;font-size:14px;cursor:default}'+
 '#exe-titlebar button:hover{background:#25272b}#exe-titlebar button.x:hover{background:#e81123;color:#fff}'+
 ':root{--bar-h:36px}body{margin-top:36px!important}#top{top:36px!important}';
 document.head.appendChild(st);
 var b=document.createElement('div');b.id='exe-titlebar';
 b.innerHTML='<div class="t"><span id="exe-title"></span></div><button data-c="min">&#8212;</button><button data-c="max">&#9633;</button><button data-c="close" class="x">&#10005;</button>';
 document.body.insertBefore(b,document.body.firstChild);
 var t=b.querySelector('.t');
 function sync(){document.getElementById('exe-title').textContent='Tirium DM Dashboard';}
 sync();var te=document.querySelector('title');if(te)new MutationObserver(sync).observe(te,{childList:true,characterData:true,subtree:true});
 t.addEventListener('mousedown',function(e){if(e.button===0&&e.detail<2)window.__win('drag')});
 t.addEventListener('dblclick',function(){window.__win('max')});

 var Z={n:[0,0,'100%',5,'ns-resize',12],s:[0,'auto','100%',5,'ns-resize',15]};
 [['l',0,0,5,'100%','ew-resize'],['r','auto',0,5,'100%','ew-resize'],['t',0,0,'100%',4,'ns-resize'],['b',0,'auto','100%',5,'ns-resize'],
  ['tl',0,0,9,9,'nwse-resize'],['tr','auto',0,9,9,'nesw-resize'],['bl',0,'auto',9,9,'nesw-resize'],['br','auto','auto',9,9,'nwse-resize']].forEach(function(z){
  var d=document.createElement('div');d.style.cssText='position:fixed;z-index:2147483600;cursor:'+z[5]+';'+
   (z[1]===0?'left:0;':'')+(z[1]==='auto'?'right:0;':'')+(z[2]===0?'top:0;':'')+(z[2]==='auto'?'bottom:0;':'')+
   'width:'+(typeof z[3]==='number'?z[3]+'px':z[3])+';height:'+(typeof z[4]==='number'?z[4]+'px':z[4])+';';
  if(z[0]==='l'||z[0]==='r'){d.style.top='9px';d.style.height='calc(100% - 18px)';}
  if(z[0]==='t'||z[0]==='b'){d.style.left='9px';d.style.width='calc(100% - 18px)';}
  document.body.appendChild(d);
  d.addEventListener('pointerdown',function(e){
   e.preventDefault();d.setPointerCapture(e.pointerId);
   window.__getRect().then(function(rs){
    var r=rs.split(',').map(Number),sx=e.screenX,sy=e.screenY,k=window.devicePixelRatio||1,busy=false;
    function mv(ev){var dx=(ev.screenX-sx)*k,dy=(ev.screenY-sy)*k,L=r[0],T=r[1],R=r[2],B=r[3],c=z[0];
     if(c.indexOf('l')>=0)L+=dx;if(c.indexOf('r')>=0)R+=dx;if(c.indexOf('t')>=0)T+=dy;if(c.indexOf('b')>=0)B+=dy;
     window.__setRect(Math.round(L),Math.round(T),Math.round(R-L),Math.round(B-T));}
    function up(){d.removeEventListener('pointermove',mv);d.removeEventListener('pointerup',up);}
    d.addEventListener('pointermove',mv);d.addEventListener('pointerup',up);
   });
  });
 });
 b.querySelectorAll('button').forEach(function(x){x.addEventListener('click',function(){window.__win(x.dataset.c)})});
}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',build);else build();
})();