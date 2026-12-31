// La tienda de Edgefolio: la lógica del diseño v7 (class Component de Storefront v7.dc.html) sobre la API
// de verdad. El estado, lo que se carga y las acciones viven aquí; lib/vals.js convierte el estado en los
// valores que leen las vistas. Nada de lo que es del servidor se calcula aquí: precios, totales y listas.
// Los textos son los del diccionario del núcleo (/zt/i18n.json: los de la tienda más los comunes) y el
// idioma, el de la carcasa (<html lang>): al cambiarlo en su menú, «zt:language» repinta la página.
import { Component } from '../vendor/preact.module.js';
import Storefront from './views/storefront.js';
import { api, post } from './lib/api.js';
import { read, write, readJSON, writeJSON } from './lib/saved.js';
import { parseLocation, pathOf } from './lib/route.js';
import { proQuery, Q_MAX, retrack } from './lib/filters.js';
import { translator } from './lib/fmt.js';
import { renderVals } from './lib/vals.js';
import { PRO_SIZE } from './lib/vals_shop.js';
import { withoutOverlap } from './lib/vals_cart.js';
import { topDialog, shield, unshield, focusIn, giveBack, keepTab } from './lib/modal.js';
import { log } from './lib/log.js';

const LITE_SIZE = 24;
const PACK_FIND = 40;
const CART_KEY = 'edgefolio-cart-v1';
const FAVS_KEY = 'edgefolio-favs-v1';
const list = x => (Array.isArray(x) ? x.filter(v => typeof v === 'string') : []);
// Un código guardado que el servidor no acepta (más de 64 caracteres, o no un texto) se olvida: hasta el 14-11-2026
// cada presupuesto daba errRequest, recargar no lo arreglaba y el carrito enseñaba «Pagas 0,00 US$».
const CODE_MAX = 64;
const savedCode = x => (typeof x === 'string' && x.length <= CODE_MAX ? x : '');
// lo que contesta un enlace de descarga abierto en la pestaña: el servidor devuelve aquí a la persona con la clave
// (errUpdateExpired: el de una versión de antes, con la estrategia caducada, daría la nueva)
const LINK_ERRORS = ['errLinkNotFound', 'errLinkExpired', 'errDownloadLimit', 'errStrategyGone', 'errFileMissing', 'errFormatCheck', 'errUpdateExpired'];

// Quita de la barra de direcciones lo que sólo vale una vez (un enlace de confirmación, un aviso).
function dropParams(...keys) {
  const qs = new URLSearchParams(location.search);
  keys.forEach(k => qs.delete(k));
  const rest = qs.toString();
  history.replaceState(history.state, '', location.pathname + (rest ? '?' + rest : '') + location.hash);
}

// What the list on screen was searched for, kept in this entry of the browser's history: a reload, or Back after one,
// finds it again (EF-26); a new visit starts clean, as in the design.
const LITE_TABS = ['hot', 'win', 'stocks', 'crypto', 'new', 'free'];
function searchOf(state) {
  const kept = state && state.search;
  if (!kept || typeof kept.q !== 'string' || !LITE_TABS.includes(kept.tab)) return {};
  return { q: kept.q.slice(0, Q_MAX), liteTab: kept.tab };
}

// El idioma y la dirección de la carcasa del núcleo (los de <html>).
const pageLang = () => (window.zt && zt.uiLang && zt.uiLang()) || document.documentElement.lang || 'es';
const pageDir = () => document.documentElement.dir === 'rtl' ? 'rtl' : 'ltr';
const toLogin = () => window.location.assign('/login?next=' + encodeURIComponent(location.pathname + location.search));

export class App extends Component {
  constructor(props) {
    super(props);
    const route = parseLocation(location);
    const cart = readJSON(CART_KEY, {}), favs = readJSON(FAVS_KEY, {});
    const pview = read('tuisku-sf-pview5');
    this.rows = new Map(); // every strategy row the browser has seen, by id
    this.full = new Set(); // ids whose full record (indicator text, versions) is in this.rows
    this.asked = new Set();
    this.timers = {};
    this.seq = {};
    this.modal = null; // el diálogo abierto de arriba: { el, opener, marked } (syncModal)
    this.favSaved = new Map(); // lo que la cuenta tiene guardado de una favorita con un cambio sin contestar (setFav)
    this.state = {
      dict: null, cfg: null, bundleDefs: null, fx: null,
      lang: pageLang(), dir: pageDir(), mode: read('tuisku-sf-mode') === 'pro' ? 'pro' : 'lite',
      pview: ['table', 'rows', 'cards'].includes(pview) ? pview : 'rows',
      ...route, vw: window.innerWidth,
      addOpen: false, openPill: '', cur: 'local',
      q: '', liteTab: 'hot', liteNear: '', liteElse: false, proNear: '', lite: null, liteTotal: 0, litePage: 0, counts: {}, tape: [],
      freeOnly: false, col: '', sort: 'np', sel: {}, rg: {}, draft: {}, openSel: '', selQ: '', moreOpen: '',
      pro: [], proTotal: 0, proFirst: 1, proPage: 0, proLoaded: false, hist: {}, options: {}, ranges: null,
      expanded: '', tip: '',
      ...(route.page === 'shop' ? searchOf(history.state) : {}),
      cart: list(cart.cart), bundles: list(cart.bundles), packIds: list(cart.packIds),
      code: savedCode(cart.code), applied: savedCode(cart.applied), codeState: '', codeOpen: !!savedCode(cart.applied), quote: null,
      favs: list(favs.favs), alerts: favs.alerts && typeof favs.alerts === 'object' ? favs.alerts : {},
      compare: [], cmpOpen: false, packOpen: false, packQ: '', packFound: [],
      freeFor: '', freeEmail: '', freeNews: false, freeSent: false, freeInMine: false, freeErr: '', freeBusy: false, dockH: 0, toastH: 0,
      // proofEmail: lo escrito en el campo; null hasta que se escribe algo (sale el de la cuenta), '' si se vació
      me: props.signedIn ? null : { email: null }, mine: null, proofEmail: null, proofErr: '', proofSent: false, proofExpired: false, proofOpen: false,
      proofToken: '', proofAs: '',
      receipt: null, instStep: -1, instFor: '',
      tourStep: route.page === 'shop' && !read('edgefolio-tour-v1') ? 0 : -1,
      error: '', errorVars: null, notice: '', paying: false, rowsV: 0, Tree: null, pine: {}
    };
  }

  // ---- lifecycle -------------------------------------------------------------------------------

