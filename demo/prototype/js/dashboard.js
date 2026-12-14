/* Smart Road Eyes prototype — Dashboard quản lý + CMS (B1–B4, C0–C2, C5). */
(function () {
  'use strict';
  var SRE = window.SRE, ic = SRE.ic, esc = SRE.esc, b = SRE.b;
  var D = SRE.dash = {};

  var NAV = [
    ['Giám sát', [['overview', 'gauge-high', 'Tổng quan', 'view'], ['map', 'map-location-dot', 'Bản đồ', 'view'], ['list', 'list', 'Danh sách ổ gà', 'view'], ['stats', 'chart-column', 'Thống kê', 'view']]],
    ['Quản lý', [['review', 'inbox', 'Hàng chờ duyệt', 'review'], ['notify', 'bullhorn', 'Thông báo', 'notify'], ['config', 'sliders', 'Cấu hình', 'config'],
      ['users', 'users', 'Người dùng', 'users'], ['log', 'clock-rotate-left', 'Nhật ký', 'log']]]
  ];
  var TITLES = { overview: 'Tổng quan', map: 'Bản đồ', list: 'Danh sách ổ gà', review: 'Hàng chờ duyệt', config: 'Cấu hình', log: 'Nhật ký', users: 'Người dùng', notify: 'Thông báo', stats: 'Thống kê' };

  // Bộ lọc dùng chung giữa Bản đồ và Danh sách (giữ khi chuyển trang).
  var F = D.filters = { cls: ['pothole', 'crack'], sev: [], status: [], area: [], minConf: 0, q: '' };
  var L = { sort: 'prio', dir: -1, page: 1, sel: {} };
  var R = { idx: 0, sel: {}, lastUndo: null };
  var cur = null, root = null, maps = [], liveTimer = null, clockTimer = null, unsub = null;

  function can(p) { return SRE.can(p); }
  function filtered() {
    var q = F.q.trim().toLowerCase();
    return SRE.state.clusters.filter(function (c) {
      if (F.cls.length && F.cls.indexOf(c.cls) < 0) return false;
      if (F.sev.length && F.sev.indexOf(String(c.sev)) < 0) return false;
      if (F.status.length && F.status.indexOf(c.status) < 0) return false;
      if (F.area.length && F.area.indexOf(c.area) < 0) return false;
      if (F.minConf && c.conf < F.minConf) return false;
      if (q && (c.id + ' ' + c.area + ' ' + Object.keys(c.vehicles).join(' ') + ' ' + SRE.CLS[c.cls][1]).toLowerCase().indexOf(q) < 0) return false;
      return true;
    });
  }

  /* ---------------- Khung ---------------- */
  D.mount = function (el, page) {
    root = el;
    if (!SRE.state.user) { location.hash = 'login'; return; }
    var allowed = NAV.reduce(function (a, g) { return a.concat(g[1]); }, []).filter(function (n) { return can(n[3]); }).map(function (n) { return n[0]; });
    if (allowed.indexOf(page) < 0) page = 'overview';
    cur = page;
    var nav = NAV.map(function (g) {
      var items = g[1].filter(function (n) { return can(n[3]); });
      if (!items.length) return '';
      return '<div class="rd-nav__group">' + g[0] + '</div>' + items.map(function (n) {
        var count = n[0] === 'review' ? '<span class="rd-nav__count pt-qcount" aria-label="báo cáo chờ duyệt"></span>' : '';
        return '<a class="rd-nav__item" href="#dash-' + n[0] + '" title="' + n[2] + '"' + (n[0] === page ? ' aria-current="page"' : '') + '>' + ic(n[1]) + '<span class="rd-nav__label">' + n[2] + '</span>' + count + '</a>';
      }).join('');
    }).join('');
    var u = SRE.state.user;
    el.innerHTML =
      '<div class="rd-shell pt-dash">' +
      '<nav class="rd-sidebar" aria-label="Điều hướng chính"><div class="rd-brand"><span class="rd-brand__mark">' + ic('road') + '</span><span class="rd-brand__name">Smart Road Eyes</span></div>' + nav +
      '<div class="rd-sidebar__foot"><span class="rd-avatar">' + esc(u.initials) + '</span><div class="rd-sidebar__who" style="flex:1;min-width:0"><strong>' + esc(u.name) + '</strong><div class="rd-muted">' + SRE.roleName() + '</div></div>' +
      (SRE.server ? '<button type="button" class="rd-btn rd-btn--ghost rd-btn--icon rd-btn--sm" data-act="password" aria-label="Đổi mật khẩu" title="Đổi mật khẩu">' + ic('key') + '</button>' : '') +
      '<button type="button" class="rd-btn rd-btn--ghost rd-btn--icon rd-btn--sm" data-act="logout" aria-label="Đăng xuất" title="Đăng xuất">' + ic('arrow-right-from-bracket') + '</button></div></nav>' +
      '<div class="rd-main"><header class="rd-topbar">' +
      '<button type="button" class="rd-btn rd-btn--ghost rd-btn--icon pt-menu-btn" data-act="menu" aria-label="Mở menu">' + ic('bars') + '</button>' +
      '<h1 class="rd-topbar__title">' + TITLES[page] + '</h1><span class="pt-hide-md">' + b.sim + '</span><span class="rd-topbar__spacer"></span>' +
      '<button type="button" class="rd-live pt-live" data-act="live" style="border:0;background:none;cursor:pointer;min-height:44px" title="Bấm để tạm dừng hoặc tiếp tục cập nhật"><span class="rd-live__dot"></span><span class="pt-live-time"></span></button>' +
      '<div class="rd-control pt-topbar-search"><i class="fa-solid fa-magnifying-glass rd-control__icon" aria-hidden="true"></i><input type="search" class="rd-input" id="pt-gsearch" placeholder="Tìm mã ổ gà, mã xe" aria-label="Tìm ổ gà theo mã, xe hoặc khu vực"><span class="rd-control__action" style="right:12px"><span class="rd-kbd">/</span></span></div>' +
      '</header><div class="pt-scroll"><div class="pt-page" id="pt-page"></div></div></div></div>';
    el.querySelector('.rd-shell').addEventListener('click', onClick);
    el.querySelector('.rd-shell').addEventListener('change', onChange);
    el.querySelector('.rd-shell').addEventListener('input', onInput);
    var gs = el.querySelector('#pt-gsearch');
    gs.addEventListener('keydown', function (e) {
      if (e.key === 'Enter') { F.q = gs.value; L.page = 1; if (cur === 'list') renderPage(); else location.hash = 'dash-list'; }
      if (e.key === 'Escape') { gs.value = ''; gs.blur(); }
    });
    renderPage();
    updateLive();
    clearInterval(clockTimer); clockTimer = setInterval(updateLive, 1000);
    clearInterval(liveTimer); liveTimer = setInterval(function () { if (SRE.state.live && !SRE.server) SRE.addReport({}); }, 14000); // có máy chủ: máy chủ tự giả lập, giao diện chỉ hỏi dữ liệu mới
    if (unsub) unsub();
    unsub = SRE.on(onData);
    document.addEventListener('keydown', onKey);
    var op = /[?&]open=(P-\d{4})/.exec(location.search); // mở sẵn ngăn kéo khi trình diễn
    if (op && SRE.state.byId[op[1]] && !D._opened) { D._opened = true; openDrawer(op[1]); }
  };
  D.unmount = function () {
    clearInterval(clockTimer); clearInterval(liveTimer);
    if (unsub) { unsub(); unsub = null; }
    document.removeEventListener('keydown', onKey);
    maps.forEach(function (m) { m.destroy(); }); maps = [];
    closeDrawer();
  };

  function updateLive() {
    if (!root) return;
    var t = SRE.fmtClock(SRE.now());
    root.querySelectorAll('.pt-live, .pt-live-slot').forEach(function (el) {
      el.classList.toggle('rd-live--paused', !SRE.state.live);
      var s = el.querySelector('.pt-live-time');
      if (s) s.textContent = SRE.state.live ? 'Cập nhật lúc ' + t : 'Tạm dừng cập nhật';
    });
    var q = root.querySelector('.pt-qcount');
    if (q) { var n = SRE.state.queue.length; q.textContent = n; q.hidden = !n; q.setAttribute('aria-label', n + ' phát hiện chờ duyệt'); }
  }

  function onData(what, r) {
    if (what === 'report' && r) {
      var c = SRE.state.clusters.find(function (x) { return x.sightings.some(function (s) { return s.report === r; }); });
      var inQueue = SRE.state.queue.some(function (d) { return d.report === r; });
      var where = SRE.areaOf(r.lat, r.lng);
      var msg = (r.source === 'app' ? 'Người dân gửi 1 báo cáo ở ' : 'Có 1 báo cáo mới ở ') + where + (inQueue && !c ? ', đang chờ duyệt.' : '.');
      SRE.toast(msg, 'location-dot', c ? { label: 'Xem', fn: function () { openDrawer(c.id); } } : (inQueue && can('review') ? { label: 'Duyệt', fn: function () { location.hash = 'dash-review'; } } : null));
    }
    if (what === 'theme') return;
    if (cur === 'config' && what !== 'data') { updateLive(); return; } // không xoá bản nháp cấu hình
    if (cur === 'notify') { updateLive(); return; } // không làm mất chữ đang soạn
    if (cur === 'review' && what === 'fade') return;
    renderPage(true);
    updateLive();
    if (drawerId) renderDrawer();
  }

  /* ---------------- Trang ---------------- */
  function renderPage(keep) {
    var page = root.querySelector('#pt-page'); if (!page) return;
    var sc = root.querySelector('.pt-scroll'), top = sc.scrollTop;
    var oldMaps = maps; maps = [];
    var views = oldMaps.map(function (m) { return { layer: m.layer, view: m.getView(), popup: m.popupId, dist: m.showDistricts }; });
    oldMaps.forEach(function (m) { m.destroy(); });
    page.innerHTML = PAGES[cur]();
    if (PAGES[cur + 'After']) PAGES[cur + 'After'](page, keep ? views : null);
    if (keep) sc.scrollTop = top;
    updateLive();
  }

  function kpi(icon, label, value, foot, attention, href) {
    var tag = href ? 'a' : 'div';
    return '<' + tag + ' class="rd-kpi' + (attention ? ' rd-kpi--attention' : '') + (href ? ' rd-card--interactive' : '') + '"' + (href ? ' href="' + href + '" style="color:inherit;text-decoration:none"' : '') + '>' +
      '<div class="rd-kpi__head"><span class="rd-kpi__icon">' + ic(icon) + '</span>' + label + '</div><div class="rd-kpi__value">' + SRE.fmtInt(value) + '</div><div class="rd-kpi__foot">' + foot + '</div></' + tag + '>';
  }

  function mapCard(height, opts) {
    return '<div class="pt-mapslot" data-height="' + height + '" style="height:' + height + '"></div>';
  }
  function mountMaps(page, views, list) {
    page.querySelectorAll('.pt-mapslot').forEach(function (slot, i) {
      var m = new SRE.MapView(slot, { layer: 'heat', onOpen: openDrawer });
      maps.push(m);
      m.clusters = list;
      if (views && views[i]) { m.setLayer(views[i].layer, true); m.popupId = views[i].popup; if (views[i].dist === false) { var db = slot.querySelector('[data-dist]'); if (db) db.click(); } m.setView(views[i].view); }
      else requestAnimationFrame(function () { m.fitAll(list.filter(function (c) { return c.weight > 0; })); });
    });
  }

  function tableRows(list, opts) {
    opts = opts || {};
    return list.map(function (c) {
      var sel = L.sel[c.id];
      return '<tr class="pt-rowclick' + (c.weight <= 0 ? ' rd-row--muted' : '') + '" data-open="' + c.id + '"' + (sel ? ' aria-selected="true"' : '') + ' tabindex="0">' +
        (opts.select ? '<td><input type="checkbox" class="rd-check" data-sel="' + c.id + '" aria-label="Chọn ' + c.id + '"' + (sel ? ' checked' : '') + '></td>' : '') +
        '<td>' + b.id(c.id) + (c.isNew ? ' <span class="rd-badge rd-status--da_xac_minh" style="height:20px;padding:0 6px">Mới</span>' : '') + '</td><td>' + b.cls(c.cls) + '</td><td>' + b.sev(c.sev) + '</td><td>' + b.status(c.status) + '</td>' +
        '<td>' + b.conf(c.conf) + '</td><td class="rd-num">' + c.seen + (c.pending ? ' <span class="rd-muted" title="Lần thấy đang chờ duyệt">+' + c.pending + '</span>' : '') + '</td><td class="rd-num">' + SRE.fmtDT(c.last) + '</td>' +
        '<td>' + esc(c.area) + '</td><td>' + b.prio(c.prio) + '</td></tr>';
    }).join('');
  }
  var COLS = [['id', 'Mã'], ['cls', 'Loại'], ['sev', 'Mức độ'], ['status', 'Trạng thái'], ['conf', 'Độ tin cậy'], ['seen', 'Số lần thấy', 1], ['last', 'Lần cuối', 1], ['area', 'Quận/huyện'], ['prio', 'Ưu tiên']];
  function thead(select, sortable) {
    return '<thead><tr>' + (select ? '<th><input type="checkbox" class="rd-check" data-selall aria-label="Chọn tất cả trên trang"></th>' : '') + COLS.map(function (c) {
      var s = sortable && L.sort === c[0];
      var inner = sortable ? '<button type="button" data-sort="' + c[0] + '">' + c[1] + (s ? ic(L.dir < 0 ? 'arrow-down' : 'arrow-up') : '') + '</button>' : c[1];
      return '<th' + (c[2] ? ' class="rd-num"' : '') + (s ? ' aria-sort="' + (L.dir < 0 ? 'descending' : 'ascending') + '"' : '') + '>' + inner + '</th>';
    }).join('') + '</tr></thead>';
  }

  var FILTERS = {
    cls: ['Loại', function () { return Object.keys(SRE.CLS).map(function (k) { return [k, SRE.CLS[k][1]]; }); }],
    sev: ['Mức độ', function () { return [['3', 'Nặng'], ['2', 'Trung bình'], ['1', 'Nhẹ']]; }],
    status: ['Trạng thái', function () { return Object.keys(SRE.STATUS).map(function (k) { return [k, SRE.STATUS[k][1]]; }); }],
    area: ['Quận/huyện', function () { return SRE.AREAS.map(function (a) { return [a.name, a.name]; }); }]
  };
  function filterBar(count, total) {
    var chips = Object.keys(FILTERS).map(function (k) {
      var on = F[k], name = FILTERS[k][0];
      if (on.length) {
        var labels = FILTERS[k][1]().filter(function (o) { return on.indexOf(o[0]) >= 0; }).map(function (o) { return o[1]; });
        return '<button type="button" class="rd-chip" aria-pressed="true" data-fmenu="' + k + '" aria-haspopup="menu">' + name + ': ' + esc(labels.join(', ')) +
          '<span class="rd-chip__x" data-fclear="' + k + '" role="button" aria-label="Bỏ lọc ' + name.toLowerCase() + '">' + ic('xmark') + '</span></button>';
      }
      return '<button type="button" class="rd-chip" data-fmenu="' + k + '" aria-haspopup="menu">' + ic('plus') + name + '</button>';
    }).join('');
    chips += F.minConf ? '<button type="button" class="rd-chip" aria-pressed="true" data-fmenu="conf">Độ tin cậy ≥ ' + Math.round(F.minConf * 100) + '%<span class="rd-chip__x" data-fclear="conf" role="button" aria-label="Bỏ lọc độ tin cậy">' + ic('xmark') + '</span></button>'
      : '<button type="button" class="rd-chip" data-fmenu="conf" aria-haspopup="menu">' + ic('plus') + 'Độ tin cậy</button>';
    var any = F.cls.join() !== 'pothole,crack' || F.sev.length || F.status.length || F.area.length || F.minConf || F.q;
    return '<div class="rd-filterbar" style="position:relative">' + chips + (any ? '<button type="button" class="rd-link" data-act="fclearall">Xoá bộ lọc</button>' : '') +
      '<span class="rd-filterbar__count" aria-live="polite">' + count + ' / ' + total + ' vị trí</span></div>';
  }

  var PAGES = {};
  PAGES.overview = function () {
    var k = SRE.KPI(), S = SRE.state;
    var recent = S.reports.slice().sort(function (a, b) { return b.time - a.time; }).slice(0, 7).map(function (r) {
      var ds = S.dets.filter(function (d) { return d.report === r; }), top = ds.slice().sort(function (a, b) { return b.conf - a.conf; })[0];
      var dec = ds.some(function (d) { return d.decision === 'review'; }) ? '<span class="rd-badge rd-status--cho_xac_minh">' + ic('inbox') + 'Chờ duyệt</span>' :
        ds.every(function (d) { return d.decision === 'reject'; }) ? '<span class="rd-badge" style="background:var(--surface-2);color:var(--ink-muted)">Đã loại</span>' : '<span class="rd-badge rd-status--da_sua">' + ic('check') + 'Đã nhận</span>';
      return '<div class="pt-feed__item' + (S.newIds[r.report_id] ? ' is-new' : '') + '"><span class="rd-cls rd-cls--' + top.cls + '" aria-hidden="true">' + ic(SRE.CLS[top.cls][0]) + '</span>' +
        '<div style="min-width:0"><b>' + SRE.CLS[top.cls][1] + ' ' + Math.round(top.conf * 100) + '%</b>' + (ds.length > 1 ? ' +' + (ds.length - 1) : '') + ' · ' + esc(SRE.areaOf(r.lat, r.lng)) +
        '<br><time>' + b.id(r.vehicle_id) + ' · ' + SRE.ago(r.time) + '</time></div>' + dec + '</div>';
    }).join('');
    var top = S.clusters.filter(function (c) { return c.prio != null; }).sort(function (a, b) { return b.prio - a.prio; }).slice(0, 6);
    return '<div class="rd-grid-kpi">' +
      kpi('road-circle-exclamation', 'Hư hỏng đang mở', k.open, ic('triangle-exclamation') + '<strong>' + k.alertable + '</strong> đang bật cảnh báo cho người lái', false, '#dash-list') +
      kpi('hourglass-half', 'Chờ xác minh', k.pending, 'Vị trí cần cán bộ xác minh', true, '#dash-list') +
      (can('review') ? kpi('inbox', 'Chờ duyệt', k.queue, 'Phát hiện độ tin cậy ' + SRE.fmtDec(S.cfg.review) + '–' + SRE.fmtDec(S.cfg.accept), true, '#dash-review') : '') +
      kpi('signal', 'Mức Nặng', k.heavy, 'Trong số hư hỏng đang mở') + '</div>' +
      '<div class="pt-cols"><section class="rd-card"><div class="rd-card__head"><h2 class="rd-card__title" style="flex:1">Bản đồ mật độ</h2><a class="rd-btn rd-btn--ghost rd-btn--sm" href="#dash-map">Mở bản đồ ' + ic('arrow-right') + '</a></div>' +
      '<div style="padding:12px">' + mapCard('420px') + '</div></section>' +
      '<section class="rd-card"><div class="rd-card__head"><div style="flex:1"><h2 class="rd-card__title">Hoạt động gần đây</h2><div class="rd-card__sub">Báo cáo mới tự hiện, khoảng 14 giây một báo cáo</div></div></div>' +
      '<div class="rd-card__body pt-feed" style="padding-top:4px;padding-bottom:4px">' + recent + '</div></section></div>' +
      '<section class="rd-card"><div class="rd-card__head"><div style="flex:1"><h2 class="rd-card__title">Cần sửa trước</h2><div class="rd-card__sub">6 vị trí điểm ưu tiên cao nhất. Bấm một dòng để xem lý do.</div></div><a class="rd-btn rd-btn--ghost rd-btn--sm" href="#dash-list">Xem tất cả ' + ic('arrow-right') + '</a></div>' +
      '<div class="rd-table-wrap" style="border:0;border-radius:0 0 14px 14px"><table class="rd-table">' + thead(false, false) + '<tbody>' + tableRows(top) + '</tbody></table></div></section>';
  };
  PAGES.overviewAfter = function (page, views) { mountMaps(page, views, SRE.state.clusters); };
  D.PAGES = PAGES; // màn khác (stats.js) đăng ký thêm vào đây
  D.rerender = function () { renderPage(true); };
  D.openDrawerById = function (id) { openDrawer(id); };

  PAGES.map = function () {
    var list = filtered();
    return '<div class="pt-page-head"><h2 class="rd-visually-hidden">Bản đồ</h2>' + filterBar(list.length, SRE.state.clusters.length) + '</div>' +
      mapCard('calc(100vh - 200px)') + '<p class="rd-muted" style="margin:0;font-size:13px">Kéo để di chuyển, cuộn chuột hoặc dùng + / − để phóng. Bấm điểm để xem tóm tắt, \"Xem chi tiết\" để mở ngăn kéo.</p>';
  };
  PAGES.mapAfter = function (page, views) {
    mountMaps(page, views, filtered());
    if (!views) maps[0].setLayer('cluster');
  };

  PAGES.list = function () {
    var list = filtered(), key = L.sort;
    list.sort(function (a, b) {
      var va = a[key], vb = b[key];
      if (key === 'last') { va = +a.last; vb = +b.last; }
      if (va == null) va = -1; if (vb == null) vb = -1;
      return (va > vb ? 1 : va < vb ? -1 : 0) * L.dir || (a.id > b.id ? 1 : -1);
    });
    var per = 10, pages = Math.max(1, Math.ceil(list.length / per));
    L.page = Math.min(L.page, pages);
    var slice = list.slice((L.page - 1) * per, L.page * per);
    var selIds = Object.keys(L.sel).filter(function (id) { return L.sel[id] && SRE.state.byId[id]; });
    var bulk = selIds.length && can('status') ?
      '<div style="display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:8px;padding:8px 12px;border-bottom:1px solid var(--border);background:var(--brand-soft);color:var(--brand-ink);font-size:13px;font-weight:600">' +
      '<span>Đã chọn ' + selIds.length + ' vị trí</span><span style="display:flex;gap:8px;flex-wrap:wrap">' +
      '<button type="button" class="rd-btn rd-btn--secondary rd-btn--sm" data-bulk="da_xac_minh">' + ic('circle-check') + 'Xác minh</button>' +
      '<button type="button" class="rd-btn rd-btn--secondary rd-btn--sm" data-bulk="da_giao">' + ic('helmet-safety') + 'Giao việc</button>' +
      '<button type="button" class="rd-btn rd-btn--ghost rd-btn--sm" data-act="selnone">Bỏ chọn</button></span></div>' : '';
    var pager = '<nav class="rd-pager" aria-label="Phân trang"><button type="button" class="rd-pager__btn" data-page="' + (L.page - 1) + '" aria-label="Trang trước"' + (L.page <= 1 ? ' disabled' : '') + '>' + ic('chevron-left') + '</button>';
    for (var i = 1; i <= pages; i++) pager += '<button type="button" class="rd-pager__btn" data-page="' + i + '"' + (i === L.page ? ' aria-current="page"' : '') + '>' + i + '</button>';
    pager += '<button type="button" class="rd-pager__btn" data-page="' + (L.page + 1) + '" aria-label="Trang sau"' + (L.page >= pages ? ' disabled' : '') + '>' + ic('chevron-right') + '</button></nav>';
    var body = slice.length ? '<table class="rd-table">' + thead(can('status'), true) + '<tbody>' + tableRows(slice, { select: can('status') }) + '</tbody></table>' :
      '<div class="rd-state" style="border:0;border-radius:0"><span class="rd-state__icon">' + ic('filter') + '</span><p class="rd-state__title">Không có vị trí nào khớp bộ lọc.</p><span>Bỏ bớt điều kiện lọc hoặc đổi từ khoá.</span><button type="button" class="rd-btn rd-btn--secondary rd-btn--sm" data-act="fclearall">Xoá bộ lọc</button></div>';
    return '<div class="pt-page-head"><div class="rd-control" style="width:320px;max-width:100%"><i class="fa-solid fa-magnifying-glass rd-control__icon" aria-hidden="true"></i>' +
      '<input type="search" class="rd-input" id="pt-lsearch" value="' + esc(F.q) + '" placeholder="Tìm mã ổ gà, mã xe, quận" aria-label="Tìm trong danh sách"></div><span style="flex:1"></span>' +
      '<button type="button" class="rd-btn rd-btn--secondary rd-btn--sm" data-act="csv">' + ic('file-export') + 'Xuất CSV</button></div>' +
      filterBar(list.length, SRE.state.clusters.length) +
      '<div class="rd-table-wrap rd-table-wrap--sticky" style="--table-max-h:calc(100vh - 260px)">' + bulk + body +
      '<div class="rd-table__foot"><span>' + (list.length ? ((L.page - 1) * per + 1) + '–' + Math.min(L.page * per, list.length) + ' trong ' + list.length : '0 kết quả') + '</span>' +
      '<span style="display:flex;align-items:center;gap:12px;flex-wrap:wrap">' + b.sim + (pages > 1 ? pager : '') + '</span></div></div>';
  };
  PAGES.listAfter = function (page) {
    var s = page.querySelector('#pt-lsearch'), t;
    s.addEventListener('input', function () { clearTimeout(t); t = setTimeout(function () { F.q = s.value; L.page = 1; renderPage(true); var n = root.querySelector('#pt-lsearch'); n.focus(); n.setSelectionRange(n.value.length, n.value.length); }, 250); });
  };

  /* ---------------- C1 Hàng chờ duyệt ---------------- */
  PAGES.review = function () {
    var Q = SRE.state.queue;
    if (!Q.length) return '<div class="rd-state"><span class="rd-state__icon">' + ic('inbox') + '</span><p class="rd-state__title">Không còn báo cáo nào cần duyệt.</p><span>Báo cáo mới có độ tin cậy từ ' + SRE.fmtDec(SRE.state.cfg.review) + ' đến dưới ' + SRE.fmtDec(SRE.state.cfg.accept) + ' sẽ hiện ở đây.</span><a class="rd-btn rd-btn--secondary rd-btn--sm" href="#dash-overview">Về Tổng quan</a></div>';
    R.idx = Math.max(0, Math.min(R.idx, Q.length - 1));
    var d = Q[R.idx];
    var checked = Object.keys(R.sel).filter(function (k) { return R.sel[k] && Q.some(function (x) { return x.key === k; }); });
    var rows = Q.map(function (x, i) {
      return '<tr class="pt-rowclick" data-ri="' + i + '"' + (i === R.idx ? ' aria-selected="true"' : '') + '>' +
        '<td><input type="checkbox" class="rd-check" data-rsel="' + x.key + '" aria-label="Chọn phát hiện ' + (i + 1) + '"' + (R.sel[x.key] ? ' checked' : '') + '></td>' +
        '<td><img class="pt-thumb" src="' + SRE.imgSrc(x.report.image) + '" alt=""></td><td>' + b.cls(x.cls) + '</td><td style="min-width:180px">' + b.conf(x.conf) + '</td>' +
        '<td>' + b.id(x.report.vehicle_id) + '</td><td class="rd-num">' + SRE.fmtDT(x.report.time) + '</td><td>' + esc(SRE.areaOf(x.report.lat, x.report.lng)) + '</td></tr>';
    }).join('');
    var others = SRE.state.dets.filter(function (o) { return o.report === d.report && o.decision !== 'reject'; })
      .map(function (o) { return { bbox: o.bbox, cls: o.cls, conf: o.conf, dim: o.key !== d.key }; });
    var bulk = checked.length ? '<div style="display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:8px;padding:8px 12px;border-bottom:1px solid var(--border);background:var(--brand-soft);color:var(--brand-ink);font-size:13px;font-weight:600"><span>Đã chọn ' + checked.length + '</span><span style="display:flex;gap:8px">' +
      '<button type="button" class="rd-btn rd-btn--secondary rd-btn--sm" data-rbulk="accept">' + ic('check') + 'Nhận</button><button type="button" class="rd-btn rd-btn--danger rd-btn--sm" data-rbulk="reject">' + ic('xmark') + 'Loại</button></span></div>' : '';
    return '<div class="pt-page-head"><h2>Còn ' + Q.length + ' phát hiện cần duyệt</h2><div class="pt-kbd-hint" aria-label="Phím tắt"><span><span class="rd-kbd">J</span><span class="rd-kbd">K</span> chuyển</span><span><span class="rd-kbd">N</span> Nhận</span><span><span class="rd-kbd">L</span> Loại</span><span><span class="rd-kbd">Ctrl</span>+<span class="rd-kbd">Z</span> Hoàn tác</span></div></div>' +
      '<div class="pt-cols pt-cols--review"><div class="rd-table-wrap rd-table-wrap--sticky" style="--table-max-h:calc(100vh - 220px)">' + bulk + '<table class="rd-table"><thead><tr><th><input type="checkbox" class="rd-check" data-rselall aria-label="Chọn tất cả"></th><th>Ảnh</th><th>Loại</th><th>Độ tin cậy</th><th>Xe</th><th class="rd-num">Thời gian</th><th>Khu vực</th></tr></thead><tbody>' + rows + '</tbody></table>' +
      '<div class="rd-table__foot"><span>Sắp theo thời gian, cũ nhất trước</span>' + b.sim + '</div></div>' +
      '<section class="rd-card pt-review-preview" aria-label="Phát hiện đang xem"><div class="rd-card__head"><div style="flex:1;min-width:0"><h3 class="rd-card__title">Phát hiện ' + (R.idx + 1) + ' / ' + Q.length + '</h3><div class="rd-card__sub">' + b.id(d.report.vehicle_id) + ' · ' + SRE.fmtFull(d.report.time) + '</div></div></div>' +
      '<div class="rd-card__body" style="display:flex;flex-direction:column;gap:14px">' + SRE.detectFigure(d.report, others) +
      '<dl class="rd-dl"><dt>Loại mô hình đoán</dt><dd>' + b.cls(d.cls) + '</dd><dt>Độ tin cậy</dt><dd>' + b.conf(d.conf) + '</dd><dt>Mức độ</dt><dd>' + b.sev(d.sev) + '</dd>' +
      '<dt>Ở đâu</dt><dd>' + b.id(SRE.fmtCoord(d.report.lat) + ', ' + SRE.fmtCoord(d.report.lng)) + ' · ' + esc(SRE.areaOf(d.report.lat, d.report.lng)) + '</dd></dl>' +
      '<div class="rd-field"><label class="rd-label" for="pt-recls">Đổi loại nếu mô hình đoán sai</label><select id="pt-recls" class="rd-input">' +
      Object.keys(SRE.CLS).map(function (k) { return '<option value="' + k + '"' + (k === d.cls ? ' selected' : '') + '>' + SRE.CLS[k][1] + '</option>'; }).join('') + '</select></div></div>' +
      '<div class="rd-card__foot"><button type="button" class="rd-btn rd-btn--danger" data-rdo="reject">' + ic('xmark') + 'Loại</button><button type="button" class="rd-btn rd-btn--primary" data-rdo="accept">' + ic('check') + 'Nhận</button></div></section></div>';
  };

  function reviewDo(keys, decision, cls) {
    if (!keys.length) return;
    var undo = SRE.reviewSet(keys, decision, cls);
    R.lastUndo = undo; R.sel = {};
    var left = SRE.state.queue.length;
    var verb = decision === 'accept' ? 'Đã nhận ' : decision === 'reject' ? 'Đã loại ' : 'Đã đổi loại ';
    SRE.toast(verb + keys.length + ' phát hiện. Còn ' + left + ' phát hiện cần duyệt.', decision === 'reject' ? 'xmark' : 'check', { label: 'Hoàn tác', fn: function () { undo(); R.lastUndo = null; } });
  }

  /* ---------------- C2 Cấu hình ---------------- */
  var draft = null;
  var CFG_FIELDS = [
    ['accept', 'Ngưỡng nhận tự động', 2, 'Phát hiện có độ tin cậy từ mức này trở lên được nhận tự động.'],
    ['review', 'Ngưỡng chờ duyệt', 2, 'Từ mức này đến dưới ngưỡng nhận: vào hàng chờ duyệt. Thấp hơn: loại.'],
    ['min_sightings', 'Số lần thấy tối thiểu để cảnh báo', 0, 'Ổ gà chưa được xác minh cần thấy ít nhất chừng này lần mới cảnh báo người lái.'],
    ['radius_m', 'Bán kính gộp ổ gà chuẩn (m)', 0, 'Các lần thấy cùng loại trong bán kính này gộp thành một vị trí.']
  ];
  function getPath(o, p) { return p.split('.').reduce(function (a, k) { return a[k]; }, o); }
  function setPath(o, p, v) { var ks = p.split('.'), last = ks.pop(); ks.reduce(function (a, k) { return a[k]; }, o)[last] = v; }
  function fmtCfg(v, dec) { return dec ? String(v.toFixed(dec)).replace('.', ',') : String(v); }
  function cfgInput(path, label, dec, help, disabled) {
    var v = getPath(draft, path), old = getPath(SRE.state.cfg, path), changed = v !== old;
    return '<div class="rd-field' + (changed ? ' pt-changed' : '') + '"><label class="rd-label" for="cfg-' + path + '">' + label + '</label>' +
      '<input id="cfg-' + path + '" class="rd-input rd-tnum" data-cfg="' + path + '" data-dec="' + dec + '" inputmode="decimal" value="' + fmtCfg(v, dec) + '"' + (disabled || !can('config') ? ' disabled' : '') + '>' +
      '<span class="rd-help">' + (help ? help + ' ' : '') + 'Mặc định ' + fmtCfg(getPath(SRE.DEFAULTS, path), dec) + (changed ? ' · đang sửa từ ' + fmtCfg(old, dec) : '') + '</span></div>';
  }
  function cfgChanges() {
    var out = [];
    function walk(a, b2, c, p, lab) {
      Object.keys(a).forEach(function (k) {
        var path = p ? p + '.' + k : k;
        if (typeof a[k] === 'object') walk(a[k], b2[k], c[k], path, lab);
        else if (a[k] !== b2[k]) out.push({ path: path, label: lab(path), old: String(b2[k]).replace('.', ','), val: String(a[k]).replace('.', ',') });
      });
    }
    walk(draft, SRE.state.cfg, SRE.DEFAULTS, '', cfgLabel);
    return out;
  }
  function cfgLabel(p) {
    var f = CFG_FIELDS.find(function (x) { return x[0] === p; }); if (f) return f[1];
    var m = p.split('.');
    if (m[0] === 'weights') return 'Trọng số ' + SRE.CLS[m[1]][1];
    if (m[0] === 'thresholds') return 'Ngưỡng ' + (m[2] === '0' ? 'Nhẹ/Trung bình' : 'Trung bình/Nặng') + ' của ' + SRE.CLS[m[1]][1];
    if (m[0] === 'sevFactor') return 'Hệ số mức ' + SRE.SEV[m[1]];
    return p;
  }
  PAGES.config = function () {
    if (!draft) draft = JSON.parse(JSON.stringify(SRE.state.cfg));
    var ch = cfgChanges(), est = SRE.estimateQueue(draft), now = SRE.state.queue.length;
    var ro = can('config') ? '' : '<div class="rd-banner rd-banner--warning">' + ic('lock') + 'Chỉ vai trò Quản trị được sửa cấu hình. Bạn đang xem ở chế độ chỉ đọc.</div>';
    var thr = ['pothole', 'crack', 'manhole'].map(function (c) {
      return '<div><p class="pt-config-sub">' + b.cls(c) + '</p><div class="pt-config-grid" style="grid-template-columns:1fr 1fr;gap:12px">' +
        cfgInput('thresholds.' + c + '.0', 'Nhẹ → Trung bình', 5, '') + cfgInput('thresholds.' + c + '.1', 'Trung bình → Nặng', 5, '') + '</div></div>';
    }).join('');
    return ro + '<div class="pt-page-head"><h2>Cấu hình hệ thống</h2>' + (ch.length ? '<span class="rd-badge rd-status--cho_xac_minh">' + ch.length + ' thay đổi chưa lưu</span>' : '') + '</div>' +
      '<section class="rd-card"><div class="rd-card__head"><div style="flex:1"><h3 class="rd-card__title">Chính sách duyệt báo cáo</h3><div class="rd-card__sub">configs/decision.yaml · áp dụng cho mọi loại</div></div></div>' +
      '<div class="rd-card__body" style="display:flex;flex-direction:column;gap:16px"><div class="pt-config-grid">' + cfgInput('accept', CFG_FIELDS[0][1], 2, CFG_FIELDS[0][3]) + cfgInput('review', CFG_FIELDS[1][1], 2, CFG_FIELDS[1][3]) + '</div>' +
      '<div class="rd-banner rd-banner--warning" aria-live="polite">' + ic('circle-info') + 'Với ngưỡng này, khoảng ' + est + ' phát hiện sẽ vào hàng chờ (hiện tại ' + now + ').</div></div></section>' +
      '<section class="rd-card"><div class="rd-card__head"><h3 class="rd-card__title" style="flex:1">Cảnh báo người lái và gộp vị trí</h3></div><div class="rd-card__body"><div class="pt-config-grid">' +
      cfgInput('min_sightings', CFG_FIELDS[2][1], 0, CFG_FIELDS[2][3]) + cfgInput('radius_m', CFG_FIELDS[3][1], 0, CFG_FIELDS[3][3]) + '</div></div></section>' +
      '<section class="rd-card"><div class="rd-card__head"><div style="flex:1"><h3 class="rd-card__title">Ngưỡng mức độ theo loại</h3><div class="rd-card__sub">Tỉ lệ diện tích khung phát hiện / ảnh · configs/severity.yaml</div></div></div><div class="rd-card__body"><div class="pt-config-grid" style="grid-template-columns:repeat(auto-fit,minmax(260px,1fr))">' + thr + '</div></div></section>' +
      '<section class="rd-card"><div class="rd-card__head"><div style="flex:1"><h3 class="rd-card__title">Điểm ưu tiên sửa chữa</h3><div class="rd-card__sub">Đề xuất: điểm = 100 × trọng số loại × hệ số mức độ × hệ số lần thấy (0,55 + 0,15 mỗi lần thêm, tối đa 1)</div></div></div><div class="rd-card__body"><div class="pt-config-grid">' +
      cfgInput('weights.pothole', 'Trọng số Ổ gà', 1, '') + cfgInput('weights.crack', 'Trọng số Vết nứt', 1, '') + cfgInput('weights.manhole', 'Trọng số Nắp cống', 1, 'Không phải hư hỏng, luôn 0.', true) +
      cfgInput('sevFactor.1', 'Hệ số Nhẹ', 1, '') + cfgInput('sevFactor.2', 'Hệ số Trung bình', 1, '') + cfgInput('sevFactor.3', 'Hệ số Nặng', 1, '') + '</div></div>' +
      (can('config') ? '<div class="rd-card__foot" style="justify-content:space-between;flex-wrap:wrap"><button type="button" class="rd-link" data-act="cfgdefault">Khôi phục mặc định</button><span style="display:flex;gap:8px"><button type="button" class="rd-btn rd-btn--ghost" data-act="cfgcancel"' + (ch.length ? '' : ' disabled') + '>Huỷ</button><button type="button" class="rd-btn rd-btn--primary" data-act="cfgsave"' + (ch.length ? '' : ' disabled') + '>Lưu thay đổi</button></span></div>' : '') + '</section>';
  };
  function cfgSave() {
    var c = draft, err = null;
    if (!(c.review >= 0 && c.review < c.accept && c.accept <= 1)) err = 'Ngưỡng chờ duyệt phải nhỏ hơn ngưỡng nhận, cả hai trong khoảng 0–1.';
    Object.keys(c.thresholds).forEach(function (k) { if (!(c.thresholds[k][0] > 0 && c.thresholds[k][0] < c.thresholds[k][1])) err = 'Ngưỡng Nhẹ/Trung bình của ' + SRE.CLS[k][1] + ' phải nhỏ hơn ngưỡng Trung bình/Nặng.'; });
    if (!(c.min_sightings >= 1 && c.min_sightings % 1 === 0)) err = 'Số lần thấy tối thiểu phải là số nguyên từ 1.';
    if (!(c.radius_m >= 1)) err = 'Bán kính gộp phải từ 1 m.';
    if (err) { SRE.toast(err, 'triangle-exclamation'); return; }
    var ch = cfgChanges();
    var diff = ch.map(function (x) { return '<span>' + esc(x.label) + '</span><span class="rd-diff__old">' + esc(x.old) + '</span>' + ic('arrow-right', 'rd-muted') + '<span class="rd-diff__new">' + esc(x.val) + '</span>'; }).join('');
    SRE.dialog('<div class="rd-dialog" role="dialog" aria-modal="true" aria-labelledby="dlg-t"><span class="rd-dialog__icon">' + ic('triangle-exclamation') + '</span>' +
      '<h2 class="rd-dialog__title" id="dlg-t">Lưu ' + ch.length + ' thay đổi cấu hình?</h2><p style="margin:0;color:var(--ink-muted)">Thay đổi này áp dụng cho toàn hệ thống. Lưu thay đổi?</p>' +
      '<div class="rd-diff">' + diff + '</div><div class="rd-banner rd-banner--warning">' + ic('circle-info') + 'Với cấu hình này, khoảng ' + SRE.estimateQueue(draft) + ' phát hiện sẽ vào hàng chờ (hiện tại ' + SRE.state.queue.length + ').</div>' +
      '<div class="rd-dialog__actions"><button type="button" class="rd-btn rd-btn--ghost" data-close data-autofocus>Huỷ</button><button type="button" class="rd-btn rd-btn--primary" data-ok>Lưu thay đổi</button></div></div>',
      { onOpen: function (dlg, close) { dlg.querySelector('[data-ok]').addEventListener('click', function () { SRE.applyConfig(JSON.parse(JSON.stringify(draft)), ch); draft = null; close(); renderPage(true); SRE.toast('Đã lưu cấu hình. Thay đổi đã ghi vào Nhật ký.', 'circle-check'); }); } });
  }

  PAGES.log = function () {
    var rows = SRE.state.log.map(function (l) { return '<tr><td class="rd-num">' + SRE.fmtFull(l.t).slice(0, 16) + '</td><td>' + esc(l.who) + '</td><td style="white-space:normal">' + esc(l.text) + '</td></tr>'; }).join('');
    return '<div class="rd-table-wrap rd-table-wrap--sticky" style="--table-max-h:calc(100vh - 180px)">' + (rows ? '<table class="rd-table"><thead><tr><th class="rd-num">Khi nào</th><th>Ai</th><th>Làm gì</th></tr></thead><tbody>' + rows + '</tbody></table>' :
      '<div class="rd-state" style="border:0"><span class="rd-state__icon">' + ic('clock-rotate-left') + '</span><p class="rd-state__title">Chưa có thao tác nào trong phiên này.</p><span>Duyệt báo cáo, đổi trạng thái hoặc lưu cấu hình sẽ được ghi ở đây.</span></div>') +
      '<div class="rd-table__foot"><span>' + SRE.state.log.length + ' mục</span>' + b.sim + '</div></div>';
  };
  function placeholder(icon, title) {
    return function () { return '<div class="rd-state"><span class="rd-state__icon">' + ic(icon) + '</span><p class="rd-state__title">' + title + ' là màn hình P1, chưa dựng trong bản prototype này.</p><span>Thiết kế thành phần đã có trong design system; màn hình sẽ được dựng ở vòng sau.</span><a class="rd-btn rd-btn--secondary rd-btn--sm" href="#dash-overview">Về Tổng quan</a></div>'; };
  }
  /* ---------------- C3 Người dùng và vai trò (chỉ khi có máy chủ) ---------------- */
  var usersCache = null, usersErr = null, usersLoading = false;
  function loadUsers() {
    if (usersLoading) return;
    usersLoading = true; usersErr = null;
    SRE.api('GET', '/api/users').then(function (r) { usersCache = r; }, function (e) { usersErr = e.message; })
      .then(function () { usersLoading = false; if (cur === 'users') renderPage(true); });
  }
  PAGES.users = function () {
    if (!SRE.server) return '<div class="rd-state"><span class="rd-state__icon">' + ic('users') + '</span><p class="rd-state__title">Quản lý người dùng cần chạy máy chủ.</p><span>Mở prototype qua <code>python -m server run</code> để tạo, khoá tài khoản và gán vai trò. Bản mở trực tiếp từ tệp chỉ có tài khoản demo.</span></div>';
    if (usersErr) return '<div class="rd-state rd-state--error"><span class="rd-state__icon">' + ic('triangle-exclamation') + '</span><p class="rd-state__title">Không tải được danh sách tài khoản.</p><span>' + esc(usersErr) + '</span><button type="button" class="rd-btn rd-btn--secondary rd-btn--sm" data-act="reloadusers">' + ic('rotate-right') + 'Thử lại</button></div>';
    if (!usersCache) { loadUsers(); return '<div class="rd-state" aria-busy="true"><div class="rd-skel" style="width:60%;height:16px"></div><div class="rd-skel" style="width:40%;height:12px"></div></div>'; }
    var me = SRE.state.user.id;
    var rows = usersCache.users.map(function (u) {
      var st = !u.active ? '<span class="rd-badge rd-status--mo_lai">' + ic('lock') + 'Đã khoá</span>' : u.lockedMinutes ? '<span class="rd-badge rd-status--cho_xac_minh">' + ic('hourglass-half') + 'Khoá tạm ' + u.lockedMinutes + ' phút</span>' : '<span class="rd-badge rd-status--da_sua">' + ic('check') + 'Hoạt động</span>';
      return '<tr><td>' + b.id(u.username) + (u.id === me ? ' <span class="rd-muted">(bạn)</span>' : '') + '</td><td>' + esc(u.name) + '</td><td>' + esc(usersCache.roles[u.role]) + '</td><td>' + st + '</td>' +
        '<td class="rd-num">' + (u.lastLogin ? SRE.fmtFull(new Date(u.lastLogin * 1000)) : '<span class="rd-muted">Chưa đăng nhập</span>') + '</td>' +
        '<td><button type="button" class="rd-btn rd-btn--secondary rd-btn--sm" data-act="edituser" data-uid="' + u.id + '">' + ic('pen') + 'Sửa</button></td></tr>';
    }).join('');
    return '<div class="pt-page-head"><h2>' + usersCache.users.length + ' tài khoản nhân viên</h2><button type="button" class="rd-btn rd-btn--primary" data-act="newuser">' + ic('user-plus') + 'Thêm tài khoản</button></div>' +
      '<p class="rd-muted" style="margin:0;font-size:13px">Quản trị: mọi quyền · Điều phối: duyệt báo cáo, đổi trạng thái, gửi thông báo · Người xem: chỉ xem. Quyền được kiểm tra ở máy chủ; đổi vai trò hoặc khoá tài khoản sẽ đăng xuất người đó ngay.</p>' +
      '<div class="rd-table-wrap"><table class="rd-table"><thead><tr><th>Tên đăng nhập</th><th>Họ tên</th><th>Vai trò</th><th>Trạng thái</th><th class="rd-num">Đăng nhập lần cuối</th><th><span class="rd-visually-hidden">Hành động</span></th></tr></thead><tbody>' + rows + '</tbody></table></div>';
  };
  function randomPassword() {
    var a = 'abcdefghjkmnpqrstuvwxyzABCDEFGHJKLMNPQRSTUVWXYZ23456789', out = '', buf = new Uint32Array(14);
    (window.crypto || window.msCrypto).getRandomValues(buf);
    for (var i = 0; i < buf.length; i++) out += a[buf[i] % a.length];
    return /\d/.test(out) ? out : out.slice(0, 13) + '7';
  }
  function userDialog(uid) {
    var u = uid ? usersCache.users.find(function (x) { return x.id === uid; }) : null;
    var self = u && u.id === SRE.state.user.id;
    var roleOpts = Object.keys(usersCache.roles).map(function (k) { return '<option value="' + k + '"' + (u && u.role === k ? ' selected' : '') + '>' + esc(usersCache.roles[k]) + '</option>'; }).join('');
    var html = '<form class="rd-dialog" role="dialog" aria-modal="true" aria-labelledby="ud-t" novalidate><h2 class="rd-dialog__title" id="ud-t">' + (u ? 'Sửa tài khoản ' + esc(u.username) : 'Thêm tài khoản') + '</h2>' +
      (u ? '' : '<div class="rd-field"><label class="rd-label" for="ud-u">Tên đăng nhập</label><input id="ud-u" class="rd-input" autocomplete="off" placeholder="vd. tran.binh" data-autofocus><span class="rd-help">3–32 ký tự: chữ thường không dấu, số, dấu chấm, gạch dưới, gạch ngang.</span></div>') +
      '<div class="rd-field"><label class="rd-label" for="ud-n">Họ tên</label><input id="ud-n" class="rd-input" value="' + esc(u ? u.name : '') + '"' + (u ? ' data-autofocus' : '') + '></div>' +
      '<div class="rd-field"><label class="rd-label" for="ud-r">Vai trò</label><select id="ud-r" class="rd-input"' + (self ? ' disabled' : '') + '>' + roleOpts + '</select>' + (self ? '<span class="rd-help">Bạn không thể tự đổi vai trò của mình.</span>' : '') + '</div>' +
      (u && !self ? '<label class="rd-switch"><input type="checkbox" role="switch" id="ud-a"' + (u.active ? ' checked' : '') + '>Tài khoản đang hoạt động</label>' : '') +
      (u && u.lockedMinutes ? '<label class="rd-check"><input type="checkbox" id="ud-unlock" checked>Gỡ khoá tạm (đang khoá ' + u.lockedMinutes + ' phút do nhập sai)</label>' : '') +
      '<div class="rd-field"><label class="rd-label" for="ud-p">' + (u ? 'Đặt lại mật khẩu (để trống nếu không đổi)' : 'Mật khẩu ban đầu') + '</label><div class="rd-control"><input id="ud-p" class="rd-input" type="text" autocomplete="new-password" spellcheck="false">' +
      '<button type="button" class="rd-btn rd-btn--ghost rd-btn--sm rd-control__action" id="ud-gen" style="right:4px;width:auto">Tạo ngẫu nhiên</button></div><span class="rd-help">Ít nhất 10 ký tự, có cả chữ và số. Gửi cho người dùng qua kênh riêng và nhắc họ đổi sau khi đăng nhập.</span></div>' +
      '<div class="rd-banner rd-banner--danger" id="ud-err" hidden></div>' +
      '<div class="rd-dialog__actions"><span style="flex:1"></span><button type="button" class="rd-btn rd-btn--ghost" data-close>Huỷ</button><button class="rd-btn rd-btn--primary" id="ud-ok">' + (u ? 'Lưu thay đổi' : 'Tạo tài khoản') + '</button></div></form>';
    SRE.dialog(html, { onOpen: function (dlg, close) {
      dlg.querySelector('#ud-gen').addEventListener('click', function () { dlg.querySelector('#ud-p').value = randomPassword(); });
      dlg.addEventListener('submit', function (e) {
        e.preventDefault();
        var body = { name: dlg.querySelector('#ud-n').value.trim() }, pw = dlg.querySelector('#ud-p').value;
        var r = dlg.querySelector('#ud-r'); if (!r.disabled) body.role = r.value;
        if (!u) { body.username = dlg.querySelector('#ud-u').value.trim(); body.password = pw; }
        else {
          if (pw) body.password = pw;
          var act = dlg.querySelector('#ud-a'); if (act) body.active = act.checked;
          var ul = dlg.querySelector('#ud-unlock'); if (ul && ul.checked) body.unlock = true;
        }
        var ok = dlg.querySelector('#ud-ok'); ok.disabled = true;
        SRE.api(u ? 'PATCH' : 'POST', u ? '/api/users/' + u.id : '/api/users', body).then(function () {
          close(); usersCache = null; renderPage(true);
          SRE.toast(u ? 'Đã lưu tài khoản ' + u.username + '.' : 'Đã tạo tài khoản ' + body.username + '.', 'circle-check');
        }, function (err) { var box = dlg.querySelector('#ud-err'); box.hidden = false; box.innerHTML = ic('triangle-exclamation') + esc(err.message); ok.disabled = false; });
      });
    } });
  }
  function passwordDialog() {
    SRE.dialog('<form class="rd-dialog" role="dialog" aria-modal="true" aria-labelledby="pw-t" novalidate><h2 class="rd-dialog__title" id="pw-t">Đổi mật khẩu</h2>' +
      '<div class="rd-field"><label class="rd-label" for="pw-c">Mật khẩu hiện tại</label><input id="pw-c" type="password" class="rd-input" autocomplete="current-password" data-autofocus></div>' +
      '<div class="rd-field"><label class="rd-label" for="pw-n">Mật khẩu mới</label><input id="pw-n" type="password" class="rd-input" autocomplete="new-password"><span class="rd-help">Ít nhất 10 ký tự, có cả chữ và số. Các phiên đăng nhập khác sẽ bị đăng xuất.</span></div>' +
      '<div class="rd-field"><label class="rd-label" for="pw-r">Nhập lại mật khẩu mới</label><input id="pw-r" type="password" class="rd-input" autocomplete="new-password"></div>' +
      '<div class="rd-banner rd-banner--danger" id="pw-err" hidden></div>' +
      '<div class="rd-dialog__actions"><span style="flex:1"></span><button type="button" class="rd-btn rd-btn--ghost" data-close>Huỷ</button><button class="rd-btn rd-btn--primary" id="pw-ok">Đổi mật khẩu</button></div></form>',
      { onOpen: function (dlg, close) {
        dlg.addEventListener('submit', function (e) {
          e.preventDefault();
          var err = dlg.querySelector('#pw-err'), n = dlg.querySelector('#pw-n').value;
          if (n !== dlg.querySelector('#pw-r').value) { err.hidden = false; err.innerHTML = ic('triangle-exclamation') + 'Hai lần nhập mật khẩu mới không khớp.'; return; }
          SRE.api('POST', '/api/auth/password', { current: dlg.querySelector('#pw-c').value, new: n }).then(function () {
            close(); SRE.toast('Đã đổi mật khẩu. Các phiên đăng nhập khác đã bị đăng xuất.', 'key');
          }, function (x) { err.hidden = false; err.innerHTML = ic('triangle-exclamation') + esc(x.message); });
        });
      } });
  }
  /* ---------------- C4 Thông báo cho app ---------------- */
  SRE.notifHtml = function (n, opt) {
    opt = opt || {};
    return '<article class="pt-notif pt-notif--' + n.level + (opt.unread ? ' is-unread' : '') + '"><span class="pt-notif__icon" aria-hidden="true">' + ic(n.level === 'warning' ? 'triangle-exclamation' : 'bullhorn') + '</span>' +
      '<div style="min-width:0;flex:1"><div class="pt-notif__head"><b>' + esc(n.title || 'Tiêu đề thông báo') + '</b><time>' + (n.t ? SRE.ago(n.t) : 'Bây giờ') + '</time></div>' +
      '<p>' + esc(n.body || 'Nội dung thông báo sẽ hiện ở đây.') + '</p><span class="pt-notif__scope">' + ic('location-dot') + esc(SRE.scopeText(n.scope)) + '</span></div></article>';
  };
  var NF = { title: '', body: '', level: 'info', all: true, districts: [] };
  function nfScope() { return NF.all ? { all: true } : { districts: NF.districts.slice() }; }
  function nfProblem() {
    if (NF.title.trim().length < 4) return 'Tiêu đề cần ít nhất 4 ký tự.';
    if (NF.body.trim().length < 10) return 'Nội dung cần ít nhất 10 ký tự.';
    if (!NF.all && !NF.districts.length) return 'Chọn ít nhất một quận/huyện, hoặc chọn toàn TP.HCM.';
    return null;
  }
  PAGES.notify = function () {
    var open = {};
    SRE.state.clusters.forEach(function (c) { if (c.weight > 0 && c.status !== 'da_sua') open[c.area] = (open[c.area] || 0) + 1; });
    var dist = SRE.AREAS.map(function (a) {
      return '<label class="rd-choice" style="min-height:36px"><input type="checkbox" data-nfd="' + esc(a.name) + '"' + (NF.districts.indexOf(a.name) >= 0 ? ' checked' : '') + '><span>' + esc(a.name) + (open[a.name] ? ' <small style="display:inline">· ' + open[a.name] + ' hư hỏng</small>' : '') + '</span></label>';
    }).join('');
    var hist = SRE.state.notifications.map(function (n) {
      return '<tr><td class="rd-num">' + SRE.fmtFull(n.t) + '</td><td style="white-space:normal;min-width:220px"><b>' + esc(n.title) + '</b><br><span class="rd-muted">' + esc(n.body) + '</span></td>' +
        '<td>' + (n.level === 'warning' ? '<span class="rd-badge rd-status--cho_xac_minh">' + ic('triangle-exclamation') + 'Cảnh báo</span>' : '<span class="rd-badge rd-status--da_xac_minh">' + ic('bullhorn') + 'Thông tin</span>') + '</td>' +
        '<td style="white-space:normal">' + esc(SRE.scopeText(n.scope)) + '</td><td>' + esc(n.sender || '') + '</td></tr>';
    }).join('');
    var prob = nfProblem();
    return '<div class="pt-cols"><section class="rd-card"><div class="rd-card__head"><div style="flex:1"><h2 class="rd-card__title">Soạn thông báo</h2><div class="rd-card__sub">Gửi tới người dùng app Smart Road Eyes, hiện ở mục Thông báo trong app</div></div></div>' +
      '<div class="rd-card__body" style="display:flex;flex-direction:column;gap:16px">' +
      '<div class="rd-field"><label class="rd-label" for="nf-t">Tiêu đề</label><input id="nf-t" class="rd-input" data-nf="title" maxlength="80" value="' + esc(NF.title) + '" placeholder="vd. Đang sửa đường Nguyễn Văn Linh"><span class="rd-help pt-count" data-count="title">' + NF.title.length + ' / 80</span></div>' +
      '<div class="rd-field"><label class="rd-label" for="nf-b">Nội dung</label><textarea id="nf-b" class="rd-input" data-nf="body" maxlength="400" placeholder="Nói rõ ở đâu, khi nào, người dân nên làm gì.">' + esc(NF.body) + '</textarea><span class="rd-help pt-count" data-count="body">' + NF.body.length + ' / 400</span></div>' +
      '<fieldset class="rd-choice-group"><legend>Mức</legend><div class="rd-seg" role="group" aria-label="Mức thông báo"><button type="button" data-nflevel="info" aria-pressed="' + (NF.level === 'info') + '">' + ic('bullhorn') + 'Thông tin</button><button type="button" data-nflevel="warning" aria-pressed="' + (NF.level === 'warning') + '">' + ic('triangle-exclamation') + 'Cảnh báo</button></div></fieldset>' +
      '<fieldset class="rd-choice-group"><legend>Phạm vi nhận</legend>' +
      '<label class="rd-choice"><input type="radio" name="nf-scope" value="all"' + (NF.all ? ' checked' : '') + '>Toàn TP.HCM</label>' +
      '<label class="rd-choice"><input type="radio" name="nf-scope" value="some"' + (NF.all ? '' : ' checked') + '>Chọn quận/huyện' + (NF.all ? '' : ' <span class="rd-muted">(' + NF.districts.length + ' đã chọn)</span>') + '</label>' +
      (NF.all ? '' : '<div class="pt-dist-grid">' + dist + '</div>') + '</fieldset></div>' +
      '<div class="rd-card__foot" style="justify-content:space-between;flex-wrap:wrap"><span class="rd-muted" style="font-size:13px">' + ic('circle-info') + ' Thông báo không thu hồi được sau khi gửi.</span>' +
      '<button type="button" class="rd-btn rd-btn--primary" data-act="nfsend"' + (prob ? ' disabled title="' + esc(prob) + '"' : '') + '>' + ic('paper-plane') + 'Gửi thông báo</button></div></section>' +
      '<section class="rd-card"><div class="rd-card__head"><h2 class="rd-card__title" style="flex:1">Xem trước trên app</h2></div><div class="rd-card__body"><div class="pt-notif-preview" data-theme="dark">' +
      SRE.notifHtml({ title: NF.title, body: NF.body, level: NF.level, scope: nfScope() }) + '</div>' + (prob ? '<p class="rd-help" style="margin:12px 0 0">' + esc(prob) + '</p>' : '') + '</div></section></div>' +
      '<section class="rd-card"><div class="rd-card__head"><div style="flex:1"><h2 class="rd-card__title">Đã gửi</h2><div class="rd-card__sub">' + SRE.state.notifications.length + ' thông báo</div></div></div>' +
      (hist ? '<div class="rd-table-wrap" style="border:0;border-radius:0 0 14px 14px"><table class="rd-table"><thead><tr><th class="rd-num">Khi nào</th><th>Thông báo</th><th>Mức</th><th>Phạm vi</th><th>Người gửi</th></tr></thead><tbody>' + hist + '</tbody></table></div>'
        : '<div class="rd-card__body"><p class="rd-muted" style="margin:0">Chưa gửi thông báo nào.</p></div>') + '</section>';
  };
  function nfRefreshPreview() {
    var pv = root.querySelector('.pt-notif-preview'); if (pv) pv.innerHTML = SRE.notifHtml({ title: NF.title, body: NF.body, level: NF.level, scope: nfScope() });
    ['title', 'body'].forEach(function (k) { var c = root.querySelector('[data-count="' + k + '"]'); if (c) c.textContent = NF[k].length + ' / ' + (k === 'title' ? 80 : 400); });
    var btn = root.querySelector('[data-act="nfsend"]'), prob = nfProblem();
    if (btn) { btn.disabled = !!prob; btn.title = prob || ''; }
  }
  function nfSend() {
    var prob = nfProblem(); if (prob) { SRE.toast(prob, 'triangle-exclamation'); return; }
    var n = { title: NF.title.trim(), body: NF.body.trim(), level: NF.level, scope: nfScope() };
    SRE.dialog('<div class="rd-dialog" role="dialog" aria-modal="true" aria-labelledby="nf-dt"><span class="rd-dialog__icon">' + ic('paper-plane') + '</span>' +
      '<h2 class="rd-dialog__title" id="nf-dt">Gửi thông báo tới người dùng app ở ' + esc(SRE.scopeText(n.scope)) + '?</h2>' +
      '<div class="pt-notif-preview" data-theme="dark">' + SRE.notifHtml(n) + '</div>' +
      '<div class="rd-banner rd-banner--warning">' + ic('circle-info') + 'Thông báo không thu hồi được sau khi gửi.</div>' +
      '<div class="rd-dialog__actions"><span style="flex:1"></span><button type="button" class="rd-btn rd-btn--ghost" data-close data-autofocus>Huỷ</button><button type="button" class="rd-btn rd-btn--primary" data-ok>' + ic('paper-plane') + 'Gửi thông báo</button></div></div>',
      { onOpen: function (dlg, close) {
        dlg.querySelector('[data-ok]').addEventListener('click', function () {
          this.disabled = true;
          SRE.sendNotification(n).then(function () {
            close(); NF = { title: '', body: '', level: 'info', all: true, districts: [] }; renderPage(true);
            SRE.toast('Đã gửi thông báo tới ' + SRE.scopeText(n.scope) + '.', 'paper-plane');
          }, function (e) { close(); SRE.toast(e.message || 'Không gửi được thông báo.', 'triangle-exclamation'); });
        });
      } });
  }

  /* ---------------- B4 Ngăn kéo chi tiết ---------------- */
  var drawerId = null, drawerSight = 0, drawerHost = null;
  function openDrawer(id) {
    drawerId = id; drawerSight = -1;
    if (!drawerHost) {
      drawerHost = document.createElement('div');
      drawerHost.className = 'pt-drawer-host';
      drawerHost.addEventListener('click', function (e) {
        if (e.target === drawerHost) return closeDrawer();
        var t = e.target.closest('[data-dclose],[data-sight],[data-setstatus]');
        if (!t) return;
        if (t.hasAttribute('data-dclose')) closeDrawer();
        else if (t.dataset.sight) { drawerSight = +t.dataset.sight; renderDrawer(); }
        else if (t.dataset.setstatus) changeStatus([drawerId], t.dataset.setstatus);
      });
      drawerHost.addEventListener('change', function (e) { if (e.target.id === 'pt-dstatus' && e.target.value) changeStatus([drawerId], e.target.value); });
      document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && drawerId && !document.querySelector('.pt-dialog-host')) closeDrawer(); });
    }
    D._opener = document.activeElement;
    document.body.appendChild(drawerHost);
    renderDrawer();
    var c = drawerHost.querySelector('[data-dclose]'); if (c) c.focus();
  }
  D.openDrawer = openDrawer;
  function closeDrawer() {
    if (!drawerHost || !drawerHost.parentNode) { drawerId = null; return; }
    drawerHost.remove(); drawerId = null;
    if (D._opener && D._opener.focus && document.contains(D._opener)) D._opener.focus();
  }
  function changeStatus(ids, st) {
    var prev = ids.map(function (id) { return [id, SRE.state.statusOverride[id]]; });
    SRE.setStatus(ids, st);
    SRE.toast((ids.length > 1 ? ids.length + ' vị trí' : ids[0]) + ': ' + SRE.STATUS[st][1] + '.', SRE.STATUS[st][0], {
      label: 'Hoàn tác', fn: function () { SRE.restoreStatus(prev); }
    });
  }
  function renderDrawer() {
    var c = SRE.state.byId[drawerId];
    if (!c) { closeDrawer(); return; }
    var S = SRE.state, cfg = S.cfg;
    var sights = c.sightings.slice().reverse();
    if (drawerSight < 0 || drawerSight >= sights.length) drawerSight = 0;
    var s = sights[drawerSight];
    var dets = S.dets.filter(function (d) { return d.report === s.report && d.decision !== 'reject'; }).map(function (d) { return { bbox: d.bbox, cls: d.cls, conf: d.conf, dim: d.cls !== c.cls }; });
    var why;
    if (c.weight <= 0) why = '<strong>Không tính ưu tiên</strong>Nắp cống không phải hư hỏng: không vào cảnh báo người lái và không có điểm ưu tiên.';
    else if (c.prio == null) why = '<strong>Không tính ưu tiên</strong>Vị trí đã sửa. Nếu hư hỏng quay lại, chọn \"Mở lại\".';
    else {
      var seenF = Math.min(1, 0.55 + 0.15 * (c.seen - 1)), lvl = c.prio >= 70 ? 'Cao' : c.prio >= 40 ? 'Trung bình' : 'Thấp';
      why = '<strong>Ưu tiên ' + c.prio + ' · ' + lvl + '</strong>' + SRE.CLS[c.cls][1] + ' (trọng số ' + SRE.fmtDec(c.weight, 1) + ') · ' + SRE.SEV[c.sev] + ' (×' + SRE.fmtDec(cfg.sevFactor[c.sev], 1) + ') · thấy ' + c.seen + ' lần (×' + SRE.fmtDec(seenF, 2) + ')';
    }
    var alert = c.weight <= 0 ? 'Không áp dụng' : c.alertable ? '<span style="color:var(--success);font-weight:600">' + ic('volume-high') + ' Đang cảnh báo người lái</span>' :
      c.status === 'da_sua' ? 'Tắt vì đã sửa' : 'Chưa bật: cần thấy từ ' + cfg.min_sightings + ' lần hoặc được xác minh';
    var hist = (S.history[c.id] || []).map(function (h) { return '<li><div><time>' + SRE.fmtFull(h.t) + '</time><br>' + esc(h.text) + '</div></li>'; }).join('');
    hist += c.sightings.slice().reverse().map(function (x) { return '<li><div><time>' + SRE.fmtFull(x.report.time) + '</time><br>' + (x.accepted ? 'Thấy' : 'Chờ duyệt') + ' · ' + esc(x.report.vehicle_id) + (x.report.source === 'app' ? ' · người dân gửi' : '') + '</div></li>'; }).join('');
    var actions = can('status') ? (SRE.NEXT[c.status] || []).map(function (n, i) {
      return '<button type="button" class="rd-btn ' + (i ? 'rd-btn--secondary' : 'rd-btn--primary') + '" data-setstatus="' + n[0] + '">' + ic(n[2]) + n[1] + '</button>';
    }).join('') : '';
    var other = can('status') ? '<select id="pt-dstatus" class="rd-input" style="width:auto;min-height:44px" aria-label="Đổi sang trạng thái khác"><option value="">Đổi trạng thái…</option>' +
      Object.keys(SRE.STATUS).filter(function (k) { return k !== c.status; }).map(function (k) { return '<option value="' + k + '">' + SRE.STATUS[k][1] + (SRE.STATUS[k][2] ? ' (đề xuất)' : '') + '</option>'; }).join('') + '</select>' : '<span class="rd-muted" style="font-size:13px">Vai trò Người xem chỉ xem.</span>';
    drawerHost.innerHTML = '<aside class="rd-drawer" role="dialog" aria-modal="true" aria-labelledby="pt-dt">' +
      '<div class="rd-drawer__head"><div style="flex:1;min-width:0;display:flex;flex-direction:column;gap:6px"><h2 class="rd-drawer__title" id="pt-dt"><span class="rd-id" style="font-size:16px">' + c.id + '</span> · ' + SRE.CLS[c.cls][1] + ' ở ' + esc(c.area) + '</h2>' +
      '<div style="display:flex;flex-wrap:wrap;gap:8px">' + b.cls(c.cls) + (c.sev ? b.sev(c.sev) : '') + b.status(c.status) + '</div></div>' +
      '<button type="button" class="rd-btn rd-btn--ghost rd-btn--icon" data-dclose aria-label="Đóng">' + ic('xmark') + '</button></div>' +
      '<div class="rd-drawer__body">' + SRE.detectFigure(s.report, dets) +
      (sights.length > 1 ? '<div class="pt-sightings" role="group" aria-label="Các lần thấy">' + sights.map(function (x, i) { return '<button type="button" data-sight="' + i + '" aria-pressed="' + (i === drawerSight) + '"><img src="' + SRE.imgSrc(x.report.image) + '" alt="Lần thấy ' + SRE.fmtDT(x.report.time) + '"><span>' + SRE.fmtDT(x.report.time) + '</span></button>'; }).join('') + '</div>' : '') +
      '<div class="rd-why">' + why + '</div>' +
      '<dl class="rd-dl"><dt>Ở đâu</dt><dd>' + b.id(SRE.fmtCoord(c.lat) + ', ' + SRE.fmtCoord(c.lng)) + ' · ' + esc(c.area) + '</dd>' +
      '<dt>Số lần thấy</dt><dd class="rd-tnum">' + c.seen + ' lần, từ ' + Object.keys(c.vehicles).length + ' xe' + (c.pending ? ' · ' + c.pending + ' lần chờ duyệt' : '') + '</dd>' +
      '<dt>Lần đầu · lần cuối</dt><dd class="rd-tnum">' + SRE.fmtFull(c.first) + ' · ' + SRE.fmtFull(c.last) + '</dd>' +
      '<dt>Độ tin cậy</dt><dd>' + b.conf(c.conf) + '</dd><dt>Cảnh báo</dt><dd>' + alert + '</dd></dl>' +
      '<div><h3 style="margin:0 0 8px;font:600 14px/20px var(--font-sans)">Lịch sử</h3><ul class="pt-timeline">' + hist + '</ul></div></div>' +
      '<div class="rd-drawer__foot">' + other + '<span style="flex:1"></span>' + actions + '</div></aside>';
  }

  /* ---------------- Sự kiện ---------------- */
  var openMenu = null;
  function closeFilterMenu() { if (openMenu) { openMenu.remove(); openMenu = null; } }
  function showFilterMenu(btn, key) {
    closeFilterMenu();
    var m = document.createElement('div');
    m.className = 'rd-menu'; m.setAttribute('role', 'menu');
    m.style.cssText = 'position:absolute;z-index:20;max-height:320px;overflow:auto';
    if (key === 'conf') {
      m.innerHTML = '<div class="rd-menu__label">Độ tin cậy tối thiểu</div>' + [0, .5, .7, .9].map(function (v) {
        return '<button type="button" class="rd-menu__item" role="menuitemradio" aria-checked="' + (F.minConf === v) + '" data-fval="' + v + '">' + (v ? '≥ ' + Math.round(v * 100) + '%' : 'Tất cả') + '</button>';
      }).join('');
    } else {
      m.innerHTML = '<div class="rd-menu__label">' + FILTERS[key][0] + '</div>' + FILTERS[key][1]().map(function (o) {
        return '<button type="button" class="rd-menu__item" role="menuitemcheckbox" aria-checked="' + (F[key].indexOf(o[0]) >= 0) + '" data-fval="' + esc(o[0]) + '">' + esc(o[1]) + '</button>';
      }).join('');
    }
    var bar = btn.closest('.rd-filterbar');
    bar.appendChild(m);
    m.style.left = btn.offsetLeft + 'px'; m.style.top = (btn.offsetTop + btn.offsetHeight + 6) + 'px';
    m.addEventListener('click', function (e) {
      var it = e.target.closest('[data-fval]'); if (!it) return;
      if (key === 'conf') F.minConf = +it.dataset.fval;
      else { var i = F[key].indexOf(it.dataset.fval); if (i >= 0) F[key].splice(i, 1); else F[key].push(it.dataset.fval); }
      L.page = 1;
      renderPage(true);
      var nb = root.querySelector('[data-fmenu="' + key + '"]'); if (nb && key !== 'conf') showFilterMenu(nb, key);
    });
    openMenu = m;
    var first = m.querySelector('.rd-menu__item'); if (first) first.focus();
  }
  document.addEventListener('click', function (e) { if (openMenu && !e.target.closest('.rd-menu') && !e.target.closest('[data-fmenu]')) closeFilterMenu(); });

  function onClick(e) {
    var t = e.target;
    var fc = t.closest('[data-fclear]');
    if (fc) { e.stopPropagation(); var k = fc.dataset.fclear; if (k === 'conf') F.minConf = 0; else F[k] = k === 'cls' ? [] : []; L.page = 1; closeFilterMenu(); renderPage(true); return; }
    var fm = t.closest('[data-fmenu]'); if (fm) { if (openMenu) closeFilterMenu(); else showFilterMenu(fm, fm.dataset.fmenu); return; }
    var a = t.closest('[data-act]');
    if (a) {
      var act = a.dataset.act;
      if (act === 'logout') { if (SRE.server) SRE.logout().then(function () { location.hash = 'login'; }); else { SRE.state.user = null; SRE.addLog('Đăng xuất'); location.hash = 'login'; } }
      else if (act === 'password') passwordDialog();
      else if (act === 'newuser') userDialog(null);
      else if (act === 'edituser') userDialog(+a.dataset.uid);
      else if (act === 'menu') root.querySelector('.rd-sidebar').classList.toggle('is-open');
      else if (act === 'live') { SRE.state.live = !SRE.state.live; updateLive(); SRE.toast(SRE.state.live ? 'Tiếp tục cập nhật tự động.' : 'Đã tạm dừng cập nhật tự động.', SRE.state.live ? 'play' : 'pause'); }
      else if (act === 'fclearall') { F.cls = ['pothole', 'crack']; F.sev = []; F.status = []; F.area = []; F.minConf = 0; F.q = ''; L.page = 1; renderPage(true); }
      else if (act === 'selnone') { L.sel = {}; renderPage(true); }
      else if (act === 'csv') exportCsv();
      else if (act === 'cfgdefault') { draft = JSON.parse(JSON.stringify(SRE.DEFAULTS)); renderPage(true); SRE.toast('Đã điền lại giá trị mặc định. Bấm Lưu thay đổi để áp dụng.', 'rotate-left'); }
      else if (act === 'cfgcancel') { draft = null; renderPage(true); }
      else if (act === 'cfgsave') cfgSave();
      else if (act === 'reloadusers') { usersErr = null; usersCache = null; renderPage(true); }
      else if (act === 'nfsend') nfSend();
      return;
    }
    var lv = t.closest('[data-nflevel]'); if (lv) { NF.level = lv.dataset.nflevel; root.querySelectorAll('[data-nflevel]').forEach(function (b2) { b2.setAttribute('aria-pressed', String(b2 === lv)); }); nfRefreshPreview(); return; }
    var srt = t.closest('[data-sort]'); if (srt) { var k2 = srt.dataset.sort; if (L.sort === k2) L.dir = -L.dir; else { L.sort = k2; L.dir = (k2 === 'id' || k2 === 'area' || k2 === 'cls') ? 1 : -1; } renderPage(true); return; }
    var pg = t.closest('[data-page]'); if (pg) { L.page = +pg.dataset.page; renderPage(); return; }
    var bk = t.closest('[data-bulk]'); if (bk) { var ids = Object.keys(L.sel).filter(function (id) { return L.sel[id] && SRE.state.byId[id]; }); L.sel = {}; changeStatus(ids, bk.dataset.bulk); return; }
    var rb = t.closest('[data-rbulk]'); if (rb) { reviewDo(Object.keys(R.sel).filter(function (k) { return R.sel[k]; }), rb.dataset.rbulk); return; }
    var rdo = t.closest('[data-rdo]'); if (rdo) { var d = SRE.state.queue[R.idx]; var sel = root.querySelector('#pt-recls'); reviewDo([d.key], rdo.dataset.rdo, sel && sel.value !== d.cls ? sel.value : null); return; }
    if (t.matches('input[type=checkbox]')) return;
    var ri = t.closest('[data-ri]'); if (ri) { R.idx = +ri.dataset.ri; renderPage(true); return; }
    var op = t.closest('[data-open]'); if (op && !t.closest('.pt-map')) { openDrawer(op.dataset.open); return; }
    if (t.closest('.rd-nav__item')) root.querySelector('.rd-sidebar').classList.remove('is-open');
  }
  function onChange(e) {
    var t = e.target;
    if (t.dataset.sel) { L.sel[t.dataset.sel] = t.checked; renderPage(true); }
    else if (t.hasAttribute('data-selall')) { root.querySelectorAll('[data-sel]').forEach(function (c) { L.sel[c.dataset.sel] = t.checked; }); renderPage(true); }
    else if (t.dataset.rsel) { R.sel[t.dataset.rsel] = t.checked; renderPage(true); }
    else if (t.hasAttribute('data-rselall')) { SRE.state.queue.forEach(function (d) { R.sel[d.key] = t.checked; }); renderPage(true); }
    else if (t.name === 'nf-scope') { NF.all = t.value === 'all'; renderPage(true); }
    else if (t.dataset.nfd) { var i = NF.districts.indexOf(t.dataset.nfd); if (t.checked && i < 0) NF.districts.push(t.dataset.nfd); if (!t.checked && i >= 0) NF.districts.splice(i, 1); renderPage(true); }
    else if (t.dataset.cfg) {
      var v = parseFloat(String(t.value).replace(',', '.'));
      if (!isNaN(v)) { setPath(draft, t.dataset.cfg, v); renderPage(true); var n = root.querySelector('[data-cfg="' + t.dataset.cfg + '"]'); if (n) n.focus(); }
      else { t.value = fmtCfg(getPath(draft, t.dataset.cfg), +t.dataset.dec); SRE.toast('Giá trị phải là số. Dùng dấu phẩy cho phần thập phân, ví dụ 0,50.', 'triangle-exclamation'); }
    }
  }
  function onInput(e) { var t = e.target; if (t.dataset && t.dataset.nf) { NF[t.dataset.nf] = t.value; nfRefreshPreview(); } }
  function onKey(e) {
    if (document.querySelector('.pt-dialog-host')) return;
    var tag = (e.target.tagName || '').toLowerCase(), typing = tag === 'input' || tag === 'textarea' || tag === 'select';
    if (e.key === '/' && !typing) { var g = root && root.querySelector('#pt-gsearch'); if (g && g.offsetParent) { e.preventDefault(); g.focus(); } return; }
    if (e.key === 'Enter' && !typing && e.target.dataset && e.target.dataset.open) { openDrawer(e.target.dataset.open); return; }
    if (cur !== 'review' || typing || drawerId) return;
    var Q = SRE.state.queue; if (!Q.length && !(e.ctrlKey && e.key === 'z')) return;
    if (e.key === 'j' || e.key === 'J') { R.idx = Math.min(Q.length - 1, R.idx + 1); renderPage(true); }
    else if (e.key === 'k' || e.key === 'K') { R.idx = Math.max(0, R.idx - 1); renderPage(true); }
    else if (e.key === 'n' || e.key === 'N') reviewDo([Q[R.idx].key], 'accept');
    else if (e.key === 'l' || e.key === 'L') reviewDo([Q[R.idx].key], 'reject');
    else if ((e.ctrlKey || e.metaKey) && (e.key === 'z' || e.key === 'Z') && R.lastUndo) { R.lastUndo(); R.lastUndo = null; SRE.toast('Đã hoàn tác.', 'rotate-left'); }
    else return;
    e.preventDefault();
  }
  function exportCsv() {
    var rows = [['ma', 'loai', 'muc_do', 'trang_thai', 'do_tin_cay', 'so_lan_thay', 'lan_cuoi', 'khu_vuc', 'uu_tien', 'lat', 'lng']];
    filtered().forEach(function (c) { rows.push([c.id, c.cls, c.sev || '', c.status, c.conf, c.seen, c.last.toISOString(), c.area, c.prio == null ? '' : c.prio, c.lat.toFixed(6), c.lng.toFixed(6)]); });
    var csv = rows.map(function (r) { return r.join(','); }).join('\n');
    if (window.self !== window.top) { // trang nhúng (ví dụ artifact) không được phép tải tệp
      SRE.toast('Trang đang mở trong khung nhúng nên không tải được tệp. Mở prototype từ thư mục dự án để xuất CSV.', 'circle-info');
      return;
    }
    try {
      var a = document.createElement('a');
      a.href = URL.createObjectURL(new Blob(['﻿' + csv], { type: 'text/csv;charset=utf-8' }));
      a.download = 'o_ga_dang_loc.csv'; document.body.appendChild(a); a.click(); a.remove();
      SRE.toast('Đã xuất ' + (rows.length - 1) + ' vị trí đang lọc ra CSV.', 'file-export');
    } catch (err) { SRE.toast('Trình duyệt chặn tải tệp ở chế độ này.', 'triangle-exclamation'); }
  }
})();
