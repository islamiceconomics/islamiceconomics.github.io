/* Run: node --test scripts/test_dashboard_data.cjs
 * Uses the real committed snapshots and a minimal DOM; no network or packages.
 */
'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const { test } = require('node:test');

const root = path.resolve(__dirname, '..');
const source = fs.readFileSync(path.join(root, 'Website/js/dashboard.js'), 'utf8');
const filenames = ['economic-observations.json', 'policy-rates.json', 'economic-outlook.json'];
const snapshots = Object.fromEntries(filenames.map(name => [name, JSON.parse(fs.readFileSync(path.join(root, 'Website/data', name), 'utf8'))]));
const clone = value => JSON.parse(JSON.stringify(value));
const strip = html => html.replace(/<[^>]*>/g, ' ').replace(/\s+/g, ' ').trim();
const escapeHtml = value => String(value ?? '').replace(/[&<>"']/g, char => ({ '&':'&amp;', '<':'&lt;', '>':'&gt;', '"':'&quot;', "'":'&#39;' }[char]));
const format = value => typeof value === 'number' && Number.isFinite(value) ? value.toLocaleString('en-US', { maximumFractionDigits: 2 }) : '—';
const snapshotNow = snapshots['economic-observations.json'].retrievedAt;

class Element {
  constructor(id) {
    this.id = id;
    this._html = '';
    this.style = {};
    this.dataset = {};
    this.listeners = {};
    this.attributes = {};
    this.classes = new Set();
    this.classList = { toggle: (name, on) => on ? this.classes.add(name) : this.classes.delete(name) };
  }
  set innerHTML(value) { this._html = String(value); }
  get innerHTML() { return this._html; }
  set textContent(value) { this._html = String(value); }
  get textContent() { return strip(this._html); }
  addEventListener(event, listener) { this.listeners[event] = listener; }
  setAttribute(name, value) { this.attributes[name] = String(value); }
  scrollIntoView() {}
}

async function mount({ lang='en', country='saudi-arabia', now=snapshotNow, fail=[], mutate=null, origin='https://islamiceconomics.github.io' } = {}) {
  const ids = ['aggStats', 'countryGrid', 'countryDashboard', 'countryHeaderEl', 'policyDetails', 'kpiGrid', 'chart-gdpGrowth', 'chart-inflation', 'chart-debtToGdp', 'chart-currentAccount', 'structureSection', 'outlookContent', 'dsgeContent', 'dataStatus', 'dataSources'];
  const elements = Object.fromEntries(ids.map(id => [id, new Element(id)]));
  const tabs = ['monitor', 'outlook', 'dsge'].map(name => { const tab = new Element(name); tab.dataset.tab = name; return tab; });
  const panels = tabs.map(tab => new Element('panel-' + tab.dataset.tab));
  const data = clone(snapshots);
  mutate?.(data);
  const requests = [];
  const errors = [];
  class FixedDate extends Date {
    constructor(...args) { super(...(args.length ? args : [now])); }
    static now() { return Date.parse(now); }
  }
  const context = vm.createContext({
    document: {
      documentElement: { lang },
      currentScript: { src: origin + '/js/dashboard.js' },
      getElementById: id => elements[id] || null,
      querySelectorAll: selector => selector === '.dash-tab' ? tabs : selector === '.tab-panel' ? panels : [],
    },
    location: { search: '?country=' + country },
    URL, URLSearchParams, Date: FixedDate, AbortSignal,
    console: { error: (...args) => errors.push(args.join(' ')), log() {} },
    fetch: async url => {
      requests.push(url);
      const name = new URL(url).pathname.split('/').at(-1);
      if (fail.includes(name)) return { ok: false, status: 503 };
      return { ok: true, status: 200, json: async () => clone(data[name]) };
    },
  });
  const labelsFile = lang === 'en' ? 'economic-data.js' : `economic-data-${lang}.js`;
  vm.runInContext(fs.readFileSync(path.join(root, 'Website/js', labelsFile), 'utf8'), context);
  vm.runInContext(source, context, { filename: 'dashboard.js' });
  await new Promise(resolve => setImmediate(resolve));
  await new Promise(resolve => setImmediate(resolve));
  const profiles = vm.runInContext('ECON_DATA.countries', context);
  function select(slug) {
    elements.countryGrid.listeners.click({ target: { closest: () => ({ dataset: { country: slug } }) } });
  }
  return { elements, profiles, data, requests, errors, select, tabs, panels };
}

function cardFor(html, label) {
  return html.split('<div class="kpi-card"').find(part => part.includes(`>${label}</div>`)) || '';
}

test('renders all 21 economies and correct latest-common-year aggregate', async () => {
  const page = await mount();
  assert.equal((page.elements.countryGrid.innerHTML.match(/data-country=/g) || []).length, 21);
  const sourceCountries = snapshots['economic-observations.json'].countries;
  const sets = Object.values(sourceCountries).map(c => new Set(c.indicators.gdp.observations.map(p => p.period)));
  const year = [...sets[0]].filter(y => sets.every(set => set.has(y))).sort().at(-1);
  if (year) {
    const total = Object.values(sourceCountries).reduce((sum, c) => sum + c.indicators.gdp.observations.find(p => p.period === year).value, 0) / 1000;
    assert.ok(page.elements.aggStats.innerHTML.includes('$' + total.toLocaleString('en-US', { maximumFractionDigits: 2 }) + 'T'));
    assert.ok(page.elements.aggStats.innerHTML.includes('Common reference year: ' + year));
  } else {
    assert.doesNotMatch(page.elements.aggStats.innerHTML, /\$[0-9]/);
  }
  assert.equal(page.errors.length, 0);
});

test('all countries render without NaN, Infinity, undefined or null placeholders', async () => {
  const page = await mount();
  for (const [slug, profile] of Object.entries(page.profiles)) {
    page.select(slug);
    assert.ok(page.elements.countryHeaderEl.textContent.includes(profile.name));
    for (const [id, element] of Object.entries(page.elements)) {
      assert.doesNotMatch(element.innerHTML, /\b(?:NaN|Infinity|undefined|null)\b/, `${slug}/${id}`);
    }
  }
});

test('explicitly missing reserves/current account display a dash, not a zero', async () => {
  const page = await mount({ country: 'iran', mutate: data => {
    for (const key of ['reserves', 'currentAccount']) {
      Object.assign(data['economic-observations.json'].countries.iran.indicators[key], { value: null, period: null, status: 'missing', observations: [] });
    }
  } });
  for (const label of ['Reserves, including gold', 'Current account / GDP']) {
    const card = cardFor(page.elements.kpiGrid.innerHTML, label);
    assert.match(card, /class="kpi-value" dir="ltr">—<\/div>/);
    assert.match(card, /No confirmed figure is available/);
  }
  assert.doesNotMatch(page.elements['chart-currentAccount'].innerHTML, /<svg/);
});

test('zero observations remain real zero values, not missing', async () => {
  const page = await mount({ mutate: data => { data['economic-observations.json'].countries['saudi-arabia'].indicators.inflation.value = 0; } });
  const card = cardFor(page.elements.kpiGrid.innerHTML, 'CPI inflation (annual average)');
  assert.match(card, /class="kpi-value" dir="ltr">0<\/div>/);
  assert.doesNotMatch(card, /No confirmed figure/);
});

test('CPI displays each source observation year rather than the refresh year', async () => {
  const page = await mount();
  for (const [slug, country] of Object.entries(snapshots['economic-observations.json'].countries)) {
    page.select(slug);
    const metric = country.indicators.inflation;
    const card = cardFor(page.elements.kpiGrid.innerHTML, 'CPI inflation (annual average)');
    if (Number.isFinite(metric.value)) assert.ok(card.includes('Period: ' + metric.period), slug);
    else assert.match(card, /No confirmed figure is available/, slug);
  }
});

test('exchange-rate cards have two decimals, and four where a dollar costs less than ten units', async () => {
  const page = await mount();
  for (const [slug, country] of Object.entries(page.data['economic-observations.json'].countries)) {
    const value = country.indicators.exchangeRate.value;
    if (!Number.isFinite(value)) continue;
    page.select(slug);
    const expected = value.toLocaleString('en-US', { maximumFractionDigits: value < 10 ? 4 : 2 });
    const card = cardFor(page.elements.kpiGrid.innerHTML, 'Official exchange rate (annual average)');
    assert.ok(card.includes(`class="kpi-value" dir="ltr">${expected}</div>`), slug);
  }
});

test('forecast cells retain each current snapshot point value, vintage and source', async () => {
  const page = await mount();
  const outlook = snapshots['economic-outlook.json'];
  for (const [slug, country] of Object.entries(outlook.countries)) {
    page.select(slug);
    const html = page.elements.outlookContent.innerHTML;
    const rows = html.split('<tr>').filter(row => row.includes('<th scope="row">'));
    for (const [key, label] of [['gdpGrowth', 'Real GDP growth'], ['inflation', 'CPI inflation']]) {
      const metric = country.indicators[key];
      const row = rows.find(row => row.includes(label));
      assert.ok(row, `${slug}/${key}: forecast row exists`);
      for (const point of metric.projections) {
        assert.ok(row.includes(`<td>${format(point.value)}<small`), `${slug}/${key}/${point.period}: value`);
        const vintage = point.vintage || metric.projectionSource?.vintage || outlook.source.vintage;
        assert.ok(row.includes(escapeHtml(vintage)), `${slug}/${key}/${point.period}: vintage`);
      }
      const url = metric.projectionSource?.url || metric.sourceUrl || outlook.source.url;
      assert.ok(row.includes(`href="${escapeHtml(url)}"`), `${slug}/${key}: forecast source`);
    }
    assert.match(html, /These are projections by the IMF/);
  }
});

test('forecast fiscal-year qualifications supplied by metadata are visible', async () => {
  const page = await mount({ mutate: data => {
    for (const slug of ['egypt', 'iran', 'pakistan']) {
      const metric = data['economic-outlook.json'].countries[slug].indicators.gdpGrowth;
      metric.projectionPeriodNote ||= 'Fiscal-year basis (test qualification).';
    }
  } });
  for (const slug of ['egypt', 'iran', 'pakistan']) {
    page.select(slug);
    const note = page.data['economic-outlook.json'].countries[slug].indicators.gdpGrowth.projectionPeriodNote;
    assert.ok(page.elements.outlookContent.innerHTML.includes(escapeHtml(note)), slug);
  }
});

test('source downloads resolve to actual published snapshot paths', async () => {
  const page = await mount();
  for (const name of filenames) {
    const url = 'https://islamiceconomics.github.io/data/' + name;
    assert.ok(page.requests.includes(url));
    assert.ok(page.elements.dataSources.innerHTML.includes(`href="${url}"`));
    assert.equal(Object.keys(snapshots[name].countries).length, 21);
  }
});

test('country-specific forecast uncertainty notes remain visible', async () => {
  const page = await mount({ country: 'iran', mutate: data => {
    data['economic-outlook.json'].countries.iran.indicators.gdpGrowth.projectionCaveat ||= 'Source flags unusually high uncertainty (test qualification).';
  } });
  const note = page.data['economic-outlook.json'].countries.iran.indicators.gdpGrowth.projectionCaveat;
  assert.ok(page.elements.outlookContent.innerHTML.includes(escapeHtml(note)));
});

test('source downloads also remain clickable during same-origin localhost previews', async () => {
  const origin = 'http://localhost:8765';
  const page = await mount({ origin });
  for (const name of filenames) {
    const url = origin + '/data/' + name;
    assert.ok(page.requests.includes(url));
    assert.ok(page.elements.dataSources.innerHTML.includes(`href="${url}"`), name);
  }
});

test('failure of every fetch is explicit and never restores legacy numbers', async () => {
  const page = await mount({ fail: filenames });
  assert.match(page.elements.dataStatus.textContent, /could not be loaded/);
  assert.match(page.elements.dataStatus.textContent, /No substitute figures/);
  assert.doesNotMatch(page.elements.kpiGrid.innerHTML, /class="kpi-value" dir="ltr">[0-9]/);
  assert.doesNotMatch(page.elements.aggStats.innerHTML, /\$[0-9]/);
});

test('empty or array countries payloads are rejected as a data-load failure', async () => {
  for (const countries of [{}, []]) {
    const page = await mount({ mutate: data => { data['economic-observations.json'].countries = countries; } });
    assert.match(page.elements.dataStatus.textContent, /could not be loaded/);
    assert.match(page.elements.dataStatus.textContent, /No substitute figures/);
    assert.doesNotMatch(page.elements.kpiGrid.innerHTML, /class="kpi-value" dir="ltr">[0-9]/);
  }
});

test('optional IMF failure leaves sourced WDI available and government metrics missing', async () => {
  const page = await mount({ fail: ['economic-outlook.json'], mutate: data => {
    Object.assign(data['economic-observations.json'].countries['saudi-arabia'].indicators.gdp, { value: 123.45, period: '2001' });
  } });
  assert.doesNotMatch(page.elements.dataStatus.textContent, /could not be loaded/);
  assert.match(cardFor(page.elements.kpiGrid.innerHTML, 'GDP (current US$)'), /class="kpi-value" dir="ltr">123\.45<\/div>/);
  assert.match(cardFor(page.elements.kpiGrid.innerHTML, 'General government debt / GDP'), /class="kpi-value" dir="ltr">—<\/div>/);
});

test('cached projections never become historical government observations when the calendar advances', async () => {
  const sourceMetric = clone(snapshots['economic-outlook.json'].countries['saudi-arabia'].indicators.debtToGdp);
  let projectionPeriods = sourceMetric.observations.filter(point => point.status === 'projection').map(point => Number(point.period));
  // Keep the regression exercised even if a future IMF release withholds Saudi
  // debt: fixture periods follow that release's projection-year metadata.
  if (!projectionPeriods.length) {
    projectionPeriods = snapshots['economic-outlook.json'].projectionYears;
    sourceMetric.observations.push(...projectionPeriods.map(period => ({ period: String(period), value: 987.65, status: 'projection' })));
  }
  if (!Number.isFinite(sourceMetric.value) || !sourceMetric.period) {
    sourceMetric.value = 42;
    sourceMetric.period = String(Math.min(...projectionPeriods) - 1);
    sourceMetric.status = 'historical_or_estimate';
    sourceMetric.observations.push({ period: sourceMetric.period, value: sourceMetric.value, status: 'historical_or_estimate' });
  }
  assert.ok(projectionPeriods.length, 'The fixture contains a projected government measure to guard against accidental promotion');
  const futureYears = [...new Set(projectionPeriods.map(year => year + 1))];
  for (const futureYear of futureYears) {
    const now = `${futureYear}-08-30T12:00:00Z`;
    const page = await mount({ now, mutate: data => { data['economic-outlook.json'].countries['saudi-arabia'].indicators.debtToGdp = clone(sourceMetric); } });
    const card = cardFor(page.elements.kpiGrid.innerHTML, 'General government debt / GDP');
    assert.ok(card.includes('Period: ' + sourceMetric.period), `${now}: retained snapshot period ${sourceMetric.period}; got ${strip(card)}`);
    assert.match(card, /IMF estimate/);
    for (const period of projectionPeriods) {
      assert.ok(!page.elements['chart-debtToGdp'].innerHTML.includes(`<title>${period}:`), `Projection ${period} must stay out of historical chart in ${futureYear}`);
    }
  }
});

test('the English and the Urdu page render all economies with shared sourced data', async () => {
  for (const lang of ['en', 'ur']) {
    const page = await mount({ lang });
    assert.equal((page.elements.countryGrid.innerHTML.match(/data-country=/g) || []).length, 21, lang);
    assert.equal(page.errors.length, 0, lang);
    const metric = snapshots['economic-outlook.json'].countries['saudi-arabia'].indicators.gdpGrowth;
    const vintage = metric.projections[0]?.vintage || metric.projectionSource?.vintage || snapshots['economic-outlook.json'].source.vintage;
    assert.ok(page.elements.outlookContent.innerHTML.includes(escapeHtml(vintage)), lang);
  }
});

test('the Urdu page has Urdu units and leaves out the English notes on central-bank rates', async () => {
  const english = await mount();
  const urdu = await mount({ lang: 'ur' });
  for (const [slug, { note, status }] of Object.entries(snapshots['policy-rates.json'].countries)) {
    english.select(slug);
    urdu.select(slug);
    if (note) {
      assert.equal(english.elements.policyDetails.innerHTML.includes(escapeHtml(note)), status === 'verified', slug);
      assert.ok(!urdu.elements.policyDetails.innerHTML.includes(escapeHtml(note)), slug);
    }
    for (const id of ['kpiGrid', 'structureSection']) {
      const units = [...urdu.elements[id].innerHTML.matchAll(/class="data-unit">([^<]*)</g)].map(match => match[1]);
      assert.ok(units.length >= 4 && units.every(unit => /[\u0600-\u06ff]/.test(unit)), `${slug}/${id}: ${units}`);
    }
  }
});

test('a central-bank rate that is not verified shows no number, the words and the link to the bank', async () => {
  for (const [lang, words] of [['en', 'Not yet verified'], ['ur', 'ابھی تصدیق نہیں ہوئی']]) {
    const page = await mount({ lang, mutate: data => {
      // Even a number left in the file by mistake must not appear while the status is unverified.
      Object.assign(data['policy-rates.json'].countries.uae, { value: 3.65, status: 'unverified' });
    } });
    for (const [slug, rate] of Object.entries(page.data['policy-rates.json'].countries)) {
      page.select(slug);
      const html = page.elements.policyDetails.innerHTML;
      const verified = rate.status === 'verified';
      assert.equal(html.includes(words), !verified, `${lang}/${slug}: words`);
      assert.equal(/[0-9]%/.test(html.slice(0, html.indexOf('policy-detail'))), verified, `${lang}/${slug}: number`);
      assert.ok(html.includes(`href="${escapeHtml(rate.sourceUrl)}"`), `${lang}/${slug}: link`);
      if (verified) assert.ok([rate.decisionDate, rate.effectiveDate, rate.observationDate].some(date => date && html.includes(date)), `${lang}/${slug}: date`);
    }
  }
});

test('a country without a model says so and shows no note about a model', async () => {
  const page = await mount();
  for (const [slug, profile] of Object.entries(page.profiles)) {
    page.select(slug);
    const html = page.elements.dsgeContent.innerHTML;
    const available = profile.dsge.status === 'available';
    assert.equal(html.includes('This model is a working paper'), available, slug);
    assert.equal(html.includes('There is no model for this country yet.'), !available, slug);
  }
});