  componentDidMount() {
    this.onResize = () => this.setState({ vw: window.innerWidth });
    this.onKeyDown = e => this.onKey(e);
    this.onPop = e => this.setState({ ...parseLocation(location), ...searchOf(e.state), tip: '' });
    // el menú de idioma de la carcasa: el diccionario ya está, sólo cambia el idioma
    this.onLang = () => this.setState({ lang: pageLang(), dir: pageDir() });
    this.onShow = e => { if (e.persisted) { this.paying = false; this.setState({ paying: false }); } };
    window.addEventListener('resize', this.onResize);
    window.addEventListener('pageshow', this.onShow);
    window.addEventListener('keydown', this.onKeyDown);
    window.addEventListener('popstate', this.onPop);
    document.addEventListener('zt:language', this.onLang);

    const dictionary = window.zt && zt.i18nReady ? zt.i18nReady : Promise.resolve(null);
    // sin diccionario no se pinta nada (render): el aviso es el que escribió el servidor en la plantilla
    // (zt.i18nReady no falla nunca: sin diccionario, da null)
    dictionary.then(dict => {
      if (dict) { this.setState({ dict }); return; }
      const note = document.querySelector('[data-ef-nodict]');
      if (note) note.hidden = false;
      this.fail({ network: true });
    });
    api('/api/config').then(cfg => this.setState({ cfg })).catch(e => this.fail(e));
    api('/api/bundles').then(bundleDefs => this.setState(st => ({ bundleDefs, ...withoutOverlap(st, bundleDefs) }))).catch(e => this.fail(e));
    api('/api/fx').then(fx => this.setState({ fx }))
      .catch(e => log.warn('FX rates not loaded: prices in dollars', { status: e && e.status }));
    this.loadTape('');
    // An account with a collection of its own (COLLECTION_USERS) starts with only those strategies shown
    if (this.props.signedIn) api('/api/me').then(me => { this.setState(me.collection ? { me, col: me.collection } : { me }); if (me.email) this.afterSignIn(); }).catch(e => {
      log.warn('Account not loaded: the page goes on as a guest', { status: e && e.status });
      this.setState({ me: { email: null } });
    });

    const qs = new URLSearchParams(location.search);
    if (this.state.page === 'thanks') this.capture(qs.get('token'));
    if (qs.get('checkout') === 'cancel') history.replaceState(null, '', '/'); // back from PayPal: the cart is still here
    // el enlace que confirma un correo: /mine?proof=<token> (sólo con la sesión abierta: /mine la pide)
    const proof = this.state.page === 'mine' && this.props.signedIn ? qs.get('proof') : null;
    if (proof) this.peekProof(proof);
    // back from a download link that no longer works (spent, expired): why, and My strategies gives a new one
    const link = qs.get('link');
    if (link) {
      if (LINK_ERRORS.includes(link)) this.setState({ error: link });
      dropParams('link');
    }
    // back from the link that confirms the news opt-in
    const news = qs.get('news');
    if (news) {
      const notices = { confirmed: 'newsConfirmed', expired: 'newsExpired', unsubscribed: 'newsUnsubscribed' };
      if (notices[news]) this.setState({ notice: notices[news] });
      dropParams('news');
    }
    this.sync(null);
    this.measureDock();
  }

  componentWillUnmount() {
    window.removeEventListener('resize', this.onResize);
    window.removeEventListener('keydown', this.onKeyDown);
    window.removeEventListener('popstate', this.onPop);
    document.removeEventListener('zt:language', this.onLang);
    window.removeEventListener('pageshow', this.onShow);
    Object.values(this.timers).forEach(clearTimeout);
    if (this.modal) unshield(this.modal.marked);
  }

  componentDidUpdate(prevProps, prevState) {
    this.sync(prevState);
    this.views(prevState);
    this.measureDock();
    this.syncModal();
  }

  // Los cambios de ventana (docs/tecnico/LOGS.md): una línea cuando cambia su clave, nunca por pintura, con un nombre
  // fijo de la tienda y nunca un dato (ni la estrategia de la ficha, ni lo buscado). Llegar a la página ya lo apunta el
  // servidor (la línea de la petición); moverse dentro no recarga, y lo dice esto. Los diálogos de la tienda son capas
  // del diseño (lib/modal.js), no zt.openDialog: el núcleo no los ve abrirse.
  views(prev) {
    const s = this.state;
    if (!prev) return;
    if (prev.page !== s.page) log.view('screen', s.page);
    else if (s.page === 'detail' && prev.detTab !== s.detTab) log.view('tab', 'detail.' + s.detTab);
    if (prev.mode !== s.mode) log.view('tab', s.mode);
    if (prev.liteTab !== s.liteTab) log.view('tab', 'lite.' + s.liteTab);
    if (prev.pview !== s.pview) log.view('tab', 'pro.' + s.pview);
    if (!prev.freeFor && s.freeFor) log.view('dialog', 'free');
    if (prev.tourStep < 0 && s.tourStep >= 0) log.view('dialog', 'tour');
    if (prev.instStep < 0 && s.instStep >= 0) log.view('dialog', 'install');
    if (!prev.cmpOpen && s.cmpOpen) log.view('dialog', 'compare');
    if (!prev.packOpen && s.packOpen) log.view('dialog', 'pack');
  }

  // Un diálogo abierto se queda con el teclado (lib/modal.js), sea cual sea el camino que lo abre o lo
  // cierra (un botón, Esc, «Hecho», el último paso): al abrirse, el foco entra y lo de detrás queda inert;
  // si lo enfocado desaparece dentro (un paso nuevo, «Enviarme el enlace» al mandarlo), el foco vuelve a
  // lo principal; al cerrarse, vuelve a quien lo abrió (si se abrió solo o ya no está, a <main>). Tab da la
  // vuelta dentro (onKey).
  syncModal() {
    const el = this.base && this.base.querySelectorAll ? topDialog(this.base) : null, cur = this.modal;
    if (cur && cur.el !== el) {
      unshield(cur.marked);
      if (!el) {
        this.modal = null;
        giveBack(cur.opener);
        return;
      }
    }
    if (!el) return;
    if (!cur || cur.el !== el) {
      // un diálogo que se abre encima de otro devuelve el foco adonde lo devolvía el primero
      this.modal = { el, opener: cur ? cur.opener : document.activeElement, marked: [] };
      shield(el, this.modal.marked);
      focusIn(el);
      return;
    }
    shield(el, cur.marked);
    const a = document.activeElement;
    if (!a || a === document.body) focusIn(el);
  }

  // The height of Lite's floating cart (the Compare pill and the cart box): toasts sit above it. It
  // changes with what the page paints (the pill, the code box, the width), so it is read after each paint.
  // También el del aviso que se ve (data-ef-toast): con un diálogo abierto, el diálogo le deja ese sitio arriba.
  measureDock() {
    const s = this.state, el = s.page === 'shop' && s.mode !== 'pro' ? document.querySelector('[data-sf-cart]') : null;
    const h = el ? el.offsetHeight : 0;
    if (h && h !== s.dockH) this.setState({ dockH: h });
    const toast = document.querySelector('[data-ef-toast]'), th = toast ? toast.offsetHeight : 0;
    if (th && th !== s.toastH) this.setState({ toastH: th });
  }

  // The ticker tape: the hot paid strategies, of the collection when one is ticked.
  loadTape(col) {
    api(this.inLang('/api/strategies?paid=1&sort=hot&size=12' + (col ? '&col=' + encodeURIComponent(col) : '')))
      .then(d => { this.keep(d.rows); if (this.state.col === col) this.setState({ tape: d.rows }); }).catch(e => this.fail(e));
  }

