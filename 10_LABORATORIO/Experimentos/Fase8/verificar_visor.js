/* Private offline UI regression harness, appended only to a temporary test copy. */
(() => {
  const E=id=>document.getElementById(id), body=document.body;
  const expected=JSON.parse(E("payload").textContent);
  const require=(v, reason)=>{if(!v)throw new Error(reason);};
  const verifyCut=()=>{
    const cut=Number(body.dataset.currentCut), choice=expected.examples[E("case").value];
    const cursor=choice.cursor?.[Number(body.dataset.m15Position)];
    if(cursor){
      require(body.dataset.cursorState===cursor.state_sha256 && cursor.cut===cut,"cursor hash/cut mismatch");
      require(E("details").textContent.includes(cursor.state_sha256.slice(0,12)),"narrative cursor hash mismatch");
      const daily=cursor.contexto_d1, label=E("context").textContent;
      require(daily && daily.cut===cut && !daily.entry_authorized &&
        daily.applies_to.join("/") === "H4/H1/M15","D1 context cut / authorization mismatch");
      require(label.includes("D1 (contexto de H4/H1/M15)"),"Missing D1 context");
      if(daily.status!=="VIGENTE"){
        require(!daily.bias && !daily.range && !label.includes("| sesgo "),"Stale D1 shown as current");
      }
      if(daily.status==="REFERENCIA_NO_VERIFICADA"){
        require(label.includes("referencia no verificada"),"Missing stale-reference label");
      }
    }
    if(expected.replay_kind==="M15_DETERMINISTA"){
      const index=Number(body.dataset.m15Position);
      const closes=choice.frames.M15.filter(r=>r.closed>=choice.from);
      require(closes[index]?.closed===cut,"cursor stepped outside exact M15 closes");
      const gapVisible=cursor ? !!cursor.frames.M15.gap : !!(choice.gap && cut>=choice.gap.next);
      require(E("gap").hidden===!gapVisible,"gap warning did not follow the cursor");
      const ready=choice.trace.filter(e=>(e.observed_at??e.evidence.known_at)<=cut).at(-1);
      require(body.dataset.phaseState===(ready?.state??"PREVIO"),"different cursor state");
    }
    const panes=[...document.querySelectorAll(".chart[data-frame]")];
    require(panes.length===4,"four frames");
    for(const pane of panes){
      require(pane.querySelector("canvas"),"TradingView canvas");
      const closed=choice.frames[pane.dataset.frame].filter(b=>b.closed<=cut);
      require(Number(pane.dataset.rows)===closed.length,"exact closed rows");
      if(cursor){
        const observed=cursor.frames[pane.dataset.frame];
        require(pane.dataset.cursorObjects===observed.objects.map(o=>o.id).join(","),"different motor objects");
        require((closed.at(-1)?.closed??null)===observed.closed,"different motor frame cutoff");
      }else if(pane.dataset.frame==="H4" && expected.replay_kind==="M15_DETERMINISTA"){
        const active=["EN_ESPERA","TOCADO_H1"].includes(body.dataset.phaseState);
        const geometry=pane.dataset.overlays.split(",");
        const available=closed.some(b=>b.closed>=choice.scenario.born);
        require(geometry.includes("FVG")===(active && available),"FVG visibility at exact causal cut");
      }
      require(pane.dataset.lastClosed===(closed.length?String(closed.at(-1).closed):""),"no future bars");
    }
    return cut;
  };
  try {
    const keys=Object.keys(expected.examples);
    if(keys[0]==="VENTANA"){
      const count=expected.examples.VENTANA.cursor.length;
      const initial=verifyCut();
      let n=1;
      while(!E("next").disabled && n<count){ E("next").click(); verifyCut(); n++; }
      require(n===count && E("next").disabled,"wrong visual page length");
      if(count>1){
        while(!E("prev").disabled){ E("prev").click();verifyCut(); }
        require(verifyCut()===initial,"visual page cannot rewind to its first close");
      }
      body.dataset.phaseAudit="PASS";
      return;
    }
    require(expected.dataset_kind ? keys.length>=1 : keys.length===3,"expected evidence branches");
    for(const key of keys){
      E("case").value=key;E("case").dispatchEvent(new Event("change"));
      const initial=verifyCut();
      require(body.dataset.phaseState==="PREVIO","initial state revealed an outcome");
      if(!expected.visual_contract)require(!E("details").textContent,"zone shown before H4");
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
