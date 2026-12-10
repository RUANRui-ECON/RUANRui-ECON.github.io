document.querySelectorAll('[data-filter-list]').forEach(list=>{
  const scope=list.closest('[data-search-scope]');
  const input=scope.querySelector('input[type="search"]');
  const buttons=Array.from(scope.querySelectorAll('[data-filter]'));
  let active='all';
  const count=scope.querySelector('[data-result-count]');
  const empty=scope.querySelector('[data-empty]');
  const entries=Array.from(list.querySelectorAll('[data-entry]'));
  const filter=()=>{
    const query=(input?.value||'').normalize('NFKC').trim().toLocaleLowerCase();
    let visible=0;
    for(const entry of entries){
      const groups=(entry.dataset.group||'').split('|');
      const text=(entry.dataset.search||entry.textContent).normalize('NFKC').toLocaleLowerCase();
      const show=(active==='all'||groups.includes(active))&&text.includes(query);
      entry.hidden=!show;
      if(show)visible++;
    }
    for(const section of list.querySelectorAll('[data-entry-section]')){
      section.hidden=!Array.from(section.querySelectorAll('[data-entry]')).some(e=>!e.hidden);
    }
    if(count)count.textContent=document.documentElement.lang==='en'
      ? `Showing ${visible} of ${entries.length}`
      : `显示 ${visible} / ${entries.length} 条`;
    if(empty)empty.hidden=visible!==0;
  };
  buttons.forEach(button=>button.addEventListener('click',()=>{
    active=button.dataset.filter;
    buttons.forEach(b=>b.setAttribute('aria-pressed',String(b===button)));
    filter();
  }));
  input?.addEventListener('input',filter);
  filter();
});
// The table of contents starts collapsed on smaller screens for comfortable reading.
if(window.matchMedia('(max-width:760px)').matches){
  document.querySelectorAll('.toc details').forEach(details=>details.removeAttribute('open'));
}
