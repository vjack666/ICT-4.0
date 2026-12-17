/* Private offline UI regression harness, appended only to a temporary test copy. */
(() => {
  const E=id=>document.getElementById(id), body=document.body;
  const expected=JSON.parse(E("payload").textContent);
  const require=(v, reason)=>{if(!v)throw new Error(reason);};
  const verifyCut=()=>{
    const cut=Number(body.dataset.currentCut), choice=expected.examples[E("case").value];
    const panes=[...document.querySelectorAll(".chart[data-frame]")];
    require(panes.length===4,"four frames");
    for(const pane of panes){
      require(pane.querySelector("canvas"),"TradingView canvas");
      const closed=choice.frames[pane.dataset.frame].filter(b=>b.closed<=cut);
      require(Number(pane.dataset.rows)===closed.length,"exact closed rows");
      require(pane.dataset.lastClosed===(closed.length?String(closed.at(-1).closed):""),"no future bars");
    }
    return cut;
  };
  try {
    const keys=Object.keys(expected.examples);
    require(expected.dataset_kind ? keys.length>=1 : keys.length===3,"expected evidence branches");
    for(const key of keys){
      E("case").value=key;E("case").dispatchEvent(new Event("change"));
      const initial=verifyCut();
      require(body.dataset.phaseState==="PREVIO","initial state revealed an outcome");
      require(!E("details").textContent,"zone shown before H4");
      let n=0;
      while(!E("next").disabled && n++<2500){E("next").click();verifyCut();}
      require(body.dataset.phaseState===key && Number(body.dataset.currentCut)>initial,"terminal does not match receipt");
      E("prev").click();verifyCut();
      require(body.dataset.phaseState!==key,"step back did not rewind outcome");
      E("next").click();verifyCut();
      require(body.dataset.phaseState===key,"step forward did not restore outcome");
    }
    E("case").value=keys[0];E("case").dispatchEvent(new Event("change"));
    E("speed").value="4";
    const first=verifyCut();
    E("play").click();
    setTimeout(()=>{
      try {
        require(verifyCut()>first,"play did not advance");
        E("play").click();
        const paused=verifyCut();
        setTimeout(()=>{
          try {
            require(verifyCut()===paused,"pause did not stop");
            body.dataset.phaseAudit="PASS";
          } catch(e){body.dataset.phaseAudit="FAIL-"+e.message;}
        },250);
      } catch(e){body.dataset.phaseAudit="FAIL-"+e.message;}
    },260);
  } catch(e){body.dataset.phaseAudit="FAIL-"+e.message;}
})();