  // Brings the server's data in line with what the state shows: lists, missing rows, the quote.
  sync(prev) {
    const s = this.state;
    const changed = (...keys) => !prev || keys.some(k => prev[k] !== s[k]);
    if (changed('cart', 'bundles', 'packIds', 'code', 'applied')) {
      writeJSON(CART_KEY, { cart: s.cart, bundles: s.bundles, packIds: s.packIds, code: s.code, applied: s.applied });
    }
    if (!(s.me && s.me.email) && changed('favs', 'alerts')) writeJSON(FAVS_KEY, { favs: s.favs, alerts: s.alerts });
    // el título de la pestaña, en el idioma de la carcasa (el servidor ya lo pone al llegar; al moverse por
    // la tienda o cambiar de idioma, aquí)
    if (s.dict && changed('lang', 'dict', 'page', 'detail', 'detTab', 'rowsV')) {
      const title = this.tabTitle();
      if (title && title !== document.title) document.title = title;
    }

    if (s.page === 'shop' && (!prev || changed('page', 'q', 'liteTab'))) this.later('search', () => this.keepSearch(), 150);
    if (s.page === 'shop' && s.mode === 'pro') {
      const key = proQuery(s, s.ranges);
      if (key !== this.proKey) {
        const first = this.proKey == null;
        this.proKey = key;
        this.later('pro', () => this.loadPro(1, false), first ? 0 : 150);
      }
    } else if (s.page === 'shop') {
      const key = new URLSearchParams({ tab: s.liteTab, q: s.q.trim().slice(0, Q_MAX), ...(s.col ? { col: s.col } : {}) }).toString();
      if (key !== this.liteKey) {
        const first = this.liteKey == null;
        this.liteKey = key;
        this.later('lite', () => this.loadLite(1), first ? 0 : 150);
      }
      if (changed('page', 'mode', 'liteTab', 'dict', 'lang', 'vw', 'counts')) this.showTab();
    }

    if (prev && prev.lang !== s.lang) this.relang();
    if (prev && prev.col !== s.col) {
      log.info('Collection filter changed', { on: !!s.col });
      this.loadTape(s.col);
    }
    const bundleIds = s.bundleDefs ? s.bundleDefs.bundles.flatMap(b => b.ids) : [];
    this.fetchRows([...s.cart, ...s.packIds, ...s.compare, ...s.favs, ...bundleIds, s.freeFor, s.instFor]);
    if (s.page === 'detail' && s.detail) this.fetchFull(s.detail);
    const d = s.page === 'detail' ? this.rows.get(s.detail) : null;
    if (d && d.preview && s.pine[d.preview] === undefined && !this.asked.has(d.preview)) this.fetchPreview(d.preview);
    // el código del árbol, al abrir su pestaña; si no llegó, otra vez al volver a ella (desde la ficha, otra
    // página o el historial) o al pulsarla (showHow), nunca solo: sin red se pediría sin parar
    if (s.page === 'detail' && s.detTab === 'tree' && !s.Tree && (!this.treeAsked || (this.treeFailed && changed('page', 'detail', 'detTab')))) this.loadTree();

    const body = this.cartBody(), quoteKey = JSON.stringify(body);
    // de vuelta de PayPal, el carrito espera al cobro: el que paga lo vacía (paid_now), y presupuestar antes lo que se
    // acaba de comprar daría errAlreadyOwned (E8) y su aviso en la página de gracias
    const capturing = s.page === 'thanks' && !s.receipt;
    if (!capturing && quoteKey !== this.quoteKey) {
      this.quoteKey = quoteKey;
      if (body.items.length || body.bundles.length || body.pack.length) this.later('quote', () => this.loadQuote(body, quoteKey), 120);
      else if (s.quote) this.setState({ quote: null });
    }

    // Mis estrategias, en su página; en la de una estrategia («Actualización disponible» es sólo para quien la tiene) y en
    // la tienda (sus fichas dicen «Ya es tuya», E8), en silencio y una vez: ahí un fallo no merece un aviso. Después de un
    // cobro, una gratis o un correo demostrado (mineChanged), otra vez: antes, al volver de Gracias o al mandar la
    // gratis, todo lo de la cuenta decía «Comprar» en la tienda hasta recargar
    const mineWanted = s.page === 'mine' || ((s.page === 'detail' || s.page === 'shop') && !this.mineQuietTried);
    if (s.me && s.me.email && mineWanted && !s.mine && !this.mineLoading && !this.uploading) this.loadMine(s.page !== 'mine');
    if (s.packOpen && s.packQ.trim().slice(0, Q_MAX) !== this.packKey) {
      const first = this.packKey == null;
      this.packKey = s.packQ.trim().slice(0, Q_MAX);
      this.later('pack', () => this.loadPack(), first ? 0 : 150);
    }
  }

  later(name, fn, ms) {
    clearTimeout(this.timers[name]);
    this.timers[name] = setTimeout(fn, ms);
  }

  // A newer request of the same kind makes an older answer stale: only the last one is applied.
  ticket(name) {
    const n = (this.seq[name] || 0) + 1;
    this.seq[name] = n;
    return () => this.seq[name] === n;
  }

  // Lo que falló, en el idioma de quien mira: la clave que contestó el servidor ({"error": "errAlgo"}),
  // si el diccionario la tiene; si no, un texto según el tipo de fallo. Sólo una petición sin respuesta
  // es un error de red; cualquier otra cosa sin código es un fallo de la página: a la consola, y a quien
  // mira se le pide que lo intente más tarde.
  // En el log: un fallo de la página, error (con 0.36 llega al servidor: la página pide con lib/api.js, no con
  // zt.fetchJSON, y el núcleo no ve sus fallos); uno de red, info (no llegó al servidor, y mandárselo fallaría igual);
  // un 5xx, info (el servidor ya lo apuntó); un rechazo con su clave, nada (lo apunta el servidor).
  fail(e) {
    const st = e && e.status;
    if (e && e.network) log.info('No answer from the server (network)');
    else if (!st) log.error('Page failure', e instanceof Error ? e : undefined);
    else if (st >= 500) log.info('The server failed', { status: st });
    const own = e && e.key && this.state.dict && this.state.dict[e.key] ? e.key : '';
    const key = own || (e && e.network ? 'errShopNetwork' : !st ? 'errLater' : st === 402 ? 'errPayment' : st === 404 || st === 410 ? 'errLinkNotFound'
      : st === 429 ? 'errTooMany' : st >= 500 ? 'errLater' : 'errRequest');
    this.setState({ error: key, errorVars: own && e.detail && e.detail.vars ? e.detail.vars : null });
  }

  // ---- rows ------------------------------------------------------------------------------------

  keep(rows, full) {
    (rows || []).forEach(r => {
      if (!r || !r.id) return;
      this.rows.set(r.id, { ...(this.rows.get(r.id) || {}), ...r });
      if (full) this.full.add(r.id);
    });
  }

  row(id) {
    return (id && this.rows.get(id)) || null;
  }

  fetchRows(ids) {
    ids.forEach(id => {
      if (!id || this.rows.has(id) || this.asked.has(id)) return;
      this.fetchOne(id);
    });
  }

  fetchFull(id) {
    if (this.full.has(id) || this.asked.has('full:' + id)) return;
    this.asked.add('full:' + id);
    this.fetchOne(id);
  }

