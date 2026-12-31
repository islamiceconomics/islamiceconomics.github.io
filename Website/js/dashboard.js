/* Sourced dashboard: no fabricated observations or silent numeric fallback. */
(function () {
  'use strict';
  const lang = document.documentElement.lang.split('-')[0];
  const words = {
    en: { unavailable:'Not available', source:'Source', period:'Period', annual:'Annual data', policy:'Central-bank rate', verified:'Source verified', unverified:'Not yet verified', checked:'Checked', coverage:'Economies covered', gdp:'GDP of covered economies', population:'Population of covered economies', dataYear:'Common reference year', loading:'Loading sourced observations…', fail:'The data file could not be loaded. No substitute figures are shown.', missing:'No confirmed figure is available.', latest:'Latest available figures', snapshot:'Every figure shows its year and its source.', forecast:'IMF outlook', vintage:'Published in', estimate:'IMF estimate', model:'Research model', modelNote:'This model is a working paper that has not been reviewed yet. Its figures are older than the data on this page.', viewModel:'Open research model', planned:'There is no model for this country yet.', download:'Download source data', policyNote:'Central banks steer with different rates, so the rates shown here cannot be compared directly. Each one carries the date of the decision or of the source, and the date on which it was checked.', method:'Data and method', stale:'a newer decision may exist', noSource:'Figures without a confirmed source are left out.', videos:'Video explainers (Urdu)', forecastNote:'These are projections by the IMF. Newer forecasts may differ.', yearNote:'For some countries the year is the fiscal year.', structureNote:'The shares of the sectors need not add up to 100 percent, because taxes and subsidies are counted separately.', worldBank:'the latest year for which the World Bank has a figure; it differs by indicator and country. Inflation and exchange rates are averages of the year.', imf:'Government debt and budget balance come from the IMF and include its estimates. A dash means that no figure is available. The totals at the top cover these 21 economies only.', inEnglish:'', stop:'.', percent:'%' },
    ur: { unavailable:'دستیاب نہیں', source:'ماخذ', period:'سال', annual:'سالانہ اعداد و شمار', policy:'مرکزی بینک کی شرحِ سود', verified:'تصدیق شدہ', unverified:'ابھی تصدیق نہیں ہوئی', checked:'جانچ کی تاریخ', coverage:'شامل معیشتیں', gdp:'شامل معیشتوں کی جی ڈی پی', population:'شامل معیشتوں کی آبادی', dataYear:'مشترک سال', loading:'اعداد و شمار آ رہے ہیں…', fail:'اعداد و شمار نہیں کھل سکے۔', missing:'تصدیق شدہ عدد دستیاب نہیں۔', latest:'تازہ ترین دستیاب اعداد', snapshot:'ہر عدد کے ساتھ اُس کا سال اور ماخذ ہے۔', forecast:'آئی ایم ایف کی پیش گوئی', vintage:'اشاعت', estimate:'آئی ایم ایف کا تخمینہ', model:'تحقیقی ماڈل', modelNote:'یہ ماڈل ابھی مسودہ ہے اور اِس کا جائزہ نہیں ہوا۔ اِس کے اعداد اِس صفحے کے اعداد سے پرانے ہیں۔', viewModel:'تحقیقی ماڈل کھولیں', planned:'اِس ملک کا ماڈل ابھی نہیں بنا۔', download:'اعداد و شمار ڈاؤن لوڈ کریں', policyNote:'ہر مرکزی بینک الگ قسم کی شرح طے کرتا ہے، اِس لیے یہ شرحیں براہِ راست ایک دوسرے سے نہیں ملائی جا سکتیں۔ ہر شرح کے ساتھ فیصلے یا ماخذ کی تاریخ اور جانچ کی تاریخ لکھی ہے۔', method:'ڈیٹا اور طریقۂ کار', stale:'ممکن ہے نیا فیصلہ آ چکا ہو', noSource:'جس عدد کا ماخذ تصدیق شدہ نہیں، وہ یہاں نہیں دیا گیا۔', videos:'اردو ویڈیوز', forecastNote:'یہ آئی ایم ایف کی پیش گوئیاں ہیں۔ بعد میں آنے والی پیش گوئیاں مختلف ہو سکتی ہیں۔', yearNote:'بعض ملکوں کے لیے سال سے مراد مالی سال ہے۔', structureNote:'شعبوں کے حصے جمع ہو کر پورے سو فیصد نہیں بنتے، کیونکہ ٹیکس اور سبسڈی الگ گنے جاتے ہیں۔', worldBank:'ہر اشاریے کا تازہ ترین سال جو ورلڈ بینک کے پاس ہے؛ یہ ملک اور اشاریے کے حساب سے بدلتا ہے۔ مہنگائی اور ڈالر کا ریٹ پورے سال کی اوسط ہیں۔', imf:'حکومتی قرض اور بجٹ کا توازن آئی ایم ایف سے ہے اور اِس میں اُس کے تخمینے شامل ہیں۔ جہاں لکیر (—) ہے، وہاں عدد دستیاب نہیں۔ اوپر کے مجموعے صرف اِن 21 معیشتوں کے ہیں۔', inEnglish:' (انگریزی)', stop:'۔', percent:'٪' }
  };
  const t = words[lang] || words.en;
  const labels = {
    en:['GDP (current US$)','Real GDP growth','CPI inflation (annual average)','Unemployment (ILO modeled)','General government debt / GDP','Current account / GDP','General government balance / GDP','FDI net inflows / GDP','Reserves, including gold','Official exchange rate (annual average)','Population','Agriculture value added / GDP','Industry value added / GDP','Services value added / GDP','Trade / GDP'],
    ur:['جی ڈی پی (امریکی ڈالر)','جی ڈی پی میں اضافہ','مہنگائی (سالانہ اوسط)','بے روزگاری (آئی ایل او کا تخمینہ)','حکومتی قرض / جی ڈی پی','کرنٹ اکاؤنٹ / جی ڈی پی','بجٹ کا توازن / جی ڈی پی','بیرونی سرمایہ کاری (خالص) / جی ڈی پی','ذخائر، سونے سمیت','ڈالر کا سرکاری ریٹ (سالانہ اوسط)','آبادی','زراعت کا حصہ / جی ڈی پی','صنعت کا حصہ / جی ڈی پی','خدمات کا حصہ / جی ڈی پی','درآمدات اور برآمدات / جی ڈی پی']
  };
  const metrics=['gdp','gdpGrowth','inflation','unemployment','debtToGdp','currentAccount','fiscalBalance','fdi','reserves','exchangeRate','population','agriculture','industry','services','tradeOpenness'];
  const label = key => (labels[lang] || labels.en)[metrics.indexOf(key)] || key;
  const profiles = typeof ECON_DATA === 'undefined' ? {} : ECON_DATA.countries;
  const script = document.currentScript;
  const root = new URL('../', script.src);
  const dataUrl = name => new URL('data/'+name, root).href;
  const esc = value => String(value ?? '').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const valid = value => typeof value === 'number' && Number.isFinite(value);
  const fmt = (value, digits=2) => valid(value) ? value.toLocaleString('en-US',{maximumFractionDigits:digits}) : '—';
  const ltr = value => `<bdi dir="ltr">${esc(value)}</bdi>`;
  const link = (url, text) => /^https:\/\//.test(url || '') || (typeof url==='string'&&url.startsWith(root.origin+'/')) ? `<a href="${esc(url)}" target="_blank" rel="noopener noreferrer">${esc(text)}</a>` : esc(text);
  let observations, policies, outlook;
  let activeCountry = new URLSearchParams(location.search).get('country');
  if (!profiles[activeCountry]) activeCountry = Object.keys(profiles)[0];
  const byId = id => document.getElementById(id);

  async function getData(name) {
    const response = await fetch(dataUrl(name),{cache:'no-cache',signal:AbortSignal.timeout(15000)});
    if (!response.ok) throw new Error(`${name}: ${response.status}`);
    const data = await response.json();
    if (!data.countries || typeof data.countries !== 'object' || Array.isArray(data.countries) || Object.keys(profiles).some(key=>!data.countries[key])) throw new Error('Invalid or incomplete data file: '+name);
    return data;
  }

  function annual(key, slug=activeCountry) {
    return observations?.countries?.[slug]?.indicators?.[key] || {value:null,observations:[]};
  }

  function sourceNote(m) {
    if (!m || !valid(m.value)) return `<small>${esc(t.missing)}</small>`;
    return `<small>${esc(t.period)}: ${esc(m.period)} · ${link(m.sourceUrl,t.source)}${m.vintage ? ' · '+ltr(m.vintage) : ''}${m.status==='historical_or_estimate'?' · '+esc(t.estimate):''}</small>`;
  }

  function units(key, m) {
    const currency=profiles[activeCountry].currency;
    if (lang==='ur') return {gdp:'ارب ڈالر',reserves:'ارب ڈالر',population:'ملین',exchangeRate:currency+' فی ڈالر',gdpGrowth:'٪ سالانہ',inflation:'٪ سالانہ',unemployment:'افرادی قوت کا ٪'}[key]||'جی ڈی پی کا ٪';
    if (key==='gdp'||key==='reserves') return 'USD billion';
    if (key==='population') return 'million';
    if (key==='exchangeRate') return `${currency} per USD`;
    return m?.unit || '%';
  }

  function kpi(key, m) {
    return `<div class="kpi-card" title="${esc(m.definition || m.seriesName || label(key))}"><div class="kpi-value" dir="ltr">${fmt(m.value,key==='exchangeRate'&&m.value<10?4:2)}</div><div class="kpi-label">${esc(label(key))}</div><div class="data-unit">${esc(units(key,m))}</div>${sourceNote(m)}</div>`;
  }

  function policyCard() {
    const p=policies?.countries?.[activeCountry];
    const ok=p?.status==='verified'&&valid(p.value);
    const overdue=policies?.reviewedAt && Date.now()-Date.parse(policies.reviewedAt)>45*86400000;
    const dateLabels={en:['Decision','Effective since','Source as of'],ur:['فیصلہ','نفاذ','ماخذ کی تاریخ']}[lang]||['Decision','Effective since','Source as of'];
    const dates=['decisionDate','effectiveDate','observationDate'].map((key,i)=>p?.[key]?`<p>${esc(dateLabels[i])}: <strong>${ltr(p[key])}</strong></p>`:'').join('');
    // A rate that is not verified has no value here: the words and the link to the bank stand in its place.
    return `<section class="policy-card"><div><p class="data-eyebrow">${esc(t.policy)}</p><h3>${ltr(ok?fmt(p.value)+'%':'—')}</h3><p lang="en" dir="ltr">${esc(p?.instrument||t.unavailable)}</p></div><div class="policy-detail">${ok?dates:`<p><strong>${esc(p?t.unverified:t.unavailable)}</strong></p>`}<p>${esc(t.checked)}: ${policies?.reviewedAt?ltr(policies.reviewedAt):esc(t.unavailable)}${ok?' · '+esc(overdue?t.stale:t.verified):''}</p><p>${link(p?.sourceUrl,p?.sourceName||t.source)}</p>${lang==='en'&&ok&&p.note?`<p class="data-note">${esc(p.note)}</p>`:''}</div></section>`;
  }

  function commonAggregate(key) {
    const all=Object.keys(profiles).map(slug=>annual(key,slug).observations||[]);
    if (all.some(rows=>!rows.length)) return null;
    const common=all[0].map(r=>String(r.period)).filter(year=>all.every(rows=>rows.some(r=>String(r.period)===year&&valid(r.value)))).sort();
    const year=common.pop();
    if (!year) return null;
    return {period:year,value:all.reduce((sum,rows)=>sum+rows.find(r=>String(r.period)===year).value,0)};
  }

  function renderOverview() {
    const g=commonAggregate('gdp'), p=commonAggregate('population');
    byId('aggStats').innerHTML=[
      [Object.keys(profiles).length,t.coverage,''],
      [g?'$'+fmt(g.value/1000)+'T':'—',t.gdp,g?.period],
      [p?fmt(p.value/1000)+'B':'—',t.population,p?.period]
    ].map(([v,l,d])=>`<div class="agg-stat"><div class="agg-stat-value">${v}</div><div class="agg-stat-label">${esc(l)}</div><small>${d?esc(t.dataYear)+': '+esc(d):''}</small></div>`).join('');
    byId('countryGrid').innerHTML=Object.entries(profiles).map(([slug,p])=>`<button type="button" class="country-card${slug===activeCountry?' active':''}" data-country="${slug}" aria-pressed="${slug===activeCountry}"><span class="country-flag">${p.flag}</span><span class="country-info"><span class="country-name">${esc(p.name)}</span><span class="country-meta">${esc(p.region)}</span></span><span class="country-gdp" dir="ltr">${valid(annual('gdp',slug).value)?'$'+fmt(annual('gdp',slug).value,0)+'B':'—'}<small>${esc(annual('gdp',slug).period||'')}</small></span></button>`).join('');
  }

  function drawChart(id, metric, color) {
    const el=byId(id); if(!el)return;
    const m=annual(metric), rows=(m.observations||[]).filter(r=>valid(r.value)&&Number.isFinite(Number(r.period))).sort((a,b)=>Number(a.period)-Number(b.period));
    if(!rows.length){el.innerHTML=`<p class="data-note">${esc(t.missing)}</p>`;return;}
    const years=rows.map(r=>Number(r.period)),vals=rows.map(r=>r.value), lo=Math.min(...vals), hi=Math.max(...vals), pad=(hi-lo||1)*.15;
    const x=year=>48+(year-years[0])/(years.at(-1)-years[0]||1)*290;
    const y=value=>140-(value-lo+pad)/(hi-lo+2*pad)*115;
    let lines='',dots='';
    rows.forEach((r,i)=>{if(i&&Number(r.period)-Number(rows[i-1].period)===1)lines+=`<line x1="${x(Number(rows[i-1].period))}" y1="${y(rows[i-1].value)}" x2="${x(Number(r.period))}" y2="${y(r.value)}" stroke="${color}" stroke-width="2.5"/>`;dots+=`<circle cx="${x(Number(r.period))}" cy="${y(r.value)}" r="3.5" fill="${color}"><title>${esc(r.period)}: ${fmt(r.value)}%</title></circle>`;});
    el.innerHTML=`<svg viewBox="0 0 360 190" role="img" aria-label="${esc(label(metric))}"><text x="5" y="${y(hi)+3}" class="chart-label">${fmt(hi,1)}%</text><text x="5" y="${y(lo)+3}" class="chart-label">${fmt(lo,1)}%</text><line x1="48" y1="150" x2="338" y2="150" class="chart-grid-line"/>${lines}${dots}${rows.map((r,i)=>i%2===0||i===rows.length-1?`<text x="${x(Number(r.period))}" y="170" text-anchor="middle" class="chart-label">${r.period}</text>`:'').join('')}</svg><div class="chart-source">${link(m.sourceUrl,t.source)}${m.vintage?' · '+ltr(m.vintage)+' · '+esc(t.estimate):''}</div>`;
  }

  function renderStructure() {
    byId('structureSection').innerHTML=`<div class="kpi-grid">${['agriculture','industry','services','tradeOpenness'].map(k=>kpi(k,annual(k))).join('')}</div><p class="data-note">${esc(t.structureNote)}</p>`;
  }

  function renderOutlook() {
    const c=outlook?.countries?.[activeCountry];
    if(!c){byId('outlookContent').innerHTML=`<p class="data-notice">${esc(t.unavailable)} — ${esc(t.noSource)}</p>`;return;}
    // The refresh script supplies a named IMF vintage, not a claim of real-time forecasts.
    const vintage=outlook.source?.vintage||outlook.vintage||outlook.source?.name||'IMF World Economic Outlook';
    const years=[...new Set(Object.values(c.indicators||{}).flatMap(m=>(m.projections||[]).map(p=>Number(p.period))))].sort().slice(0,2);
    const rows=['gdpGrowth','inflation'].map(key=>{const m=c.indicators?.[key],ps=m?.projectionSource;const notes=[m?.projectionPeriodNote,m?.projectionCaveat].filter(Boolean);return `<tr><th scope="row">${esc(label(key))} (${t.percent})${notes.map(note=>`<small class="data-note" lang="en" dir="ltr">${esc(note)}</small>`).join('')}</th>${years.map(yr=>{const r=m?.projections?.find(v=>Number(v.period)===yr);return `<td>${fmt(r?.value)}<small class="data-note">${ltr(r?.vintage||ps?.vintage||vintage)}</small></td>`;}).join('')}<td>${link(ps?.url||m?.sourceUrl||outlook.source?.url,t.source)}</td></tr>`;}).join('');
    byId('outlookContent').innerHTML=`<p class="outlook-narrative">${esc(t.forecastNote)}<br><span class="data-note">${esc(t.vintage)}: ${ltr(vintage)}${outlook.supplementarySources?.length?' · '+outlook.supplementarySources.map(s=>ltr(s.vintage||s.name)).join(' · '):''}</span></p><div class="data-table-wrap"><table class="forecast-table"><thead><tr><th>${esc(t.forecast)}</th>${years.map(y=>`<th>${y}</th>`).join('')}<th>${esc(t.source)}</th></tr></thead><tbody>${rows}</tbody></table></div><p class="data-note">${esc(t.yearNote)}</p>`;
  }

  function renderModel() {
    const p=profiles[activeCountry], d=p.dsge||{}, url=d.linkPath?new URL(d.linkPath.replace(/^\.\.\//,''),root).href:null;
    const transition=d.transitionAnalysis?.status==='available'&&d.transitionAnalysis.linkPath ? new URL(d.transitionAnalysis.linkPath.replace(/^\.\.\//,''),root).href : null;
    const ready=url&&d.status==='available';
    byId('dsgeContent').innerHTML=`${ready?`<p class="data-notice">${esc(t.modelNote)}</p><h3>${esc(d.modelType||t.model)}</h3><p><a class="btn btn-primary" href="${esc(url)}">${esc(t.viewModel+t.inEnglish)}</a></p>`:`<p class="data-notice">${esc(t.planned)}</p>`}${transition?`<p><a href="${esc(transition)}">${esc((d.transitionAnalysis.title||t.viewModel)+t.inEnglish)}</a></p>`:''}${ready&&d.calibrationDate?`<p class="data-note">${esc(t.model)} · ${ltr(d.calibrationDate)}</p>`:''}${(p.videos||[]).length?`<h4 style="margin-top:1.25rem">${esc(t.videos)}</h4><ul>${p.videos.map(v=>`<li><a href="${esc(new URL(v.linkPath.replace(/^\.\.\//,''),root).href)}">${esc(v.title)}</a></li>`).join('')}</ul>`:''}`;
  }

  function renderCountry() {
    const p=profiles[activeCountry];if(!p)return;
    byId('countryDashboard').style.display='block';
    byId('countryHeaderEl').innerHTML=`<span class="country-header-flag">${p.flag}</span><div><h2 class="country-header-name">${esc(p.name)}</h2><p class="country-header-region">${esc(p.region)} · ${esc(p.currency)}</p></div>`;
    byId('policyDetails').innerHTML=policyCard();
    byId('kpiGrid').innerHTML=metrics.slice(0,11).map(key=>kpi(key,annual(key))).join('');
    drawChart('chart-gdpGrowth','gdpGrowth','#2b9968');drawChart('chart-inflation','inflation','#d97706');drawChart('chart-debtToGdp','debtToGdp','#5289df');drawChart('chart-currentAccount','currentAccount','#9365dc');
    renderStructure();renderOutlook();renderModel();
  }

  function renderSources() {
    const day=value=>value?ltr(value.slice(0,10)):esc(t.unavailable);
    byId('dataStatus').innerHTML=`<strong>${esc(t.latest)}</strong> · ${esc(t.snapshot)}<br>${esc(t.annual)}: ${esc(t.checked)} ${day(observations?.retrievedAt)} · ${esc(t.policy)}: ${esc(t.checked)} ${day(policies?.reviewedAt)}`;
    byId('dataSources').innerHTML=`<h3>${esc(t.method)}</h3><p>${esc(t.policyNote)}</p><p>${esc(t.annual)}: ${link('https://data.worldbank.org/','World Bank WDI')}${t.stop} ${esc(t.period)}: ${esc(t.worldBank)}</p><p>${esc(t.imf)}</p><p>${link(dataUrl('economic-observations.json'),t.download+' — World Bank')} · ${link(dataUrl('economic-outlook.json'),'IMF')} · ${link(dataUrl('policy-rates.json'),t.policy)}</p>`;
  }

  async function init() {
    byId('dataStatus').textContent=t.loading;
    const results=await Promise.allSettled([getData('economic-observations.json'),getData('policy-rates.json'),getData('economic-outlook.json')]);
    [observations,policies,outlook]=results.map(r=>r.status==='fulfilled'?r.value:null);
    // Optional IMF government measures are kept distinct from WDI observations.
    for(const slug of Object.keys(profiles))for(const key of ['debtToGdp','fiscalBalance']){
      const m=outlook?.countries?.[slug]?.indicators?.[key];
      if(!m||!observations?.countries?.[slug])continue;
      const history=(m.observations||[]).filter(r=>r.status==='historical_or_estimate'&&valid(r.value));
      const prior=history.find(r=>String(r.period)===String(m.period));
      if(prior)observations.countries[slug].indicators[key]={...m,...prior,vintage:outlook.source?.vintage||outlook.vintage,observations:history};
    }
    renderOverview();renderCountry();renderSources();
    if(!observations)byId('dataStatus').textContent=t.fail;
  }

  byId('countryGrid').addEventListener('click',e=>{const card=e.target.closest('[data-country]');if(!card)return;activeCountry=card.dataset.country;renderOverview();renderCountry();byId('countryDashboard').scrollIntoView({behavior:'smooth',block:'start'});});
  document.querySelectorAll('.dash-tab').forEach(tab=>tab.addEventListener('click',()=>{document.querySelectorAll('.dash-tab').forEach(t=>{t.classList.toggle('active',t===tab);t.setAttribute('aria-selected',String(t===tab));});document.querySelectorAll('.tab-panel').forEach(p=>p.classList.toggle('active',p.id==='panel-'+tab.dataset.tab));}));
  init().catch(error=>{byId('dataStatus').textContent=t.fail;console.error('Dashboard unavailable:',error.message);});
})();
