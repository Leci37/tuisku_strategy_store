// renderVals(): the values object the views read, with the names of the prototype's renderVals()
// (Storefront v7.dc.html), computed from the server's data. Split by area: shop (Lite, Pro, filters),
// cart (bundles, pack, quote), pages (strategy page, compare, My strategies, thanks, dialogs).
import { translator, formatters, tvSymbolUrl, LOCAL_CURRENCY, linkCounts } from './fmt.js';
import { strategyPath } from './route.js';
import { shopVals } from './vals_shop.js';
import { cartVals } from './vals_cart.js';
import { pageVals } from './vals_pages.js';

const TX_KEYS = ['toolName', 'language', 'cart', 'emptyCart', 'codePh', 'apply', 'checkout', 'reset', 'onlyFree', 'collectionPrivate', 'strategies', 'sortNp', 'sortWin', 'sortPrice', 'sortTrades', 'npPct', 'avgProfit', 'monthsTrained', 'view', 'viewRows', 'viewCards', 'viewTableTab', 'tabNew', 'addToCart', 'inCartBtn', 'download', 'riskTitle', 'riskText', 'riskShort', 'legalPrivacy', 'legalCookies', 'legalTerms', 'legalNotice', 'contactMenu', 'proView', 'liteTitle', 'liteSub', 'searchPh', 'loadMore', 'haveCode', 'noMatch', 'searchAll', 'tradesWord', 'rowsPerPage', 'addFilter', 'colBacktest', 'strategyChart', 'candleChart', 'openTv', 'fSymbol', 'fTimeframe', 'fIndicators', 'any', 'tourOpen', 'tourBack', 'tourClose', 'email', 'bundles', 'freeTitle', 'freeText', 'newsOpt', 'sendLink', 'freeSent', 'myStrategies', 'mineSub', 'newLink', 'backShop', 'thanksTitle', 'thanksSub', 'downloadAll', 'totalPaid', 'paidWith', 'installTitle', 'goMine', 'selAll', 'selNone', 'searchSmall', 'clearAll', 'openPage', 'newTab', 'allResults', 'aboutInd', 'seeInd', 'scriptPreview', 'lockedNote', 'sinceRelease', 'liveVsBacktest', 'demoFigures', 'compare', 'compareTitle', 'compareMax', 'grade', 'packTitle', 'done', 'favourites', 'favEmpty', 'versions', 'v2note', 'v1note', 'updateAvail', 'getUpdate', 'trustPaypal', 'trustLinks', 'trustInvoice', 'currencyLabel', 'howItDecides', 'overviewTab', 'howTeaserTitle', 'howTeaserText', 'toSheet', 'scriptRest', 'buyScriptTitle', 'buyScriptText', 'formatsNote', 'fmtPineDesc', 'fmtMd', 'fmtMdDesc', 'fmtPyDesc', 'fmtJsDesc',
  'liveUnknown', 'signOut', 'errServer', 'linksHiddenTitle', 'linksHiddenText', 'signInToDownload',
  'proofTitle', 'proofText', 'proofSent', 'proofConfirmTitle', 'proofConfirm', 'errProofExpired', 'dialogClose'];
const GRADE_BG = { A: '#15803d', B: '#0e7c98', C: '#5a6b80', D: '#c0392b' };
const stop = e => { if (e && e.stopPropagation) e.stopPropagation(); };

