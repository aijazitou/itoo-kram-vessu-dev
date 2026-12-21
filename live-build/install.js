/* "Save as an app": install prompt where the browser has one, steps where it does not */
(function(){
  /* dev and live share one web address, so the key includes the folder */
  const KEY='itoo-installed:'+location.pathname.replace(/[^/]*$/,'');
  let offer=null;
  const flag=v=>{try{if(v===undefined)return localStorage.getItem(KEY)==='1';v?localStorage.setItem(KEY,'1'):localStorage.removeItem(KEY)}catch(e){return false}};
  const installed=()=>matchMedia('(display-mode: standalone)').matches||navigator.standalone===true||flag();
  function apply(){
    const on=installed();
    document.querySelectorAll('[data-install]').forEach(e=>e.hidden=on);
    document.querySelectorAll('[data-installed-only]').forEach(e=>e.hidden=!on);
  }
  function steps(){
    const ua=navigator.userAgent;
    if(/iPhone|iPad|iPod/.test(ua)||(/Mac/.test(ua)&&navigator.maxTouchPoints>1))return 'Tap the Share button, then “Add to Home Screen”, then “Add”. If you don’t see it, open this page in Safari first.';
    if(/Android/.test(ua))return 'Open the browser menu (⋮), then tap “Add to Home screen” or “Install app”. If you don’t see it, open this page in Chrome first.';
    return 'In Chrome or Edge, use the install button in the address bar or the browser menu. In Safari on a Mac, choose File, then “Add to Dock”.';
  }
  function help(){
    let d=document.getElementById('installHelp');
    if(!d){
      d=document.createElement('dialog');d.id='installHelp';
      d.style.cssText='margin:auto;width:min(420px,92vw);border:0;border-radius:22px;padding:22px;background:#fff;color:#2E1A12;text-align:left';
      d.innerHTML='<h2 style="font-size:1.25rem;margin:0 0 10px">Save as an app</h2><p style="margin:0 0 16px"></p><button type="button" style="width:100%;min-height:46px;border-radius:14px;border:1px solid #ccc;background:#fff;color:#2E1A12;font:inherit">Close</button>';
      d.querySelector('button').onclick=()=>d.close();
      document.body.appendChild(d);
    }
    d.querySelector('p').textContent=steps();d.showModal();
  }
  addEventListener('beforeinstallprompt',e=>{e.preventDefault();offer=e;flag(false);apply()});
  addEventListener('appinstalled',()=>{offer=null;flag(true);apply()});
  document.addEventListener('click',e=>{
    if(!e.target.closest('[data-install]'))return;
    const m=document.getElementById('menu');if(m&&m.open)m.close();
    if(offer){offer.prompt();offer=null}else help();
  });
  apply();
})();