  fetchOne(id) {
    this.asked.add(id);
    api(this.inLang('/api/strategies/' + encodeURIComponent(id))).then(r => {
      this.keep([r], true);
      // an old address or a cart saved by the first shop names the strategy by its alias (the base64 of
      // its key), which the server resolves: from now on, by its id
      if (r.id && r.id !== id) {
        const swap = arr => [...new Set(arr.map(x => (x === id ? r.id : x)))];
        this.setState(st => ({ cart: swap(st.cart), packIds: swap(st.packIds), compare: swap(st.compare), favs: swap(st.favs),
          freeFor: st.freeFor === id ? r.id : st.freeFor }));
        if (this.state.page === 'detail' && this.state.detail === id) this.go({ detail: r.id }, { replace: true, scroll: false });
      }
      this.setState(st => ({ rowsV: st.rowsV + 1 }));
    }).catch(e => {
      if (e.status !== 404) { this.fail(e); return; }
      // gone from the catalogue: drop it from what the browser remembers
      log.info('Strategy no longer listed: forgotten in this browser', { strategy: id });
      const drop = arr => arr.filter(x => x !== id);
      this.setState(st => ({ cart: drop(st.cart), packIds: drop(st.packIds), compare: drop(st.compare), favs: drop(st.favs),
        freeFor: st.freeFor === id ? '' : st.freeFor }));
      if (this.state.page === 'detail' && this.state.detail === id) {
        this.fail(e);
        this.go({ page: 'shop' }, { replace: true });
      }
    });
  }

  // Lo que se pide del catálogo, en el idioma de la página: la explicación del indicador de cada fila llega en él
  // (API #2 y #3). Manda sobre la cookie y la cuenta: una página abierta con ?lang=fr y una cuenta en español no la
  // recibe en español. ?ind_lang= y no ?lang=, que el núcleo guarda en la cookie del idioma: una pestaña en otro idioma
  // cambiaba con cada lista el de la próxima visita.
  inLang(path) {
    return path + (path.includes('?') ? '&' : '?') + 'ind_lang=' + encodeURIComponent(this.state.lang);
  }

  // Otro idioma: lo que enseña la explicación se pide otra vez, sin moverse de donde está: la ficha a la vista
  // (fetchFull, en este mismo sync) y las páginas de Pro que se ven; Pro, si no se ve, al volver a él. Mientras
  // tanto, la de antes dice su idioma (exLang).
  relang() {
    this.full.clear();
    [...this.asked].forEach(k => { if (k.startsWith('full:')) this.asked.delete(k); });
    const s = this.state;
    if (s.page === 'shop' && s.mode === 'pro' && this.proKey != null && s.proPage > 0) this.reloadPro();
    else this.proKey = null;
  }

  reloadPro() {
    const s = this.state, fresh = this.ticket('pro'), pages = [];
    for (let p = s.proFirst; p <= s.proPage; p++) pages.push(p);
    Promise.all(pages.map(p => api(this.inLang('/api/strategies?' + this.proKey + '&size=' + PRO_SIZE + '&page=' + p))))
      .then(ds => {
        if (!fresh()) return;
        const rows = ds.flatMap(d => d.rows);
        this.keep(rows);
        this.setState({ pro: rows });
      }).catch(e => this.fail(e));
  }

  fetchPreview(url) {
    this.asked.add(url);
    // la respuesta de un fallo también se lee: Chromium no da por acabada una no-store que nadie lee (núcleo 0.28)
    const failed = status => { log.warn('Script preview not loaded', { status }); return ''; };
    fetch(url).then(r => (r.ok ? r.text() : r.text().then(() => failed(r.status)))).catch(() => failed(0))
      .then(text => this.setState(st => ({ pine: { ...st.pine, [url]: text } })));
  }

  // Un módulo que no llega es un fallo de red. El navegador recuerda el fallo de su dirección (otro import()
  // falla en el acto, sin pedir nada): cada intento nuevo va a otra (?retry=N). Recuerda también el de una de
  // sus piezas (views/tree/…), que tree.js importa sin ?retry: si falló una de ellas, sólo recargar lo arregla.
  // Si llega en otro intento, el aviso de red que dejó el fallo ya no es verdad: se va (antes se quedaba encima
  // del árbol hasta cerrarlo).
  loadTree() {
    const n = this.treeTries || 0;
    this.treeAsked = true;
    this.treeFailed = false;
    import(n ? './tree.js?retry=' + n : './tree.js')
      .then(m => this.setState(st => ({ Tree: m.StrategyTree, ...(n && st.error === 'errShopNetwork' ? { error: '' } : {}) })))
      .catch(e => { this.treeTries = n + 1; this.treeFailed = true; this.fail({ network: true, cause: e }); });
  }

  // «Cómo decide» (su pestaña y el botón de la ficha): si el código del árbol no llegó, pulsarla lo vuelve a
  // pedir, también con la pestaña ya puesta.
  showHow() {
    if (this.treeFailed) this.treeAsked = false;
    this.go({ detTab: 'tree' }, { scroll: false });
  }

  // El título de la pestaña: el de la tienda o, en la página de una estrategia, cuál es (un ticker tiene hasta
  // 17), como su cabecera y sus etiquetas, y la pestaña de la página; el mismo que pone el servidor
  // (templates/edgefolio/shop.html). Mientras no llega su fila, nada: se queda el que hay.
  tabTitle() {
    const s = this.state, t = translator(s.dict, {}, s.lang);
    if (s.page !== 'detail') return 'Edgefolio · ' + t('toolName');
    const r = this.row(s.detail);
    return r ? [r.name || r.ticker, r.ticker, r.key, r.interval, s.detTab === 'tree' ? t('howItDecides') : '', 'Edgefolio'].filter(Boolean).join(' · ') : '';
  }

  // ---- lists -----------------------------------------------------------------------------------

  keepSearch() {
    const { page, q, liteTab } = this.state, kept = searchOf(history.state);
    if (page !== 'shop' || ((kept.q || '') === q.slice(0, Q_MAX) && (kept.liteTab || 'hot') === liteTab)) return;
    try { history.replaceState({ ...history.state, search: { q: q.slice(0, Q_MAX), tab: liteTab } }, ''); } catch (e) { /* too many changes for the browser: the next one keeps it */ }
  }

  loadLite(page) {
    const fresh = this.ticket('lite');
    api(this.inLang('/api/strategies?' + this.liteKey + '&size=' + LITE_SIZE + '&page=' + page)).then(d => {
      if (!fresh()) return;
      this.keep(d.rows);
      this.setState(st => ({ lite: page === 1 ? d.rows : [...(st.lite || []), ...d.rows], liteTotal: d.total, litePage: page, liteNear: d.near || '', liteElse: !!d.elsewhere, counts: d.counts || st.counts }));
    }).catch(e => this.fail(e));
  }

  // Table pages replace the list; "Load more" (rows, cards) appends the next page.
  loadPro(page, append) {
    const fresh = this.ticket('pro'), key = this.proKey, facets = this.facetsKey !== key;
    api(this.inLang('/api/strategies?' + key + '&size=' + PRO_SIZE + '&page=' + page + (facets ? '&facets=1' : ''))).then(d => {
      if (!fresh()) return;
      this.keep(d.rows);
      const patch = { pro: append ? [...this.state.pro, ...d.rows] : d.rows, proTotal: d.total, proPage: page, proNear: d.near || '', proLoaded: true, counts: d.counts || this.state.counts };
      if (!append) patch.proFirst = page;
      if (d.hist) {
        this.facetsKey = key;
        Object.assign(patch, { hist: d.hist, options: d.options || {}, ranges: d.ranges || null,
          rg: retrack(this.state.rg, this.state.ranges, d.ranges || null) });
      }
      this.setState(patch);
    }).catch(e => this.fail(e));
  }

