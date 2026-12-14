/* Smart Road Eyes prototype — kết nối máy chủ (python -m server run).
   Chỉ bật khi trang được máy chủ phục vụ (data.js của máy chủ đặt window.SRE_SERVER = true).
   Mở index.html trực tiếp từ tệp thì tệp này không làm gì: giao diện chạy chế độ demo như trước.
   Quyền luôn kiểm tra ở máy chủ; giao diện cập nhật ngay (lạc quan) rồi đồng bộ lại, lỗi thì hoàn về dữ liệu máy chủ. */
(function () {
  'use strict';
  var SRE = window.SRE;
  SRE.server = !!window.SRE_SERVER;
  if (!SRE.server) return;

  var S = function () { return SRE.state; };
  SRE.now = function () { return new Date(); };
  SRE.addLog = function () {}; // máy chủ ghi nhật ký

  function ApiError(status, message) { this.status = status; this.message = message; }
  SRE.api = function (method, path, body) {
    return fetch(path, {
      method: method, credentials: 'same-origin', cache: 'no-store',
      headers: Object.assign({ 'X-SRE-Request': '1' }, body ? { 'Content-Type': 'application/json' } : {}),
      body: body ? JSON.stringify(body) : undefined
    }).then(function (r) {
      return r.text().then(function (t) {
        var j = null; try { j = t ? JSON.parse(t) : null; } catch (e) {}
        if (!r.ok) {
          var err = new ApiError(r.status, (j && j.error) || 'Máy chủ trả lỗi ' + r.status + '.');
          if (r.status === 401 && S().user && path !== '/api/auth/login') sessionLost();
          throw err;
        }
        return j;
      });
    }, function () { throw new ApiError(0, 'Không kết nối được máy chủ. Kiểm tra máy chủ còn chạy không.'); });
  };

  function sessionLost() {
    S().user = null;
    SRE.toast('Phiên đăng nhập đã hết hạn hoặc bị huỷ. Đăng nhập lại để tiếp tục.', 'lock');
    if (/^#dash/.test(location.hash)) location.hash = 'login';
  }
  function fail(err) {
    SRE.toast(err.status === 403 ? 'Máy chủ từ chối: ' + err.message : err.message, 'triangle-exclamation');
    SRE.sync(true);
  }

  /* ---------- Nạp dữ liệu ---------- */
  var rev = -1, known = null;
  function apply(st) {
    var s = S();
    rev = st.rev;
    var fresh = [];
    s.reports = st.reports.map(function (r) {
      r.time = new Date(r.timestamp);
      if (known && !known[r.report_id]) { fresh.push(r); s.newIds[r.report_id] = true; }
      return r;
    });
    known = {}; s.reports.forEach(function (r) { known[r.report_id] = 1; });
    s.review = {};
    Object.keys(st.review || {}).forEach(function (k) { var v = st.review[k]; s.review[k] = { decision: v.decision || undefined, cls: v.cls || undefined }; });
    s.statusOverride = st.status || {};
    s.history = {};
    Object.keys(st.history || {}).forEach(function (pid) { s.history[pid] = st.history[pid].map(function (h) { return { t: new Date(h.t * 1000), text: h.text }; }); });
    s.cfg = st.cfg;
    s.notifications = (st.notifications || []).map(function (n) { n.t = new Date(n.t * 1000); return n; });
    if (st.samples) s.samples = st.samples;
    SRE.derive();
    fresh.forEach(function (r) {
      setTimeout(function () { delete s.newIds[r.report_id]; SRE.derive(); SRE.emit('fade'); }, 9000);
      SRE.emit('report', r);
    });
    SRE.emit('data');
  }
  var syncing = null;
  SRE.sync = function (force) {
    if (syncing && !force) return syncing;
    var staff = !!S().user;
    var url = (staff ? '/api/state' : '/api/public/state') + (force || rev < 0 ? '' : '?since=' + rev);
    syncing = SRE.api('GET', url).then(function (st) {
      if (!st.unchanged) apply(st);
      if (staff && SRE.can('log')) return SRE.api('GET', '/api/log').then(function (l) { S().log = l.log.map(function (e) { return { t: new Date(e.t * 1000), who: e.who, text: e.text }; }); });
    }).catch(function (e) { if (e.status !== 401) console.warn(e.message); }).then(function () { syncing = null; });
    return syncing;
  };
  setInterval(function () { if (S().live && document.visibilityState !== 'hidden') SRE.sync(false); }, 4000);

  /* ---------- Đăng nhập ---------- */
  function setUser(u) {
    var s = S();
    s.user = { id: u.id, username: u.username, name: u.name, initials: u.name.split(/\s+/).map(function (w) { return w[0]; }).slice(-2).join('').toUpperCase() };
    s.role = u.role;
  }
  SRE.boot = function () {
    return SRE.api('GET', '/api/auth/me').then(function (r) { if (r.user) setUser(r.user); }, function () {})
      .then(function () { known = null; return SRE.sync(true); });
  };
  SRE.login = function (username, password) {
    return SRE.api('POST', '/api/auth/login', { username: username, password: password }).then(function (r) {
      setUser(r.user); known = null; rev = -1;
      return SRE.sync(true);
    });
  };
  SRE.logout = function () {
    return SRE.api('POST', '/api/auth/logout').catch(function () {}).then(function () {
      S().user = null; S().role = 'nguoi_xem'; S().log = []; known = null; rev = -1;
      return SRE.sync(true);
    });
  };

  /* ---------- Thao tác: cập nhật ngay, gửi máy chủ, lỗi thì đồng bộ lại ---------- */
  var localSetStatus = SRE.setStatus, localRestore = SRE.restoreStatus, localReview = SRE.reviewSet, localConfig = SRE.applyConfig;
  SRE.setStatus = function (ids, status) {
    var items = ids.filter(function (id) { return S().byId[id]; }).map(function (id) { return { pid: id, status: status, prev: S().byId[id].status }; });
    localSetStatus(ids, status);
    SRE.api('POST', '/api/status', { items: items }).then(function () { SRE.sync(true); }, fail);
  };
  SRE.restoreStatus = function (prev) {
    localRestore(prev);
    SRE.api('POST', '/api/status', { items: prev.map(function (p) { return { pid: p[0], status: p[1] || null }; }) }).then(function () { SRE.sync(true); }, fail);
  };
  SRE.reviewSet = function (keys, decision, cls) {
    var before = keys.map(function (k) { return [k, S().review[k]]; });
    var undoLocal = localReview(keys, decision, cls);
    var items = keys.map(function (k) { var v = S().review[k] || {}; return { key: k, decision: v.decision || null, cls: v.cls || null }; });
    SRE.api('POST', '/api/review', { items: items }).then(function () { SRE.sync(true); }, fail);
    return function undo() {
      undoLocal();
      SRE.api('POST', '/api/review', { items: before.map(function (p) { return { key: p[0], decision: (p[1] && p[1].decision) || null, cls: (p[1] && p[1].cls) || null }; }) })
        .then(function () { SRE.sync(true); }, fail);
    };
  };
  SRE.applyConfig = function (next, changes) {
    localConfig(next, changes);
    SRE.api('PUT', '/api/config', { cfg: next }).then(function () { SRE.sync(true); }, fail);
  };
  SRE.sendNotification = function (n) {
    return SRE.api('POST', '/api/notifications', n).then(function () { return SRE.sync(true); });
  };
  // Báo cáo từ app người dân: máy chủ tạo báo cáo; giả lập xe khác do máy chủ chạy.
  SRE.addReport = function (opt) {
    if (!opt || !opt.base) return null;
    var device = (opt.vehicle || '').replace(/^Ẩn danh\s*/, '');
    SRE.api('POST', '/api/reports', { base: opt.base.report_id, lat: opt.lat, lng: opt.lng, device: device })
      .then(function () { SRE.sync(true); }, function (e) { SRE.toast(e.message, 'triangle-exclamation'); });
    return { report_id: 'pending' };
  };
  SRE.reset = (function (orig) { return function () { var u = S() && S().user, r = S() && S().role; orig(); if (u) { S().user = u; S().role = r; } }; })(SRE.reset);
})();