export function renderVals(app) {
  const s = app.state;
  // el idioma y la dirección, los de la carcasa del núcleo; los textos, su diccionario
  const lang = s.lang;
  const rtl = s.dir === 'rtl';
  const t = translator(s.dict, {}, lang);
  // el «≈» sólo con un cambio del día (el del BCE, con su fecha): con los de ejemplo del repo, sin fecha, los precios
  // van en dólares; antes salían «≈ 63 €» con un cambio que nadie había mirado (2026-11-15)
  const rates = (s.fx && s.fx.date && s.fx.rates) || {};
  const f = formatters(lang, { local: s.cur === 'local', rate: rates[LOCAL_CURRENCY[lang]] || 0 });
  // el chip de la moneda sólo cambia algo si el idioma tiene otra moneda y su cambio llegó (API #5); si no
  // (inglés, o sin cambios), se queda en USD: antes, el clic cambiaba la elección sin que se viera nada y
  // la arrastraba a otro idioma
  const localCur = LOCAL_CURRENCY[lang] || 'USD', canLocal = localCur !== 'USD' && rates[localCur] > 0;
  const tx = {};
  TX_KEYS.forEach(k => { tx[k] = t(k); });
  const contact = (s.cfg && s.cfg.contact_email) || '';
  tx.contactProblems = t('contactProblems', { e: contact });
  tx.formatsSupport = t('formatsSupport');
  // la fila de confianza dice lo que dicen los ajustes del servidor, no las cifras de ejemplo del diseño; cada cuenta,
  // con la forma que pide su número (en árabe, 2 lleva el dual, de 3 a 10 el plural y de 11 a 99 el singular)
  const links = linkCounts(t, f, (s.cfg && s.cfg.download_days) || 7, (s.cfg && s.cfg.max_downloads) || 10);
  tx.trustLinks = t('trustLinks', links);
  // el paso 3 del recorrido de bienvenida: los enlaces valen DOWNLOAD_DAYS (decía 7, escrito en el texto; 2026-11-25)
  tx.tour3Text = t('tour3Text', { days: links.days });
  // el «Hecho» de la gratis: su enlace vale DOWNLOAD_DAYS (decía 7, escrito en el texto)
  tx.freeSent = t('freeSent', { days: links.days });

  // la escala de las barras de la página de la estrategia: el mejor backtest del catálogo (del servidor).
  // Con la del diseño (100 %, para backtests de 71–86 %), los de 0,03–0,44 % del catálogo de 2026-10 no se veían
  const nppTop = s.cfg && s.cfg.npp_max > 0 ? s.cfg.npp_max : 100;
  const cfg = s.cfg || {};
  // a buyer's collection goes by its own best, not by the catalogue's (npp_max_of, EF-16)
  const nppTopOf = r => (r.collection && cfg.npp_max_of && cfg.npp_max_of[r.collection]) || nppTop;
  // «Desde su publicación» sólo cuando alguna estrategia tiene cifra (since_release, API #1): sin ninguna, cada
  // ficha decía «—» y su barra salía vacía. Vuelve sola cuando las hay
  const liveOn = cfg.since_release > 0;
  // la explicación de la nota dice desde cuántas operaciones es cada letra (GRADE_CUTOFFS, del servidor); el número de
  // la A elige la forma del plural (en árabe, «10 صفقات» pero «100 صفقة»)
  const cuts = Array.isArray(cfg.grade_cutoffs) && cfg.grade_cutoffs.length === 3 ? cfg.grade_cutoffs : null;
  const gradeCuts = cuts ? ' ' + t('gradeCuts', { a: f.int(cuts[0]), b: f.int(cuts[1]), c: f.int(cuts[2]) }, cuts[0]) : '';
  // lo que ya es de la cuenta (API #15, Mis estrategias; sin sesión, nada), por id
  const mine = new Map(((s.mine && s.mine.items) || []).map(x => [x.id, x]));
  const c = { app, s, t, tx, f, lang, rtl, contact, nppTopOf, liveOn, gradeCuts, ownedOf: id => mine.get(id) || null };
  c.mk = r => rowVals(c, r);
  const cart = cartVals(c); // also gives c.inCart and c.toggleCart, which every row uses
  const shop = shopVals(c);
  const pages = pageVals(c);

  return {
    lang, dir: rtl ? 'rtl' : 'ltr', g90: rtl ? '270deg' : '90deg', tickShift: rtl ? 'translateX(100%)' : 'translateX(-100%)',
    tx, barStart: app.props.barStart, barEnd: app.props.barEnd, liveOn,
    // el aviso de sobreajuste (Lite y Pro), cuando se sabe: entre cuántas estrategias probadas se eligieron
    // estas, y que sus cifras son de datos que los modelos no vieron
    // (las probadas eligen la forma del plural: en árabe, «1503 استراتيجيات» pero «1531 استراتيجية»)
    riskTried: cfg.tried ? ' ' + t('riskTried', { n: f.int(cfg.strategies), m: f.int(cfg.tried) }, cfg.tried) + riskRule(cfg, t, f) : '',
    tvHow: () => app.openInstall(), tvTitle: t('instTourTitle'),
    isLocal: f.isLocal, curLabel: f.curLabel, curFixed: !canLocal, curCursor: canLocal ? 'pointer' : 'default',
    toggleCur: () => { if (canLocal) app.setState(st => ({ cur: st.cur === 'local' ? 'usd' : 'local' })); },
    isPhone: s.vw < 640,
    goShop: () => app.go({ page: 'shop' }),
    goMine: () => app.goMine(),
    modeTabs: [['lite', 'Lite', 'fa-solid fa-bolt'], ['pro', 'Pro', 'fa-solid fa-chart-line']].map(([k, label, icon]) => {
      const on = (s.mode === 'pro' ? 'pro' : 'lite') === k;
      // un solo alto de Tab en el grupo, el elegido; las flechas cambian (onModeKey)
      return { label, icon, on: String(on), tab: on ? 0 : -1, bg: on ? '#0950e3' : 'transparent', color: on ? '#ffffff' : '#5a6b80', shadow: on ? '0 4px 12px rgba(9,80,227,.25)' : 'none',
        go: () => app.setMode(k) };
    }),
    // Lite | Pro es un grupo de radio: cualquier flecha pasa al otro (con dos, también en árabe) y el foco
    // va con la elección
    onModeKey: e => {
      if (!['ArrowLeft', 'ArrowRight', 'ArrowUp', 'ArrowDown'].includes(e.key)) return;
      e.preventDefault();
      app.setMode(s.mode === 'pro' ? 'lite' : 'pro');
      setTimeout(() => { const b = document.querySelector('[data-ef-bar=start] [role=radio][aria-checked=true]'); if (b) b.focus(); });
    },
    ...shop, ...cart, ...pages,
    anyMenu: s.addOpen || !!s.openPill || !!s.openSel,
    closeMenus: () => app.setState({ addOpen: false, openPill: '', openSel: '' })
  };
}