  loadPack() {
    const fresh = this.ticket('pack'), q = this.packKey;
    api(this.inLang('/api/strategies?paid=1&sort=hot&size=' + PACK_FIND + (q ? '&q=' + encodeURIComponent(q) : ''))).then(d => {
      if (!fresh()) return;
      this.keep(d.rows);
      this.setState({ packFound: d.rows });
    }).catch(e => this.fail(e));
  }

  // ---- cart and checkout -----------------------------------------------------------------------

  cartBody() {
    const s = this.state, size = s.bundleDefs ? s.bundleDefs.pack.size : 0;
    const custom = s.bundles.includes('custom') && s.packIds.length === size;
    return { items: s.cart, bundles: s.bundles.filter(b => b !== 'custom'), pack: custom ? s.packIds : [], code: s.applied };
  }

  loadQuote(body, key) {
    post('/api/quote', body).then(q => {
      if (this.quoteKey !== key) return;
      const patch = { quote: q };
      if (body.code && q.code_status === 'applied') patch.codeState = 'ok';
      if (body.code && q.code_status === 'invalid') Object.assign(patch, { codeState: 'bad', applied: '' });
      this.setState(patch);
    }).catch(e => {
      if (this.quoteKey !== key) return;
      // ids o lotes que el servidor ya no vende (un carrito viejo de este navegador): fuera. Cualquier
      // otro rechazo (una estrategia dos veces, un pack que no vale) se enseña, nunca se repite.
      const d = e.detail || {}, gone = d.error === 'errUnknownItems' || d.error === 'errUnknownBundles' ? d.items || d.bundles || [] : [];
      if (e.status === 400 && gone.length) {
        log.warn('Cart: dropped what the server no longer sells', { n: gone.length });
        this.setState(st => ({ cart: st.cart.filter(x => !gone.includes(x)), bundles: st.bundles.filter(x => !gone.includes(x)), packIds: st.packIds.filter(x => !gone.includes(x)) }));
      } else if (!this.dropOwned(e)) this.fail(e);
    });
  }

  // Lo que ya es de la cuenta no se vende otra vez suelto (E8): el servidor lo rechaza (409 errAlreadyOwned, con los
  // ids como se mandaron), la página lo quita del carrito y lo dice el aviso (su texto es el del rechazo). Un carrito
  // de antes de entrar, o de otra pestaña, lo puede llevar. Lotes y pack, no: el servidor no los rechaza.
  dropOwned(e) {
    const d = (e && e.detail) || {}, own = Array.isArray(d.items) ? d.items : [];
    if (e.status !== 409 || d.error !== 'errAlreadyOwned' || !own.length) return false;
    log.info('Cart: dropped what the account already owns', { n: own.length });
    this.setState(st => ({ cart: st.cart.filter(x => !own.includes(x)), error: '', notice: 'cartUpdated' }));
    // lo que la página sabía de la cuenta era de antes (una compra en otra pestaña): otra vez, para que sus fichas digan
    // «Ya es tuya»
    if (this.signedIn() && !this.mineLoading) this.loadMine(true);
    return true;
  }

  // The code is checked by the server's quote (never here). An empty box takes the code off; applying
  // the code that is already applied keeps its «applied» (the quote does not change, so nothing would
  // say it again).
  applyCode() {
    const s = this.state, code = s.code.trim();
    if (!code) { this.setState({ applied: '', codeState: '' }); return; }
    if (code === s.applied && s.codeState === 'ok') return;
    this.setState({ applied: code, codeState: '' });
  }

  // One POST /api/orders at a time: a double click would create two PayPal orders. The button stays
  // busy while the browser leaves for PayPal; coming back with the back button (page cache) frees it.
  checkout() {
    const body = this.cartBody();
    // the flag, not the state: setState lands after the click handler, a second click in the same
    // moment would still see paying: false
    if (this.paying || (!body.items.length && !body.bundles.length && !body.pack.length)) return;
    this.paying = true;
    this.setState({ paying: true });
    post('/api/orders', body).then(o => { log.info('Order placed: to PayPal', { order: o.id }); window.location.assign(o.approve_url); })
      .catch(e => { this.paying = false; this.setState({ paying: false }); if (!this.dropOwned(e)) this.fail(e); });
  }

  // Back from PayPal at /thanks?token=<order>: capturing again is harmless (the server makes it idempotent).
  // El carrito se vacía sólo con el cobro que pagó el pedido (paid_now): abrir otra vez una página de gracias
  // vieja (el historial, un marcador) o la de otro en este navegador vaciaba el carrito que tuviera. El código
  // aplicado se queda.
  capture(token) {
    if (!token) { this.go({ page: 'shop' }, { replace: true }); return; }
    post('/api/orders/' + encodeURIComponent(token) + '/capture').then(rc => {
      log.info('Receipt', { order: rc.order_id, paid_now: !!rc.paid_now, links: (rc.downloads || []).length });
      this.keep(rc.downloads);
      const first = (rc.downloads || [])[0];
      // another browser than the one that paid gets no links (they are in My strategies): the
      // tutorial waits until there is a script to install
      this.mineChanged();
      this.setState({ receipt: rc, ...(rc.paid_now ? { cart: [], bundles: [], packIds: [] } : {}), instFor: first ? first.id : '', mine: null,
        instStep: !first || read('edgefolio-install-v1') ? -1 : 0 });
    }).catch(e => {
      this.fail(e);
      // Un cobro que PayPal no ha confirmado (o tiene pendiente) puede estar hecho: se ve la tienda, pero la dirección
      // se queda con su pedido (/thanks?token=…), para que recargar lo vuelva a preguntar, y el aviso pide no pagar
      // otra vez. Hasta el 14-11-2026 volvía a la tienda sin el pedido, con «No se te ha cobrado nada».
      if (e && (e.network || e.key === 'errPayPalCapture' || e.key === 'errPaymentPending')) {
        log.warn('Capture unconfirmed: the address keeps its order', { key: e.key || 'network' });
        this.setState({ page: 'shop', tip: '' });
      } else this.go({ page: 'shop' }, { replace: true });
    });
  }

  toggleCompare(id) {
    this.setState(st => ({ compare: st.compare.includes(id) ? st.compare.filter(x => x !== id) : st.compare.length >= 3 ? st.compare : [...st.compare, id] }));
  }

  // ---- la cuenta (la del núcleo), Mis estrategias, favoritas ------------------------------------

  signedIn() {
    return !!(this.state.me && this.state.me.email);
  }

  // Mis estrategias pide la sesión: sin ella, a su dirección, que manda a entrar y vuelve a ella después
  // (/login?next=/mine), no a la página de la que se venía.
  goMine() {
    if (!this.props.signedIn) { window.location.assign('/mine'); return; }
    this.go({ page: 'mine' });
  }

  signOut() {
    post('/logout').catch(() => null).then(() => window.location.assign('/'));
  }

