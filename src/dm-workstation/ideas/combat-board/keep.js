/* ===== What the DM set up is kept in his campaign, not in this page: in the Windows app a page inside the Dashboard has no storage of its own. The Dashboard fills in KEPT when it opens the board ===== */
(function(){const K=window.KEPT;if(!K)return;const put=(k,v)=>{try{parent.postMessage({cb:1,op:'keep',k,v},'*')}catch(e){}},st={getItem:k=>K[k]==null?null:String(K[k]),setItem:(k,v)=>{v=String(v);if(K[k]===v)return;K[k]=v;put(k,v)},removeItem:k=>{delete K[k];put(k,null)}};
  try{Object.defineProperty(window,'localStorage',{value:st,configurable:true})}catch(e){console.error('keep',e)}})();
