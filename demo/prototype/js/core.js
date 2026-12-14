/* Smart Road Eyes prototype — dữ liệu, nghiệp vụ, tiện ích giao diện.
   Quy tắc nghiệp vụ lấy từ src/roaddamage (aggregate.py, decision.py, severity.py) và configs/*.yaml. */
(function () {
  'use strict';
  var D = window.SRE_DATA;
  var SRE = window.SRE = {};

  /* ---------------- Tiện ích ---------------- */
  var esc = SRE.esc = function (s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); };
  SRE.ic = function (n, cls) { return '<i class="fa-solid fa-' + n + (cls ? ' ' + cls : '') + '" aria-hidden="true"></i>'; };
  var pad = function (n) { return String(n).padStart(2, '0'); };
  SRE.fmtTime = function (d) { return pad(d.getHours()) + ':' + pad(d.getMinutes()); };
  SRE.fmtClock = function (d) { return pad(d.getHours()) + ':' + pad(d.getMinutes()) + ':' + pad(d.getSeconds()); };
  SRE.fmtDay = function (d) { return pad(d.getDate()) + '/' + pad(d.getMonth() + 1); };
  SRE.fmtDT = function (d) { return SRE.fmtDay(d) + ' ' + SRE.fmtTime(d); };
  SRE.fmtFull = function (d) { return pad(d.getDate()) + '/' + pad(d.getMonth() + 1) + '/' + d.getFullYear() + ' ' + SRE.fmtTime(d); };
  SRE.fmtDec = function (v, n) { return v.toFixed(n == null ? 2 : n).replace('.', ','); };
  SRE.fmtInt = function (v) { return String(Math.round(v)).replace(/\B(?=(\d{3})+(?!\d))/g, '.'); };
  SRE.fmtCoord = function (v) { return v.toFixed(4).replace('.', ','); };
  SRE.fmtDist = function (m) { return m >= 1000 ? SRE.fmtDec(m / 1000, 1) + ' km' : Math.max(0, Math.round(m / 10) * 10) + ' m'; };
  SRE.ago = function (d) {
    var s = (SRE.now() - d) / 1000;
    if (s < 60) return 'vừa xong';
    if (s < 3600) return Math.floor(s / 60) + ' phút trước';
    if (s < 86400) return Math.floor(s / 3600) + ' giờ trước';
    return Math.floor(s / 86400) + ' ngày trước';
  };
  SRE.imgSrc = function (name) { return (window.SRE_IMAGES && window.SRE_IMAGES[name]) || (window.SRE_IMG_BASE || (window.SRE_SERVER ? '../../data/raw/images/' : 'assets/images/')) + name; };
  SRE.store = {
    get: function (k) { try { return localStorage.getItem('sre-proto-' + k); } catch (e) { return null; } },
    set: function (k, v) { try { localStorage.setItem('sre-proto-' + k, v); } catch (e) {} }
  };
  function hav(a, b, c, d) {
    var R = 6371000, p = Math.PI / 180, dl = (c - a) * p, dg = (d - b) * p;
    var x = Math.sin(dl / 2) * Math.sin(dl / 2) + Math.cos(a * p) * Math.cos(c * p) * Math.sin(dg / 2) * Math.sin(dg / 2);
    return 2 * R * Math.asin(Math.sqrt(x));
  }
  SRE.dist = hav;
  function clone(o) { return JSON.parse(JSON.stringify(o)); }

  /* ---------------- Nhãn nghiệp vụ ---------------- */
  SRE.CLS = { pothole: ['road-circle-exclamation', 'Ổ gà'], crack: ['bolt', 'Vết nứt'], manhole: ['circle-dot', 'Nắp cống'] };
  SRE.SEV = { 1: 'Nhẹ', 2: 'Trung bình', 3: 'Nặng' };
  SRE.SEV_CODE = { Nhe: 1, 'Trung binh': 2, Nang: 3 };
  SRE.STATUS = {
    cho_xac_minh: ['hourglass-half', 'Chờ xác minh', false],
    da_xac_minh: ['circle-check', 'Đã xác minh', false],
    da_giao: ['helmet-safety', 'Đã giao việc', true],
    da_sua: ['check-double', 'Đã sửa', false],
    mo_lai: ['rotate-left', 'Mở lại', true]
  };
  SRE.NEXT = { // bước tiếp theo của vòng đời
    cho_xac_minh: [['da_xac_minh', 'Xác minh', 'circle-check']],
    da_xac_minh: [['da_giao', 'Giao việc', 'helmet-safety']],
    da_giao: [['da_sua', 'Đánh dấu đã sửa', 'check-double']],
    da_sua: [['mo_lai', 'Mở lại', 'rotate-left']],
    mo_lai: [['da_giao', 'Giao việc', 'helmet-safety']]
  };

  var ic = SRE.ic;
  SRE.b = {
    sev: function (n) { return n ? '<span class="rd-sev rd-sev--' + n + '"><span class="rd-sev__bars"><i></i><i></i><i></i></span>' + SRE.SEV[n] + '</span>' : '<span class="rd-muted">—</span>'; },
    status: function (s) { var x = SRE.STATUS[s]; return '<span class="rd-badge rd-status--' + s + (x[2] ? ' rd-badge--proposed' : '') + '">' + ic(x[0]) + x[1] + '</span>'; },
    cls: function (c) { return '<span class="rd-cls rd-cls--' + c + '">' + ic(SRE.CLS[c][0]) + SRE.CLS[c][1] + '</span>'; },
    sim: '<span class="rd-sim">' + ic('flask') + 'Dữ liệu mô phỏng</span>',
    conf: function (v) {
      var c = SRE.state.cfg, k = v >= c.accept ? 'accept' : v >= c.review ? 'review' : 'reject';
      var l = { accept: 'Nhận', review: 'Chờ duyệt', reject: 'Loại' }[k];
      return '<div class="rd-conf rd-conf--' + k + '" style="--v:' + v + '"><div class="rd-conf__track"><span class="rd-conf__fill"></span>' +
        '<i class="rd-conf__tick" style="left:' + c.review * 100 + '%"></i><i class="rd-conf__tick" style="left:' + c.accept * 100 + '%"></i></div>' +
        '<span class="rd-conf__val">' + Math.round(v * 100) + '%</span><span class="rd-conf__label">' + l + '</span></div>';
    },
    prio: function (p) {
      if (p == null) return '<span class="rd-muted">—</span>';
      var k = p >= 70 ? ['high', 'Cao'] : p >= 40 ? ['med', 'Trung bình'] : ['low', 'Thấp'];
      return '<span class="rd-prio rd-prio--' + k[0] + '"><span class="rd-prio__score">' + p + '</span>' + k[1] + '</span>';
    },
    id: function (s) { return '<span class="rd-id">' + esc(s) + '</span>'; }
  };

  /* ---------------- Trạng thái ---------------- */
  var DEFAULTS = {
    accept: D.config.accept, review: D.config.review, min_sightings: D.config.min_sightings, radius_m: D.config.radius_m,
    thresholds: D.config.thresholds, weights: D.config.weights,
    sevFactor: { 1: 0.4, 2: 0.7, 3: 1.0 } // đề xuất, chưa triển khai trong mã Python
  };
  SRE.DEFAULTS = DEFAULTS;
  var T0 = Date.now(), NOW0 = new Date('2026-11-12T18:00:00').getTime();
  SRE.now = function () { return new Date(NOW0 + (Date.now() - T0)); };

  var listeners = [];
  SRE.on = function (fn) { listeners.push(fn); return function () { listeners = listeners.filter(function (f) { return f !== fn; }); }; };
  SRE.emit = function (what, info) { listeners.slice().forEach(function (f) { try { f(what, info); } catch (e) { console.error(e); } }); };

  SRE.reset = function () {
    SRE.state = {
      cfg: clone(DEFAULTS),
      reports: clone(D.reports).map(function (r) { r.time = new Date(r.timestamp); return r; }),
      review: {},          // key -> {decision, cls}
      statusOverride: {},  // pid -> status
      history: {},         // pid -> [{t, text}]
      log: [],             // nhật ký C5
      notifications: [{ id: 1, title: 'Hệ thống đang chạy thử nghiệm', body: 'Smart Road Eyes đang thử nghiệm với dữ liệu mô phỏng. Cảnh báo ổ gà chỉ mang tính minh hoạ, hãy luôn quan sát mặt đường.', level: 'info', scope: { all: true }, sender: 'Hệ thống', t: new Date(NOW0 - 3600e3) }],
      newIds: {},          // report_id -> true (vừa đến)
      role: SRE.store.get('role') || 'dieu_phoi',
      user: null,
      live: true
    };
    SRE.derive();
  };
  SRE.addLog = function (text) { SRE.state.log.unshift({ t: SRE.now(), who: SRE.roleName(), text: text }); };
  SRE.roleName = function () { return { quan_tri: 'Quản trị', dieu_phoi: 'Điều phối', nguoi_xem: 'Người xem' }[SRE.state.role]; };
  SRE.can = function (perm) {
    var r = SRE.state.role;
    if (perm === 'view') return true;
    if (perm === 'review' || perm === 'status' || perm === 'notify') return r === 'quan_tri' || r === 'dieu_phoi';
    if (perm === 'config' || perm === 'users' || perm === 'log') return r === 'quan_tri';
    return false;
  };

  /* ---------------- Nghiệp vụ ---------------- */
  function sevOf(cls, ratio, cfg) { var t = cfg.thresholds[cls]; return ratio < t[0] ? 1 : ratio < t[1] ? 2 : 3; }
  function decide(conf, cfg) { return conf >= cfg.accept ? 'accept' : conf >= cfg.review ? 'review' : 'reject'; }
  SRE.decide = decide;

  SRE.derive = function () {
    var S = SRE.state, cfg = S.cfg;
    var dets = [];
    S.reports.forEach(function (r) {
      r.detections.forEach(function (d, i) {
        var key = r.report_id + '#' + i, rv = S.review[key];
        var cls = (rv && rv.cls) || d.class_name;
        var base = decide(d.confidence, cfg);
        // Báo cáo đã được quản lý xác minh/sửa thì phát hiện độ tin cậy trung bình coi như đã duyệt.
        if (base === 'review' && (r.status === 'da_xac_minh' || r.status === 'da_sua')) base = 'accept';
        var decision = rv && rv.decision ? rv.decision : base;
        dets.push({ key: key, report: r, idx: i, cls: cls, conf: d.confidence, bbox: d.bbox, ratio: d.area_ratio,
          sev: sevOf(cls, d.area_ratio, cfg), decision: decision, base: base });
      });
    });
    S.dets = dets;

    // Lần thấy: mỗi (báo cáo, loại) một lần, chỉ tính phát hiện không bị loại.
    var sMap = {};
    dets.forEach(function (d) {
      if (d.decision === 'reject') return;
      var k = d.report.report_id + '|' + d.cls;
      var s = sMap[k] || (sMap[k] = { report: d.report, cls: d.cls, dets: [], accepted: false });
      s.dets.push(d);
      if (d.decision === 'accept') s.accepted = true;
    });
    var sightings = Object.keys(sMap).map(function (k) { return sMap[k]; })
      .sort(function (a, b) { return a.report.time - b.report.time || (a.report.report_id < b.report.report_id ? -1 : 1); });

    // Gộp trong bán kính cfg.radius_m, cùng loại (aggregate.py).
    var clusters = [];
    sightings.forEach(function (s) {
      var best = null, bd = Infinity;
      clusters.forEach(function (c) {
        if (c.cls !== s.cls) return;
        var dd = hav(c.lat, c.lng, s.report.lat, s.report.lng);
        if (dd <= cfg.radius_m && dd < bd) { best = c; bd = dd; }
      });
      if (!best) clusters.push({ cls: s.cls, lat: s.report.lat, lng: s.report.lng, n: 1, sightings: [s] });
      else {
        best.lat = (best.lat * best.n + s.report.lat) / (best.n + 1);
        best.lng = (best.lng * best.n + s.report.lng) / (best.n + 1);
        best.n++; best.sightings.push(s);
      }
    });
    clusters.forEach(function (c, i) {
      c.id = 'P-' + String(i + 1).padStart(4, '0');
      var acc = c.sightings.filter(function (s) { return s.accepted; });
      c.seen = acc.length;
      c.pending = c.sightings.length - acc.length;
      var use = acc.length ? acc : c.sightings;
      c.first = use[0].report.time;
      c.last = use[use.length - 1].report.time;
      c.lastReport = use[use.length - 1].report;
      c.vehicles = {}; use.forEach(function (s) { c.vehicles[s.report.vehicle_id] = 1; });
      c.sev = 0; c.conf = 0;
      use.forEach(function (s) { s.dets.forEach(function (d) { if (d.decision !== 'reject') { c.sev = Math.max(c.sev, d.sev); c.conf = Math.max(c.conf, d.conf); } }); });
      c.status = S.statusOverride[c.id] || c.lastReport.status;
      c.weight = cfg.weights[c.cls] || 0;
      c.isNew = use.some(function (s) { return S.newIds[s.report.report_id]; });
      if (c.weight <= 0) { c.sev = 0; c.prio = null; }
      else if (c.status === 'da_sua') c.prio = null;
      else {
        var seenF = Math.min(1, 0.55 + 0.15 * (Math.max(1, c.seen) - 1));
        c.prio = Math.round(100 * c.weight * cfg.sevFactor[c.sev] * seenF);
      }
      c.alertable = c.weight > 0 && c.status !== 'da_sua' &&
        (c.status === 'da_xac_minh' || c.status === 'da_giao' || c.seen >= cfg.min_sightings);
      c.area = areaOf(c.lat, c.lng);
    });
    S.clusters = clusters.filter(function (c) { return c.seen > 0; });
    S.byId = {}; S.clusters.forEach(function (c) { S.byId[c.id] = c; });
    S.queue = dets.filter(function (d) { return d.decision === 'review'; })
      .sort(function (a, b) { return a.report.time - b.report.time; });
  };

  // Khu vực: gom các báo cáo gốc trong bán kính 1,2 km thành "Khu vực 01..".
  var AREAS = [];
  (function () {
    D.reports.slice().sort(function (a, b) { return a.lat - b.lat || a.lng - b.lng; }).forEach(function (r) {
      var hit = AREAS.find(function (a) { return hav(a.lat, a.lng, r.lat, r.lng) < 1200; });
      if (hit) { hit.lat = (hit.lat * hit.n + r.lat) / (hit.n + 1); hit.lng = (hit.lng * hit.n + r.lng) / (hit.n + 1); hit.n++; }
      else AREAS.push({ lat: r.lat, lng: r.lng, n: 1 });
    });
    AREAS.sort(function (a, b) { return b.lat - a.lat || a.lng - b.lng; });
    AREAS.forEach(function (a, i) { a.name = 'Khu vực ' + String(i + 1).padStart(2, '0'); });
  })();
  // Có ranh giới quận/huyện (districts.js) thì khu vực là tên quận chứa điểm.
  var DIST = window.SRE_DISTRICTS && window.SRE_DISTRICTS.features;
  function inRing(x, y, ring) {
    var ins = false;
    for (var i = 0, j = ring.length - 1; i < ring.length; j = i++) {
      var xi = ring[i][0], yi = ring[i][1], xj = ring[j][0], yj = ring[j][1];
      if ((yi > y) !== (yj > y) && x < (xj - xi) * (y - yi) / (yj - yi) + xi) ins = !ins;
    }
    return ins;
  }
  function inPoly(x, y, poly) { if (!inRing(x, y, poly[0])) return false; for (var k = 1; k < poly.length; k++) if (inRing(x, y, poly[k])) return false; return true; }
  if (DIST) {
    var order = function (n) { var m = /^Quận (\d+)$/.exec(n); return m ? [0, +m[1], n] : n.indexOf('TP ') === 0 ? [2, 0, n] : [1, 0, n]; };
    var kindRank = { quan: 0, tp: 1, huyen: 2 };
    AREAS.length = 0;
    DIST.slice().sort(function (a, b) {
      var A = order(a.properties.name), B = order(b.properties.name), ka = kindRank[a.properties.kind], kb = kindRank[b.properties.kind];
      return ka - kb || A[0] - B[0] || A[1] - B[1] || A[2].localeCompare(B[2], 'vi');
    }).forEach(function (f) { AREAS.push({ name: f.properties.name, lat: f.properties.center[1], lng: f.properties.center[0], f: f }); });
  }
  var areaCache = {};
  function areaOf(lat, lng) {
    var key = lat.toFixed(5) + ',' + lng.toFixed(5);
    if (areaCache[key]) return areaCache[key];
    var name = null;
    if (DIST) DIST.some(function (f) { if (f.geometry.coordinates.some(function (p) { return inPoly(lng, lat, p); })) { name = f.properties.name; return true; } return false; });
    if (!name) {
      var best = AREAS[0], bd = Infinity;
      AREAS.forEach(function (a) { var d = hav(a.lat, a.lng, lat, lng); if (d < bd) { bd = d; best = a; } });
      name = DIST ? 'Gần ' + best.name : best.name;
    }
    return (areaCache[key] = name);
  }
  SRE.AREAS = AREAS;
  SRE.areaOf = areaOf;

  SRE.KPI = function () {
    var S = SRE.state, open = S.clusters.filter(function (c) { return c.weight > 0 && c.status !== 'da_sua'; });
    return {
      open: open.length,
      pending: S.clusters.filter(function (c) { return c.weight > 0 && c.status === 'cho_xac_minh'; }).length,
      heavy: open.filter(function (c) { return c.sev === 3; }).length,
      fixed: S.clusters.filter(function (c) { return c.status === 'da_sua'; }).length,
      queue: S.queue.length,
      alertable: S.clusters.filter(function (c) { return c.alertable; }).length
    };
  };

  /* ---------------- Thao tác ---------------- */
  SRE.setStatus = function (ids, status) {
    var S = SRE.state, label = SRE.STATUS[status][1];
    ids.forEach(function (id) {
      var c = S.byId[id]; if (!c) return;
      var old = c.status;
      S.statusOverride[id] = status;
      (S.history[id] = S.history[id] || []).unshift({ t: SRE.now(), text: SRE.STATUS[old][1] + ' → ' + label + ' · ' + SRE.roleName() });
      SRE.addLog('Đổi trạng thái ' + id + ': ' + SRE.STATUS[old][1] + ' → ' + label);
    });
    SRE.derive(); SRE.emit('data');
  };
  // Hoàn tác đổi trạng thái. prev: [[pid, trạng thái ghi đè trước đó hoặc undefined], ...]
  SRE.restoreStatus = function (prev) {
    var S = SRE.state;
    prev.forEach(function (p) { if (p[1]) S.statusOverride[p[0]] = p[1]; else delete S.statusOverride[p[0]]; (S.history[p[0]] || []).shift(); });
    SRE.addLog('Hoàn tác đổi trạng thái ' + prev.map(function (p) { return p[0]; }).join(', '));
    SRE.derive(); SRE.emit('data');
  };
  SRE.reviewSet = function (keys, decision, cls) {
    var S = SRE.state, prev = keys.map(function (k) { return [k, S.review[k]]; });
    keys.forEach(function (k) {
      var cur = S.review[k] || {};
      S.review[k] = { decision: decision || cur.decision, cls: cls || cur.cls };
    });
    SRE.addLog((decision === 'accept' ? 'Nhận ' : decision === 'reject' ? 'Loại ' : 'Đổi loại ') + keys.length + ' phát hiện trong hàng chờ duyệt' + (cls ? ' thành ' + SRE.CLS[cls][1] : ''));
    SRE.derive(); SRE.emit('data');
    return function undo() {
      prev.forEach(function (p) { if (p[1]) S.review[p[0]] = p[1]; else delete S.review[p[0]]; });
      SRE.addLog('Hoàn tác thao tác duyệt ' + keys.length + ' phát hiện');
      SRE.derive(); SRE.emit('data');
    };
  };
  // Gửi thông báo cho app (C4). n: {title, body, level, scope}
  SRE.sendNotification = function (n) {
    var S = SRE.state;
    S.notifications.unshift({ id: Date.now(), title: n.title, body: n.body, level: n.level, scope: n.scope, sender: SRE.roleName() + ' ' + (S.user ? S.user.name : ''), t: SRE.now() });
    SRE.addLog('Gửi thông báo "' + n.title + '" tới ' + SRE.scopeText(n.scope));
    SRE.emit('data');
    return Promise.resolve();
  };
  SRE.scopeText = function (sc) { return sc.all ? 'toàn TP.HCM' : sc.districts.join(', '); };
  SRE.applyConfig = function (next, changes) {
    SRE.state.cfg = next;
    changes.forEach(function (c) { SRE.addLog('Cấu hình ' + c.label + ': ' + c.old + ' → ' + c.val); });
    SRE.derive(); SRE.emit('data');
  };
  // Ước tính số phát hiện vào hàng chờ với cấu hình thử.
  SRE.estimateQueue = function (cfg) {
    return SRE.state.dets.filter(function (d) {
      if (SRE.state.review[d.key] && SRE.state.review[d.key].decision) return false;
      var b = decide(d.conf, cfg);
      return b === 'review' && d.report.status !== 'da_xac_minh' && d.report.status !== 'da_sua';
    }).length;
  };

  var seq = 0;
  // Báo cáo mới: từ app người dân (sample chọn sẵn) hoặc giả lập xe khác.
  SRE.addReport = function (opt) {
    var S = SRE.state, base = opt.base || S.reports[Math.floor(Math.random() * Math.min(42, S.reports.length))];
    var near = opt.lat == null && Math.random() < 0.7;
    var dLat = near ? (Math.random() - .5) * 0.00012 : (Math.random() - .5) * 0.012;
    var dLng = near ? (Math.random() - .5) * 0.00012 : (Math.random() - .5) * 0.012;
    seq++;
    var r = {
      report_id: 'sim-' + Date.now().toString(36) + '-' + seq,
      vehicle_id: opt.vehicle || 'XE-0' + String(10 + Math.floor(Math.random() * 8)),
      time: SRE.now(), timestamp: SRE.now().toISOString(),
      lat: opt.lat != null ? opt.lat : base.lat + dLat, lng: opt.lng != null ? opt.lng : base.lng + dLng,
      image: base.image, status: 'cho_xac_minh', is_simulated: true, source: opt.source || 'xe',
      detections: base.detections.map(function (d) {
        var c = opt.keepConf ? d.confidence : Math.round((0.3 + Math.random() * 0.65) * 100) / 100;
        return { class_id: d.class_id, class_name: d.class_name, confidence: c, bbox: d.bbox, area_ratio: d.area_ratio, severity: d.severity, score: c };
      })
    };
    S.reports.push(r);
    S.newIds[r.report_id] = true;
    setTimeout(function () { delete S.newIds[r.report_id]; SRE.derive(); SRE.emit('fade'); }, 9000);
    SRE.derive();
    SRE.emit('report', r);
    return r;
  };

  /* ---------------- UI chung ---------------- */
  SRE.toast = function (msg, icon, action, ms) {
    var host = document.querySelector('.pt-toasts');
    if (!host) { host = document.createElement('div'); host.className = 'pt-toasts'; host.setAttribute('aria-live', 'polite'); document.body.appendChild(host); }
    var el = document.createElement('div');
    el.className = 'rd-toast'; el.setAttribute('role', 'status');
    el.innerHTML = ic(icon || 'circle-check') + '<span class="rd-toast__msg">' + esc(msg) + '</span>' + (action ? '<button type="button" class="rd-toast__action">' + esc(action.label) + '</button>' : '');
    host.appendChild(el);
    while (host.children.length > 3) host.removeChild(host.firstChild);
    var timer, close = function () { clearTimeout(timer); el.remove(); };
    var arm = function () { timer = setTimeout(close, ms || (action ? 8000 : 5000)); };
    el.addEventListener('mouseenter', function () { clearTimeout(timer); });
    el.addEventListener('mouseleave', arm);
    if (action) el.querySelector('button').addEventListener('click', function () { action.fn(); close(); });
    arm();
    return close;
  };

  // Hộp thoại: trả về hàm đóng. opts.onOpen(el) để gắn sự kiện.
  SRE.dialog = function (html, opts) {
    opts = opts || {};
    var host = document.createElement('div');
    host.className = 'pt-dialog-host';
    host.innerHTML = '<div class="rd-scrim">' + html + '</div>';
    var prevFocus = document.activeElement;
    document.body.appendChild(host);
    var dlg = host.querySelector('[role="dialog"]');
    function close() { host.remove(); document.removeEventListener('keydown', onKey, true); if (prevFocus && prevFocus.focus) prevFocus.focus(); }
    function onKey(e) {
      if (e.key === 'Escape') { e.stopPropagation(); close(); }
      if (e.key === 'Tab') { // giữ focus trong hộp thoại
        var f = dlg.querySelectorAll('button, input, select, textarea, a[href]');
        if (!f.length) return;
        if (e.shiftKey && document.activeElement === f[0]) { e.preventDefault(); f[f.length - 1].focus(); }
        else if (!e.shiftKey && document.activeElement === f[f.length - 1]) { e.preventDefault(); f[0].focus(); }
      }
    }
    document.addEventListener('keydown', onKey, true);
    host.querySelector('.rd-scrim').addEventListener('click', function (e) { if (e.target === e.currentTarget) close(); });
    host.querySelectorAll('[data-close]').forEach(function (b) { b.addEventListener('click', close); });
    var first = dlg.querySelector('[data-autofocus]') || dlg.querySelector('button');
    if (first) first.focus();
    if (opts.onOpen) opts.onOpen(dlg, close);
    return close;
  };

  // Ảnh có hộp phát hiện. dets: [{bbox, cls, conf, highlight}]
  SRE.detectFigure = function (report, dets, opt) {
    opt = opt || {};
    var boxes = (dets || []).map(function (d) {
      var b = d.bbox, l = (b.x_center - b.width / 2) * 100, t = (b.y_center - b.height / 2) * 100;
      return '<div class="rd-box rd-box--' + d.cls + '" style="left:' + l.toFixed(2) + '%;top:' + t.toFixed(2) + '%;width:' + (b.width * 100).toFixed(2) + '%;height:' + (b.height * 100).toFixed(2) + '%' + (d.dim ? ';opacity:.35' : '') + '">' +
        '<span class="rd-box__tag">' + SRE.CLS[d.cls][1] + ' ' + Math.round(d.conf * 100) + '%</span></div>';
    }).join('');
    var n = (dets || []).length;
    return '<figure class="rd-detect"><img src="' + SRE.imgSrc(report.image) + '" alt="Ảnh từ ' + esc(report.vehicle_id) + ', ' + n + ' phát hiện được khoanh">' + boxes +
      (opt.noSim ? '' : '<span class="rd-detect__corner">' + SRE.b.sim + '</span>') + '</figure>';
  };

  SRE.reset();
})();