  // Demostrar que un correo es de la cuenta: se manda un enlace a esa dirección. Lo que falla en la dirección
  // sale bajo el campo (los textos del núcleo), como en la gratis: vacía (el campo se puede vaciar) o mal
  // escrita; el rechazo del servidor a la dirección, también; los demás, en un aviso. Una que la cuenta ya
  // demostró (API #15, emails) no se pide: el servidor contestaría lo de siempre sin mandar nada, y lo dice un
  // aviso (quita el de un fallo de antes, que parecería la respuesta).
  askProof() {
    const s = this.state, email = (s.proofEmail ?? ((s.me && s.me.email) || '')).trim();
    if (this.proofBusy) return;
    const err = !email ? 'errEmailRequired' : !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email) ? 'errEmailInvalid' : '';
    if (err) { this.setState({ proofErr: err }); return; }
    if (((s.mine && s.mine.emails) || []).includes(email.toLowerCase())) { this.setState({ proofErr: '', error: '', notice: 'proofProven' }); return; }
    this.proofBusy = true;
    post('/api/mine/proofs', { email }).then(() => {
      log.info('Email proof requested');   // sin el correo
      this.setState({ proofSent: true, proofExpired: false, proofErr: '', proofOpen: true });
    })
      .catch(e => {
        const d = e.detail || {};
        if (e.status === 400 && d.field === 'email' && e.key && this.state.dict && this.state.dict[e.key]) this.setState({ proofErr: e.key });
        else this.fail(e);
      })
      .then(() => { this.proofBusy = false; });
  }

  // El enlace del correo abre /mine?proof=<token>. Abrirlo sólo enseña de qué correo es (los lectores de
  // correo también abren los enlaces); lo gasta el clic de la persona.
  peekProof(token) {
    post('/api/mine/proofs/peek', { token }).then(r => {
      if (!r.email) {
        log.info('Email proof link no longer valid');
        this.setState({ proofExpired: true, proofOpen: true, proofToken: '', proofAs: '' }); dropParams('proof'); return;
      }
      this.setState({ proofToken: token, proofAs: r.email, proofExpired: false });
    }).catch(e => { if (e.status === 401) toLogin(); else this.fail(e); });
  }

  confirmProof() {
    const token = this.state.proofToken;
    if (!token || this.proofBusy) return;
    this.proofBusy = true;
    post('/api/mine/proofs/confirm', { token }).then(() => {
      log.info('Email proven');
      dropParams('proof');
      this.mineChanged();
      this.setState({ proofToken: '', proofAs: '', proofSent: false, proofExpired: false, mine: null });
    }).catch(e => {
      if (e.status === 400) { this.setState({ proofExpired: true, proofOpen: true, proofToken: '', proofAs: '' }); dropParams('proof'); } else this.fail(e);
    }).then(() => { this.proofBusy = false; });
  }

  // Favourites kept in this browser while signed out move to the account once signed in.
  // Only the ones the server took leave this browser; the others stay for the next sign-in, with one
  // error shown. /api/mine is read once, after the uploads (sync() waits for them).
  // Una que ya no está en el catálogo (404) también se va, sin aviso: no hay nada que guardar (como hace
  // fetchOne con el carrito y Comparar). Antes, si su ficha llegaba después de la subida, salía «No
  // encontramos esa estrategia» y se quedaba en el navegador.
  afterSignIn() {
    const local = readJSON(FAVS_KEY, {}), favs = list(local.favs), alerts = local.alerts || {};
    this.uploading = true;
    Promise.all(favs.map(id => api('/api/favourites/' + encodeURIComponent(id), { method: 'PUT', body: { alerts: alerts[id] || {} } })
      .then(() => null, e => (e.status === 404 ? null : { id, e }))))
      .then(res => {
        const failed = res.filter(Boolean), left = failed.map(x => x.id);
        if (favs.length) log.info("This browser's favourites, to the account", { n: favs.length - left.length, unsaved: left.length });
        if (left.length) {
          const keep = {};
          left.forEach(id => { if (alerts[id]) keep[id] = alerts[id]; });
          writeJSON(FAVS_KEY, { favs: left, alerts: keep });
          this.fail(failed[0].e);
        } else write(FAVS_KEY, null);
        this.uploading = false;
        this.loadMine();
      });
  }

  // Lo que tiene la cuenta acaba de cambiar (un cobro, una gratis pedida con la sesión abierta, un correo demostrado):
  // quien la tenga (mine: null) la pide otra vez, también en silencio, y una respuesta que estaba en camino es de antes
  mineChanged() {
    this.mineEpoch = (this.mineEpoch || 0) + 1;
    this.mineQuietTried = false;
  }

  loadMine(quiet = false) {
    this.mineLoading = true;
    if (quiet) this.mineQuietTried = true;
    const epoch = this.mineEpoch;
    let again = false;
    api('/api/mine').then(m => {
      // pedida antes del cambio (la de entrar, mientras se cobraba): sin lo que se acaba de comprar; se pide otra vez
      if (epoch !== this.mineEpoch) { again = true; return; }
      if (!m) return; // por si un día contesta «null» (un cuerpo cortado ya es un fallo de red: api())
      this.keep(m.items.map(x => x.row));
      this.keep(m.favourites.map(x => x.row));
      const alerts = {};
      m.favourites.forEach(x => { alerts[x.id] = x.alerts || {}; });
      this.setState({ mine: m, favs: m.favourites.map(x => x.id), alerts });
    }).catch(e => {
      if (quiet) return;
      if (e.status === 401) toLogin();
      else this.fail(e);
    }).then(() => { this.mineLoading = false; if (again) this.loadMine(quiet); });
  }

  renew(id) {
    post('/api/mine/renew', { id }).then(entry => {
      log.info('Link renewed', { strategy: id });
      this.setState(st => ({ mine: { ...st.mine, items: st.mine.items.map(x => (x.id === id ? entry : x)) } }));
    }).catch(e => this.fail(e));
  }

  // Una favorita y sus alertas cambian en la página al pulsarlas, y después en la cuenta (API #21 y #22). Si el
  // servidor no lo guarda (la sesión se cerró en otra pestaña: 401), vuelven a como las tiene la cuenta, la
  // favorita a su sitio de la lista, y el aviso dice por qué: antes la campana se quedaba encendida y la
  // favorita fuera, sin guardar. De varios cambios seguidos de la misma decide la respuesta del último; lo que
  // tiene la cuenta (favSaved) es lo de antes del primero, o lo último que aceptó el servidor.
  setFav(id, on, alerts) {
    const s = this.state, saved = this.favSaved, signedIn = this.signedIn();
    if (signedIn && !saved.has(id)) saved.set(id, { on: s.favs.includes(id), alerts: s.alerts[id], at: s.favs.indexOf(id) });
    this.setState(st => ({ favs: st.favs.includes(id) === on ? st.favs : on ? [...st.favs, id] : st.favs.filter(x => x !== id),
      alerts: st.alerts[id] === alerts ? st.alerts : { ...st.alerts, [id]: alerts } }));
    if (!signedIn) return;
    const last = this.ticket('fav:' + id), url = '/api/favourites/' + encodeURIComponent(id);
    (on ? api(url, { method: 'PUT', body: { alerts: alerts || {} } }) : api(url, { method: 'DELETE' })).then(() => {
      log.info(on ? 'Favourite saved to the account' : 'Favourite removed from the account', { strategy: id });
      if (last()) saved.delete(id);
      else if (saved.has(id)) saved.set(id, { ...saved.get(id), on, alerts });
    }, e => {
      const was = last() && saved.get(id);
      log.warn('Favourite not saved to the account', { strategy: id, status: e && e.status, reverted: !!was });
      if (was) {
        saved.delete(id);
        this.setState(st => {
          const rest = st.favs.filter(x => x !== id), at = was.at < 0 ? rest.length : Math.min(was.at, rest.length);
          return { favs: !was.on ? rest : st.favs.includes(id) ? st.favs : [...rest.slice(0, at), id, ...rest.slice(at)],
            alerts: { ...st.alerts, [id]: was.alerts } };
        });
      }
      this.fail(e);
    });
  }

  toggleFav(id) {
    this.setFav(id, !this.state.favs.includes(id), this.state.alerts[id]);
  }

  toggleAlert(id, k) {
    const cur = this.state.alerts[id] || {};
    this.setFav(id, true, { ...cur, [k]: !cur[k] });
  }

  // Every way into the free-download dialog starts with news unticked (GDPR: consent is asked each time).
  // The focus goes in and back with syncModal(): the cursor in its field (not on a touch screen), and back
  // on the button that opened it when it closes.
  openFree(id) {
    this.setState({ freeFor: id, freeSent: false, freeInMine: false, freeNews: false, freeErr: '' });
  }

  closeFree() {
    this.setState({ freeFor: '', freeSent: false, freeInMine: false, freeNews: false, freeErr: '' });
  }

  // What is wrong with the address shows under the field (the core's texts): empty, or not an address.
  // The server checks it again; its refusal of the address goes under the field too, any other one
  // (too many today, not free…) is a toast. While it waits, the button says so (freeBusy: the spinner,
  // aria-busy, like «Pagar»; EF-8, the necio test of 2026-12-22) and a second click sends nothing.
  sendFree() {
    const s = this.state, email = s.freeEmail.trim();
    if (this.freeBusy) return;
    const err = !email ? 'errEmailRequired' : !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email) ? 'errEmailInvalid' : '';
    if (err) { this.setState({ freeErr: err }); return; }
    this.freeBusy = true;
    this.setState({ freeBusy: true });
    // signed in and sent to the account's own address (or one it proved), it is in My strategies at once
    // (mine.links_of, own=): «Hecho» says so with «Ir a Mis estrategias» (EF-5, the necio test of 2026-12-22)
    const me = s.me && s.me.email ? s.me.email.trim().toLowerCase() : '', to = email.toLowerCase();
    const inMine = !!me && (to === me || ((s.mine && s.mine.emails) || []).includes(to));
    post('/api/free', { id: s.freeFor, email, news: s.freeNews })
      .then(() => {
        log.info('Free strategy requested', { strategy: s.freeFor });   // sin el correo
        this.mineChanged(); this.setState({ freeSent: true, freeInMine: inMine, freeErr: '', mine: null });
      })
      .catch(e => {
        const d = e.detail || {};
        if (e.status === 400 && d.field === 'email' && e.key && this.state.dict && this.state.dict[e.key]) this.setState({ freeErr: e.key });
        else this.fail(e);
      })
      .then(() => { this.freeBusy = false; this.setState({ freeBusy: false }); });
  }

  // ---- navigation and preferences --------------------------------------------------------------

  go(patch, { replace = false, scroll = true } = {}) {
    const path = pathOf({ ...this.state, ...patch });
    if (path !== location.pathname || location.search || location.hash) history[replace ? 'replaceState' : 'pushState'](null, '', path);
    this.setState({ ...patch, tip: '' });
    if (scroll) try { window.scrollTo(0, 0); } catch (e) { /* not scrollable */ }
  }

  setMode(mode) {
    write('tuisku-sf-mode', mode);
    // Pro's switch for a buyer's collection has no sign in Lite: it stays on only for whoever the collection is of (EF-28)
    this.setState(st => ({ mode, ...(mode !== 'pro' && st.col && st.col !== (st.me && st.me.collection) ? { col: '' } : {}) }));
    if (this.state.page !== 'shop') this.go({ page: 'shop' });
  }

  // Un desplegable de los filtros de Pro, uno a la vez. Se recuerda su botón: Esc le devuelve el foco.
  toggleSel(k, button) {
    if (button) this.selButton = button;
    this.setState(st => ({ openSel: st.openSel === k ? '' : k, selQ: '' }));
  }

  setPview(pview) {
    write('tuisku-sf-pview5', pview);
    const s = this.state;
    // "Load more" leaves several pages in the list; the table shows one: the last one loaded, so the
    // pager and "a–b of N" point at it. Its rows are already here; the reload keeps them fresh.
    if (pview === 'table' && s.pro.length > PRO_SIZE && s.proPage > s.proFirst) {
      this.setState({ pview, pro: s.pro.slice((s.proPage - s.proFirst) * PRO_SIZE), proFirst: s.proPage });
      this.loadPro(s.proPage, false);
    } else this.setState({ pview });
  }

  // ---- phone bar ---------------------------------------------------------------------------------

  // Pone un elemento justo debajo de lo fijo de arriba: lo que mide la barra del núcleo mientras se queda fija
  // (--zt-sticky-top: 0px en una pantalla baja, de 500 px o menos, donde se suelta) y lo fijo de la tienda debajo
  // (--zt-sticky-h; hoy, nada). Antes medía header.app-topbar, también suelta: en una pantalla baja, el buscador de
  // Pro quedaba el alto de la barra más abajo.
  scrollUnderHeader(el) {
    const css = getComputedStyle(document.documentElement), px = name => parseFloat(css.getPropertyValue(name)) || 0;
    const top = el.getBoundingClientRect().top + window.scrollY - px('--zt-sticky-top') - px('--zt-sticky-h') - 12;
    try { window.scrollTo(0, Math.max(0, top)); } catch (e) { /* not scrollable */ }
  }

  // Runs fn once the shop and its list are on screen (the bar's buttons work from every page, and
  // the list's height moves what comes after it); after 3 s it runs anyway.
  onShop(fn) {
    if (this.state.page !== 'shop') this.go({ page: 'shop' });
    let tries = 0;
    const run = () => {
      const s = this.state, ready = s.page === 'shop' && (s.mode === 'pro' ? s.proLoaded : !!s.lite);
      if ((ready || tries >= 59) && fn()) return;
      if (++tries < 60) setTimeout(run, 50);
    };
    setTimeout(run, 0);
  }

  // Search: the strategy search of the list on screen, Lite's or Pro's (never the discount code). Lite's
  // is in the header: the shop at the top, as in the design; Pro's, just under the bar (it is sticky and
  // tall on a phone: a plain focus() could leave the box behind it).
  focusSearch() {
    this.onShop(() => {
      const input = document.querySelector('input[data-search]');
      if (!input) return false;
      input.focus({ preventScroll: true });
      if (this.state.mode === 'pro') this.scrollUnderHeader(input);
      else try { window.scrollTo(0, 0); } catch (e) { /* not scrollable */ }
      return true;
    });
  }

  // On a phone Lite's tabs do not all fit: the one that is on, always in sight. A reload keeps it (EF-26), and with
  // «Gratis» out of the screen a search for «bitcoin» said there was none (EF-41). Only the row of tabs moves.
  showTab() {
    const on = document.querySelector('#app [role=tablist] [aria-selected=true]'), list = on && on.parentNode;
    if (!list) return;
    const a = on.getBoundingClientRect(), b = list.getBoundingClientRect();
    if (a.right > b.right) list.scrollLeft += a.right - b.right;
    else if (a.left < b.left) list.scrollLeft += a.left - b.left;
  }

  // Enter in Lite's search (the phone keyboard's «Search»): to its answer, just under the bar, unless it is already in
  // the upper half of the screen. On a phone the header, the floating cart and the keyboard leave none of it in sight.
  showResults(input) {
    const results = document.querySelector('[data-ef-results]');
    if (!results) return;
    input.blur();
    if (results.getBoundingClientRect().top > window.innerHeight / 2) this.scrollUnderHeader(results);
  }

  // Cart: Pro's cart strip, just under the bar. In Lite nothing moves: the floating cart is already on
  // screen above the phone bar (from another page, go() opens the shop at the top), as in the design.
  showCart() {
    this.onShop(() => {
      const cart = document.querySelector('[data-sf-cart]');
      if (cart && this.state.mode === 'pro') this.scrollUnderHeader(cart);
      return true;
    });
  }


  // One strategy (or the bundles that held it) just left the cart by its toggle: the core's toast says which, and
  // «Deshacer» puts back only that, not the whole cart of then (EF-7). One toast at a time.
  emptyCart() {
    const { cart, bundles } = this.state;
    if (cart.length + bundles.length) this.setState({ cart: [], bundles: [] }, () => this.leftCart('', { all: { cart, bundles } }));
  }

  leftCart(id, out) {
    const s = this.state, t = translator(s.dict || {}, {}, s.lang), r = this.row(id);
    const name = r ? [r.name, r.ticker].filter(Boolean).join(' · ') : id;
    if (!window.zt || !zt.toast) return;
    if (this.cartToast) this.cartToast.close();
    this.cartToast = zt.toast(out.all ? t('cartEmptied') : t('cartRemoved', { name }), 'info', { action: { label: t('toastUndo') || zt.t('toastUndo'), run: () => {
      this.setState(st => out.all
        ? { cart: [...new Set([...out.all.cart, ...st.cart])], bundles: [...new Set([...out.all.bundles, ...st.bundles])] }
        : out.bundles
        ? { bundles: [...st.bundles, ...out.bundles.filter(b => !st.bundles.includes(b))] }
        : { cart: st.cart.includes(id) ? st.cart : [...st.cart, id] });
      log.info('Cart: removal undone', { strategy: id || 'all' });
    } } });
  }

  // There is no TradingView API to connect to: the bar's chip said «Conectar TradingView» and then «Conectado»,
  // which connected nothing (EF-3, the necio test of 2026-12-22). It opens the 5-step tutorial instead, with
  // the strategy on screen if there is one; the old 'edgefolio-tv' choice is forgotten.
  // The tutorial shows a strategy (its symbol, interval and chart: step 3): on a strategy's page, that one; else what
  // is on screen or any row the page has seen; with none (an empty My strategies, a legal page, Lite before its list
  // arrives), it asks the server for one before opening (EF-3b, 2026-12-24: in Pro, step 3 said «Busca  y elige el
  // intervalo ,», with a blank chart and «Abrir  en TradingView»).
  openInstall() {
    const s = this.state;
    write('edgefolio-tv', null);
    const shown = s.page === 'detail' ? s.detail : (this.instExample() || {}).id;
    if (shown) { this.setState({ instFor: shown, instStep: 0 }); return; }
    if (this.instAsking) return;
    this.instAsking = true;
    api(this.inLang('/api/strategies?sort=hot&size=1')).then(d => {
      const r = (d && d.rows && d.rows[0]) || null;
      if (!r) { log.warn('Install tutorial not opened: the catalogue gave no strategy to show'); return; }
      this.keep([r]);
      this.setState({ instFor: r.id, instStep: 0 });
    }).catch(e => this.fail(e)).then(() => { this.instAsking = false; });
  }

  // The strategy the install tutorial shows: the one it was opened for, the receipt's, the account's, the first of
  // Lite's or Pro's list, or any the page has seen; null if there is none yet.
  instExample() {
    const s = this.state, first = list => (list && list[0]) || null;
    return this.row(s.instFor) || first(s.receipt && s.receipt.downloads) || first(((s.mine && s.mine.items) || []).map(x => x.row))
      || first(s.lite) || first(s.pro) || this.rows.values().next().value || null;
  }

  closeTour() {
    write('edgefolio-tour-v1', '1');
    this.setState({ tourStep: -1 });
  }

  closeInst() {
    write('edgefolio-install-v1', '1');
    this.setState({ instStep: -1 });
  }

  // Tour and tutorial: a tap moves on, a swipe moves either way (flipped in Arabic), keys too.
  // El puntero, capturado: con el ratón, un deslizamiento que acaba fuera de la imagen (desde el logo de
  // TradingView, que está en su borde) también cuenta; el dedo ya lo está solo.
  swDown(e) {
    this.sw = { x: e.clientX, y: e.clientY };
    const area = e.currentTarget;
    if (area && area.setPointerCapture) try { area.setPointerCapture(e.pointerId); } catch (err) { /* sin captura, como antes */ }
  }

  swUp(e, which) {
    const p = this.sw;
    this.sw = null;
    if (!p) return;
    const s = this.state, cur = s[which], max = which === 'instStep' ? 4 : 2;
    if (cur < 0) return;
    const dx = e.clientX - p.x, dy = e.clientY - p.y, rtl = s.dir === 'rtl';
    let d = 0;
    if (Math.abs(dx) < 10 && Math.abs(dy) < 10) d = 1;
    else if (Math.abs(dx) > 40 && Math.abs(dx) > Math.abs(dy)) d = ((dx < 0) !== rtl) ? 1 : -1;
    const n = Math.min(max, Math.max(0, cur + d));
    if (n !== cur) this.setState({ [which]: n });
  }

  onKey(e) {
    const s = this.state, which = s.instStep >= 0 ? 'instStep' : s.tourStep >= 0 ? 'tourStep' : '';
    if (e.key === 'Tab' && this.modal) { keepTab(this.modal.el, e); return; }
    // Esc closes what is open on top, one at a time: compare, the pack picker, the free download, a Pro
    // filter's dropdown (the language menu is the core's, and closes itself)
    if (!which) {
      if (e.key !== 'Escape') return;
      if (s.cmpOpen) this.setState({ cmpOpen: false });
      else if (s.packOpen) this.setState({ packOpen: false });
      else if (s.freeFor) this.closeFree();
      else if (s.openSel) {
        // con el foco dentro del desplegable (su buscador), el foco se caería a <body>: vuelve a su botón
        const button = this.selButton;
        this.setState({ openSel: '', selQ: '' }, () => {
          const a = document.activeElement;
          if (button && button.isConnected && (!a || a === document.body)) button.focus();
        });
      }
      return;
    }
    if (e.key === 'Escape') { if (which === 'instStep') this.closeInst(); else this.closeTour(); return; }
    if (e.key !== 'ArrowRight' && e.key !== 'ArrowLeft') return;
    const max = which === 'instStep' ? 4 : 2, fwd = (e.key === 'ArrowRight') !== (s.dir === 'rtl');
    const n = Math.min(max, Math.max(0, s[which] + (fwd ? 1 : -1)));
    if (n !== s[which]) { e.preventDefault(); this.setState({ [which]: n }); }
  }

  render() {
    const s = this.state;
    // sin textos de relleno: nada se pinta hasta que llega el diccionario
    if (!s.dict) return null;
    return Storefront(renderVals(this));
  }
}
