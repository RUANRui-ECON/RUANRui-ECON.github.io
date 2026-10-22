if(typeof window.renderMathInElement==='function'){
  document.querySelectorAll('.prose').forEach(element=>{
    window.renderMathInElement(element,{
      delimiters:[
        {left:'$$',right:'$$',display:true},
        {left:'\\[',right:'\\]',display:true},
        {left:'\\(',right:'\\)',display:false},
        {left:'$',right:'$',display:false}
      ],
      throwOnError:false
    });
  });
}
