(function(){
  var V=window.GR_VERSES||[];
  var toast=document.createElement('div');toast.className='gr-toast';document.body.appendChild(toast);var tt;
  function say(m){toast.textContent=m;toast.style.display='block';clearTimeout(tt);tt=setTimeout(function(){toast.style.display='none';},2600);}
  var nameIn=document.getElementById('grName'),verseSel=document.getElementById('grVerse');
  try{if(nameIn)nameIn.value=localStorage.getItem('crs_greet_name')||'';if(verseSel)verseSel.value=localStorage.getItem('crs_greet_verse')||'';}catch(e){}
  function nm(){return nameIn?nameIn.value.trim().slice(0,20):'';}
  function vline(){if(!verseSel||verseSel.value==='')return null;return V[+verseSel.value]||null;}
  function paint(){
    var n=nm(),ms=document.querySelectorAll('.gr-t mark'),v=vline();
    for(var i=0;i<ms.length;i++)ms[i].textContent=n||'○○';
    var ps=document.querySelectorAll('.gr-t');
    for(var j=0;j<ps.length;j++){var p=ps[j],c=p.parentNode,k=c.getAttribute('data-pre')||'';
      var pre=p.querySelector('.gr-pre'),vv=p.querySelector('.gr-v');
      if(pre)pre.textContent=(n&&k&&!p.querySelector('mark'))?(k==='n'?n.replace(/\s*님$/,'')+'님, ':n+', '):'';
      if(vv)vv.textContent=v?'“'+v[1]+'” ('+v[0]+')':'';}
  }
  if(nameIn)nameIn.addEventListener('input',function(){try{localStorage.setItem('crs_greet_name',nm());}catch(e){}paint();});
  if(verseSel)verseSel.addEventListener('change',function(){try{localStorage.setItem('crs_greet_verse',verseSel.value);}catch(e){}paint();});
  paint();
  // 이모티콘 사용 설정: .gr-e 자리에 문장 끝 이모티콘을 넣고 빼기 (복사는 보이는 글자 그대로)
  var EK='crs_greet_emo';
  function emoPaint(on){
    var es=document.querySelectorAll('.gr-e');
    for(var i=0;i<es.length;i++){var s=es[i],pu=s.getAttribute('data-p')||'',em=s.getAttribute('data-e')||'';s.textContent=on?(pu==='.'?em:pu+em):pu;}
    var bs=document.querySelectorAll('.gr-emo button[data-emo]');
    for(var j=0;j<bs.length;j++)bs[j].setAttribute('aria-pressed',((bs[j].getAttribute('data-emo')==='1')===on)?'true':'false');
  }
  var emoOn=false;try{emoOn=localStorage.getItem(EK)==='1';}catch(e){}
  emoPaint(emoOn);
  document.addEventListener('click',function(e){
    var b=e.target.closest&&e.target.closest('.gr-emo button[data-emo]');if(!b)return;
    var on=b.getAttribute('data-emo')==='1';try{localStorage.setItem(EK,on?'1':'0');}catch(x){}
    emoPaint(on);say(on?'문장 끝에 이모티콘이 붙었어요. 복사하면 그대로 들어가요':'이모티콘 없이 글자만 복사돼요');
    if(window.crsTrack)crsTrack('greet_emoji',{label:on?'on':'off'});
  });
  function copyText(t,ok){
    function fb(){var a=document.createElement('textarea');a.value=t;a.setAttribute('readonly','');a.style.position='fixed';a.style.top='-200px';document.body.appendChild(a);a.select();
      try{document.execCommand('copy');ok();}catch(e){say('복사가 안 되면 글자를 길게 눌러 복사해 주세요');}document.body.removeChild(a);}
    if(navigator.clipboard&&window.isSecureContext){navigator.clipboard.writeText(t).then(ok,fb);}else fb();
  }
  function doCopy(card){
    var p=card.querySelector('.gr-t'),vv=p.querySelector('.gr-v'),n=nm(),extra='',v=vline();
    var t=p.textContent;if(vv)t=t.slice(0,t.length-vv.textContent.length);t=t.trim();
    if(v)extra='\n\n“'+v[1]+'” ('+v[0]+')';
    copyText(t+extra,function(){
      var d=document.querySelectorAll('.gr-card.done');for(var i=0;i<d.length;i++)d[i].classList.remove('done');
      card.classList.add('done');var b=card.querySelector('.gr-f button');if(b)b.textContent='복사됨 ✓';
      setTimeout(function(){if(b)b.textContent='복사';},2400);
      var hasBlank=!n&&p.querySelector('mark');
      say(hasBlank?'복사됐어요. ○○ 자리에 이름을 넣어 보내세요':(extra?'말씀과 함께 복사됐어요. 카톡·문자에 붙여넣으세요':'복사됐어요. 카톡·문자에 붙여넣으세요'));
      if(window.crsTrack)crsTrack('greet_copy',{label:card.id,verse:extra?'1':'0',page_path:location.pathname});
    });
  }
  document.addEventListener('click',function(e){
    var c=e.target.closest&&e.target.closest('.gr-card');
    if(c&&!(window.getSelection&&String(window.getSelection()).length>1&&!e.target.closest('button')))doCopy(c);
  });
  document.addEventListener('keydown',function(e){var c=e.target.closest&&e.target.closest('.gr-card');if(c&&(e.key==='Enter'||e.key===' ')&&e.target===c){e.preventDefault();doCopy(c);}});
  // 거르기
  var tools=document.querySelector('.gr-tools');
  if(tools){
    var st={to:'',tone:'',len:''};
    var q=new URLSearchParams(location.search);['to','tone','len'].forEach(function(k){if(q.get(k))st[k]=q.get(k);});
    function apply(){
      var groups=tools.querySelectorAll('.gr-chips');
      for(var g=0;g<groups.length;g++){var f=groups[g].getAttribute('data-f'),bs=groups[g].querySelectorAll('button');
        for(var j=0;j<bs.length;j++)bs[j].setAttribute('aria-pressed',bs[j].getAttribute('data-v')===st[f]?'true':'false');}
      var lists=document.querySelectorAll('.gr-list[data-filter]');
      for(var L=0;L<lists.length;L++){
        var cs=lists[L].querySelectorAll('.gr-card'),n=0;
        for(var i=0;i<cs.length;i++){var c=cs[i];
          var ok=(!st.to||(' '+c.getAttribute('data-to')+' ').indexOf(' '+st.to+' ')>=0)&&(!st.tone||c.getAttribute('data-tone')===st.tone)&&(!st.len||c.getAttribute('data-len')===st.len);
          c.classList.toggle('gr-hide',!ok);if(ok)n++;}
        var cnt=document.getElementById(lists[L].getAttribute('data-count'));if(cnt)cnt.textContent=n;
        var em=lists[L].querySelector('.gr-empty');if(em)em.style.display=n?'none':'block';
      }
    }
    tools.addEventListener('click',function(e){var b=e.target.closest('button[data-v]');if(!b)return;var f=b.parentNode.getAttribute('data-f');st[f]=b.getAttribute('data-v');apply();
      if(window.crsTrack)crsTrack('greet_filter',{label:f+':'+st[f]});});
    apply();
  }
  // 이미지 공유(지원하는 휴대폰만)
  var sh=document.querySelectorAll('.gr-share');
  for(var s=0;s<sh.length;s++){(function(b){
    if(!(navigator.share&&navigator.canShare)){b.style.display='none';return;}
    b.addEventListener('click',function(){
      fetch(b.getAttribute('data-src')).then(function(r){return r.blob();}).then(function(bl){
        var f=new File([bl],b.getAttribute('data-name'),{type:'image/jpeg'});
        if(navigator.canShare({files:[f]}))return navigator.share({files:[f]});
        say('이 브라우저는 바로 보내기를 지원하지 않아요. 저장한 뒤 보내 주세요');
      }).catch(function(){});
    });
  })(sh[s]);}
})();