// el lang y el dir de la explicación del indicador: los de la página, salvo si llega en otro idioma (sin traducir: en
// inglés). Nunca null: Preact lo pondría como lang="" («idioma desconocido»), no como «el de la página»
const exMarks = (r, c) => (r.ind_lang && r.ind_lang !== c.lang ? { exLang: r.ind_lang, exDir: 'auto' }
  : { exLang: c.lang, exDir: c.rtl ? 'rtl' : 'ltr' });

// The filter every strategy on sale passes (catalogue/listed.json; /api/config rule), after how many were tried
function riskRule(cfg, t, f) {
  const r = cfg.rule;
  return r ? ' ' + t('riskRule', { n: f.int(r.min_trades), pf: f.num(r.min_profit_factor, 2), pct: f.pct0(r.beats_random_pct) }, r.min_trades) : '';
}

// One strategy as every list, card and page shows it (the prototype's mk()).
function rowVals(c, r) {
  const { app, s, t, tx, f } = c;
  const id = r.id, inCart = c.inCart(id), open = s.expanded === id;
  const fav = s.favs.includes(id), cmp = s.compare.includes(id);
  // ya es de la cuenta: «Ya es tuya», nunca «Comprar» (el servidor tampoco la vende suelta: errAlreadyOwned, E8); su
  // .pine si el enlace vale y es la versión de hoy, si no Mis estrategias (que da otro enlace o la actualización)
  // «Ya es tuya» (E8) si su enlace sirve o se puede renovar: no una gratis que ya es de pago con el enlace caducado, ni
  // la v1 de una caducada cuya v2 no va con la compra; esas se pueden comprar (como dice el servidor, mine.held)
  const had = c.ownedOf(id);
  const own = had && (had.url || had.update || (had.kind === 'free' ? r.price === 0 : had.version >= (r.version || 1))) ? had : null;
  const ownedPine = own && own.url && !own.update ? own.url : '';
  const live = r.live;
  const tipFor = m => () => app.setState(st => ({ tip: st.tip === id + ':' + m ? '' : id + ':' + m }));
  const openAt = tab => e => { stop(e); app.go({ page: 'detail', detail: id, detTab: tab }); };
  const toggleRow = () => app.setState(st => ({ expanded: st.expanded === id ? '' : id }));
  return {
    // la explicación del indicador llega en el idioma de la página (API #2 y #3); la que no está traducida, en
    // inglés, lo dice (ind_lang): sólo entonces lleva lang="en" y dir="auto"
    id, ticker: r.ticker, name: r.name, key: r.key, ind: r.ind, ex: r.ind_text || '', ...exMarks(r, c),
    icon: r.icon, interval: r.interval, index: r.index,
    priceLabel: r.price === 0 ? t('landingFree') : f.pmoney(r.price),
    // cuántas operaciones, con la forma del plural que pide el número (en árabe, «9 صفقات» pero «36 صفقة»)
    grade: r.grade, gradeBg: GRADE_BG[r.grade] || '#5a6b80', gradeTip: t('gradeTip', { n: f.int(r.tr) }, r.tr) + c.gradeCuts,
    // since release is measured by a daily job; until it has run there is nothing to show
    live: live == null ? '—' : f.pctS(live), liveColor: live == null ? '#5a6b80' : live >= 0 ? '#15803d' : '#c0392b',
    barBt: Math.max(0, Math.min(100, (r.npp || 0) / c.nppTopOf(r) * 100)) + '%',
    barLive: live == null ? '0%' : Math.min(100, Math.abs(live) / c.nppTopOf(r) * 100) + '%',
    releaseLabel: f.fmtDate(r.release),
    // released in the last NEW_DAYS days: the server says so (the same rule as the New tab's count)
    isNew: !!r.is_new,
    favIcon: fav ? 'fa-solid fa-heart' : 'fa-regular fa-heart', favColor: fav ? '#c0392b' : '#5a6b80',
    // the second click of a double click does not undo the first (docs/ESTADO.md, EF-23)
    onFav: e => { stop(e); if (!(e && e.detail > 1)) app.toggleFav(id); },
    cmpBg: cmp ? '#16263a' : '#ffffff', cmpColor: cmp ? '#ffffff' : '#5a6b80',
    onCompare: e => { stop(e); app.toggleCompare(id); },
    // for_sale: false, taken off the shop (listed.json) or a buyer's collection: its page opens, without a button that
    // the server would refuse
    isFree: r.price === 0 && r.for_sale !== false, isPaid: r.price > 0 && r.for_sale !== false,
    np: f.money(r.np), npp: f.pct(r.npp), nppSigned: f.pctS(r.npp), trades: f.int(r.tr), tradesWord: t('tradesWord', null, r.tr), win: f.pct(r.w), avg: f.money(r.avg), months: f.int(r.m),
    // lists load the 640px WebP; the strategy page swaps in the full PNG
    profit: r.thumb_profit || r.profit, candle: r.thumb_candle || r.candle,
    tvUrl: tvSymbolUrl(r.tv_symbol),
    cartLabel: inCart ? tx.inCartBtn : tx.addToCart, buyLabel: inCart ? tx.inCartBtn : t('buy'),
    cartIcon: inCart ? 'fa-solid fa-check' : 'fa-solid fa-cart-plus',
    cartBg: inCart ? '#e9f0fd' : 'linear-gradient(135deg,#0950e3,#0e7c98)', buyBg: inCart ? '#e9f0fd' : '#0950e3',
    cartColor: inCart ? '#0950e3' : '#ffffff', buyColor: inCart ? '#0950e3' : '#ffffff',
    cartBorder: inCart ? '#c5d6f8' : 'transparent', buyBorder: inCart ? '#c5d6f8' : '#0950e3',
    onCart: e => { stop(e); c.toggleCart(id); },
    isOpen: open, openBg: open ? '#f7faff' : 'transparent',
    onToggle: toggleRow,
    // el botón del ticker en la Tabla (el teclado llega a él): sin parar el clic, la fila lo abriría otra vez
    onToggleKey: e => { stop(e); toggleRow(); },
    onOpen: openAt('overview'), onTree: openAt('tree'),
    tabHref: strategyPath(id), treeHref: strategyPath(id, true),
    indUrl: r.ind_url || 'https://www.tradingview.com/scripts/',
    onFree: e => { stop(e); app.openFree(id); },
    isOwned: !!own, canBuy: r.price > 0 && !own && r.for_sale !== false, canClaim: r.price === 0 && !own && r.for_sale !== false,
    ownedLabel: t('ownedYours') + ' · ' + (ownedPine ? tx.download : tx.myStrategies), ownedHref: ownedPine || '/mine',
    // Mis estrategias sin recargar la página, salvo que se pida en otra pestaña o ventana (Ctrl, Cmd, Mayús); el clic
    // no abre ni pliega la fila de la Tabla
    ownedGo: e => { stop(e); if (ownedPine || e.button || e.ctrlKey || e.metaKey || e.shiftKey || e.altKey) return; e.preventDefault(); app.goMine(); },
    tipOpen: s.tip.startsWith(id + ':'),
    tipText: s.tip === id + ':npp' ? t('expNpp') : s.tip === id + ':win' ? t('expWin') : t('expTrades'),
    tipNpp: tipFor('npp'), tipWin: tipFor('win'), tipTrades: tipFor('trades'), tipClose: () => app.setState({ tip: '' })
  };
}
