/* Smart Road Eyes prototype — app người dân (A1 Lái xe, A2 Cảnh báo, A3 Báo cáo, A5 Lịch sử, A6 Cài đặt). */
(function () {
  'use strict';
  var SRE = window.SRE, ic = SRE.ic, esc = SRE.esc, b = SRE.b;
  var C = SRE.citizen = {};

  var A = C.state = {
    tab: 'drive', running: false, speed: 40, timeScale: 8, gpsWeak: false, offline: false,
    path: null, seg: 0, segPos: 0, pos: null, alertedPass: {}, passed: 0,
    sent: [], camIdx: 0, step: 'camera', reportCls: '',
    settings: { voice: 'vi', keepAwake: true, dark: true, warnSec: 9 }
  };
  var root, phone, map = null, tick = null, alertTimer = null, wake = null, unsub = null, deviceId = 'TB-' + Math.random().toString(16).slice(2, 6).toUpperCase();
  var SAMPLES = []; // báo cáo mẫu có ổ gà, để "chụp"; có máy chủ thì máy chủ chỉ định
  function refreshSamples() {
    var ids = SRE.state.samples;
    SAMPLES.length = 0;
    SRE.state.reports.forEach(function (r) {
      if (SAMPLES.length >= 6) return;
      if (ids ? ids.indexOf(r.report_id) >= 0 : r.detections.some(function (d) { return d.class_name === 'pothole'; })) SAMPLES.push(r);
    });
    if (A.camIdx >= SAMPLES.length) A.camIdx = 0;
  }

  /* ---------------- Tuyến mô phỏng ---------------- */
  function buildPath() {
    var pts = SRE.state.clusters.filter(function (c) { return c.alertable; });
    if (!pts.length) return null;
    var order = [pts.shift()];
    while (pts.length) {
      var last = order[order.length - 1], bi = 0, bd = Infinity;
      pts.forEach(function (p, i) { var d = SRE.dist(last.lat, last.lng, p.lat, p.lng); if (d < bd) { bd = d; bi = i; } });
      order.push(pts.splice(bi, 1)[0]);
    }
    // điểm xuất phát lùi 600 m trước ổ gà đầu tiên
    var f = order[0], s = order[1] || { lat: f.lat + 0.01, lng: f.lng };
    var dl = f.lat - s.lat, dg = f.lng - s.lng, len = Math.sqrt(dl * dl + dg * dg) || 1;
    var start = { lat: f.lat + dl / len * 0.0054, lng: f.lng + dg / len * 0.0054 };
    var nodes = [start].concat(order.map(function (c) { return { lat: c.lat, lng: c.lng, id: c.id }; }));
    var segs = [];
    for (var i = 0; i < nodes.length - 1; i++) segs.push({ a: nodes[i], b: nodes[i + 1], len: SRE.dist(nodes[i].lat, nodes[i].lng, nodes[i + 1].lat, nodes[i + 1].lng) });
    return { nodes: nodes, segs: segs, targets: order.length };
  }
  function posAt() {
    var sg = A.path.segs[A.seg], t = sg.len ? A.segPos / sg.len : 0;
    return { lat: sg.a.lat + (sg.b.lat - sg.a.lat) * t, lng: sg.a.lng + (sg.b.lng - sg.a.lng) * t };
  }
  function nextTarget() {
    if (!A.path) return null;
    var sg = A.path.segs[A.seg]; if (!sg) return null;
    var c = SRE.state.byId[sg.b.id];
    return { c: c, dist: sg.len - A.segPos };
  }

  function step(dt) {
    if (!A.running || !A.path) return;
    var nt0 = nextTarget(), warn0 = A.speed / 3.6 * A.settings.warnSec;
    // Chạy nhanh khi còn xa, tốc độ thật khi tới gần ổ gà để cảnh báo đếm đúng nhịp.
    var scale = nt0 && nt0.dist < warn0 + 150 ? 1 : A.timeScale;
    var v = A.speed / 3.6 * scale * dt;
    A.segPos += v;
    while (A.path.segs[A.seg] && A.segPos >= A.path.segs[A.seg].len) {
      A.segPos -= A.path.segs[A.seg].len; A.seg++; A.passed++;
    }
    if (A.seg >= A.path.segs.length) { stop('Đã đi hết tuyến mô phỏng.'); return; }
    A.pos = posAt();
    var nt = nextTarget(), warn = A.speed / 3.6 * A.settings.warnSec;
    if (nt && nt.c && nt.c.alertable && nt.dist <= warn && !A.alertedPass[A.seg] && !A.gpsWeakBlock) {
      A.alertedPass[A.seg] = true; showAlert(nt);
    }
    updateDrive();
  }

  function start() {
    A.path = A.path || buildPath();
    if (!A.path) { SRE.toast('Đường phía trước chưa có ổ gà đã xác nhận.', 'circle-info'); return; }
    A.running = true; A.pos = posAt();
    if (A.settings.keepAwake && navigator.wakeLock) navigator.wakeLock.request('screen').then(function (w) { wake = w; }, function () {});
    clearInterval(tick); var last = performance.now();
    tick = setInterval(function () { var n = performance.now(); step((n - last) / 1000); last = n; }, 200);
    primeAudio();
    render();
  }
  function stop(msg) {
    A.running = false; clearInterval(tick);
    if (wake) { try { wake.release(); } catch (e) {} wake = null; }
    hideAlert();
    if (msg) SRE.toast(msg, 'stop');
    render();
  }
  C.jump = function () {
    if (!A.path) A.path = buildPath();
    if (!A.path) return;
    if (!A.running) start();
    var sg = A.path.segs[A.seg];
    A.segPos = Math.max(A.segPos, sg.len - (A.speed / 3.6 * A.settings.warnSec + 25));
    A.pos = posAt(); updateDrive();
  };

  /* ---------------- Âm thanh ---------------- */
  var actx = null;
  function primeAudio() { try { actx = actx || new (window.AudioContext || window.webkitAudioContext)(); if (actx.state === 'suspended') actx.resume(); } catch (e) {} }
  function beep() {
    try {
      primeAudio(); var t = actx.currentTime;
      [0, 0.25].forEach(function (d) { var o = actx.createOscillator(), g = actx.createGain(); o.frequency.value = 880; g.gain.setValueAtTime(0.0001, t + d); g.gain.exponentialRampToValueAtTime(0.3, t + d + 0.02); g.gain.exponentialRampToValueAtTime(0.0001, t + d + 0.18); o.connect(g).connect(actx.destination); o.start(t + d); o.stop(t + d + 0.2); });
    } catch (e) {}
  }
  function speak() {
    var mode = A.settings.voice, used = mode;
    if (mode === 'beep' || !window.speechSynthesis) { beep(); return 'bíp'; }
    var voices = speechSynthesis.getVoices(), vi = voices.find(function (v) { return /^vi/i.test(v.lang); }), en = voices.find(function (v) { return /^en/i.test(v.lang); });
    var u;
    if (mode === 'vi' && (vi || !voices.length)) { u = new SpeechSynthesisUtterance('Chú ý, phía trước có ổ gà'); u.lang = 'vi-VN'; if (vi) u.voice = vi; used = 'vi'; }
    else { u = new SpeechSynthesisUtterance('Caution, pothole ahead'); u.lang = 'en-US'; if (en) u.voice = en; used = 'en'; }
    try { speechSynthesis.cancel(); speechSynthesis.speak(u); } catch (e) { beep(); used = 'bíp'; }
    return used;
  }

  /* ---------------- A2 Cảnh báo ---------------- */
  function showAlert(nt) {
    var used = speak();
    var host = phone.querySelector('.pt-phone__screen');
    var el = document.createElement('div');
    el.className = 'pt-alert-host';
    el.innerHTML = '<div class="rd-alert" role="alert"><span class="rd-alert__icon">' + ic('triangle-exclamation') + '</span><p class="rd-alert__title">Chú ý: phía trước có ổ gà</p>' +
      '<div class="rd-alert__distance pt-alert-dist">Còn ' + SRE.fmtDist(nt.dist) + '</div><span class="rd-alert__voice">' + ic(used === 'bíp' ? 'bell' : 'volume-high') +
      (used === 'vi' ? 'Đang đọc cảnh báo' : used === 'en' ? 'Đang đọc (giọng tiếng Anh dự phòng)' : 'Đang phát âm báo') + '</span><div class="rd-alert__timer" aria-hidden="true"><i></i></div></div>';
    hideAlert();
    host.appendChild(el);
    clearTimeout(alertTimer); alertTimer = setTimeout(hideAlert, 5000);
  }
  function hideAlert() { if (!phone) return; var a = phone.querySelector('.pt-alert-host'); if (a) a.remove(); }

  /* ---------------- Gửi báo cáo ---------------- */
  function sendReport(item) {
    if (A.offline) { item.state = 'queued'; return false; }
    var base = SAMPLES[item.sample];
    var pos = item.lat != null ? { lat: item.lat, lng: item.lng } : (A.pos || { lat: base.lat + 0.00003, lng: base.lng + 0.00003 });
    SRE.addReport({ base: base, lat: pos.lat, lng: pos.lng, keepConf: true, source: 'app', vehicle: 'Ẩn danh ' + deviceId });
    item.state = 'sent'; item.sentAt = SRE.now();
    return true;
  }
  function flushQueue() {
    var n = 0;
    A.sent.forEach(function (it) { if (it.state === 'queued' && sendReport(it)) n++; });
    if (n) SRE.toast('Đã có mạng. Đã gửi ' + n + ' báo cáo đang chờ.', 'cloud-arrow-up');
  }

  /* ---------------- Giao diện ---------------- */
  C.mount = function (el, tab) {
    root = el; A.tab = tab || 'drive';
    refreshSamples();
    el.innerHTML = '<div class="pt-citizen"><div class="pt-phone-wrap"><div class="pt-phone"></div></div>' + demoPanel() + '</div>';
    phone = el.querySelector('.pt-phone');
    el.addEventListener('click', onClick);
    el.addEventListener('change', onChange);
    window.addEventListener('resize', fit);
    if (unsub) unsub();
    unsub = SRE.on(function (w) { if (w === 'data') { refreshSamples(); A.path = A.running ? A.path : null; var nc = (SRE.state.notifications || []).length; if (nc !== lastNotifCount) { lastNotifCount = nc; if (!A.running) render(); } } });
    render(); fit();
    // ?autodrive : tự bắt đầu lái và đưa xe tới gần ổ gà (trình diễn nhanh, chụp màn hình).
    if (/[?&]autodrive/.test(location.search) && !A.running) setTimeout(function () { C.jump(); }, 400);
  };
  C.unmount = function () { stop(); window.removeEventListener('resize', fit); if (unsub) { unsub(); unsub = null; } if (map) { map.destroy(); map = null; } };

  function fit() {
    if (!phone) return;
    var wrap = root.querySelector('.pt-phone-wrap');
    var s = Math.min(1, (window.innerHeight - 40) / 844, (window.innerWidth - 32) / 390);
    if (window.innerWidth <= 440) s = 1;
    s = Math.max(0.6, s);
    phone.style.transform = s < 1 ? 'scale(' + s + ')' : '';
    wrap.style.width = 390 * s + 'px'; wrap.style.height = 844 * s + 'px';
  }

  function demoPanel() {
    return '<aside class="pt-demo" aria-label="Bảng điều khiển demo"><section class="rd-card"><div class="rd-card__head"><div style="flex:1"><h2 class="rd-card__title">Bảng điều khiển demo</h2><div class="rd-card__sub">Nằm ngoài app, chỉ để trình diễn</div></div></div>' +
      '<div class="rd-card__body"><ol class="pt-demo-steps"><li>Bấm <b>Bắt đầu lái</b> trong điện thoại.</li><li>Bấm <b>Đưa xe tới gần ổ gà</b> để khỏi chờ.</li><li>Cảnh báo hiện, đọc to, đếm khoảng cách rồi tự ẩn sau 5 giây.</li><li>Chuyển tab <b>Báo cáo</b> để chụp và gửi; báo cáo hiện ngay trên Dashboard.</li></ol>' +
      '<button type="button" class="rd-btn rd-btn--primary" data-c="jump">' + ic('forward') + 'Đưa xe tới gần ổ gà tiếp theo</button>' +
      '<div class="rd-field"><label class="rd-label" for="pt-speed">Tốc độ xe</label><select id="pt-speed" class="rd-input"><option value="30">30 km/h</option><option value="40" selected>40 km/h</option><option value="60">60 km/h</option></select><span class="rd-help">Xe chạy nhanh gấp 8 lần khi còn xa, đúng tốc độ thật khi tới gần ổ gà.</span></div>' +
      '<label class="rd-switch"><input type="checkbox" role="switch" id="pt-gps">Giả lập GPS yếu</label>' +
      '<label class="rd-switch"><input type="checkbox" role="switch" id="pt-net">Giả lập mất mạng</label>' +
      '<p class="rd-muted pt-demo-count" style="margin:0;font-size:13px"></p></div></section>' +
      '<a class="rd-btn rd-btn--secondary" href="#dash-overview">' + ic('display') + 'Mở Dashboard xem báo cáo đến</a></aside>';
  }

  function render() {
    if (!phone) return;
    phone.setAttribute('data-theme', A.settings.dark ? 'dark' : 'light');
    var pending = A.sent.filter(function (s) { return s.state === 'queued'; }).length;
    var tabs = [['drive', 'car-side', 'Lái xe'], ['report', 'camera', 'Báo cáo'], ['history', 'clock-rotate-left', 'Lịch sử'], ['setup', 'gear', 'Cài đặt']];
    var nav = A.running && A.tab === 'drive' ? '' : '<nav class="rd-bottomnav" aria-label="Điều hướng app">' + tabs.map(function (t) {
      return '<a class="rd-bottomnav__item" href="#app-' + t[0] + '"' + (A.tab === t[0] || (A.tab === 'video' && t[0] === 'report') ? ' aria-current="page"' : '') + '>' + ic(t[1]) + t[2] + (t[0] === 'history' && pending ? ' (' + pending + ')' : '') + '</a>';
    }).join('') + '</nav>';
    if (map) { map.destroy(); map = null; }
    phone.innerHTML = '<div class="pt-phone__status"><span>' + SRE.fmtTime(SRE.now()) + '</span><span>' + (A.gpsWeak ? ic('location-crosshairs') : '') + (A.offline ? ic('plane') : ic('signal')) + ' ' + ic('battery-three-quarters') + '</span></div>' +
      '<div class="pt-phone__screen"><div class="pt-app-body">' + SCREENS[A.tab]() + '</div>' + nav + '</div>';
    if (A.tab === 'drive') {
      var slot = phone.querySelector('.pt-drive-map');
      map = new SRE.MapView(slot, { mini: true });
      map.clusters = SRE.state.clusters;
      if (!A.path) A.path = buildPath();
      if (A.path) { map.route = A.path.nodes; A.pos = A.pos || posAt(); map.vehicle = A.pos; map.focus(A.pos.lat, A.pos.lng, 26000); }
      else map.fitAll();
    }
    if (A.tab === 'video') mountVideo();
    var cnt = root.querySelector('.pt-demo-count');
    if (cnt) { var n = SRE.state.clusters.filter(function (c) { return c.alertable; }).length; cnt.textContent = n + ' ổ gà đã xác nhận đang bật cảnh báo (thấy từ ' + SRE.state.cfg.min_sightings + ' lần hoặc đã xác minh).'; }
  }
  function updateDrive() {
    if (A.tab !== 'drive' || !phone) return;
    if (map && A.pos) { map.vehicle = A.pos; map.focus(A.pos.lat, A.pos.lng); }
    var nt = nextTarget(), info = phone.querySelector('.pt-drive-info');
    if (info) info.innerHTML = nt && nt.c ? '<span>Ổ gà đã xác nhận gần nhất</span><b>Còn ' + SRE.fmtDist(nt.dist) + '</b><span>' + esc(nt.c.area) + '</span>' : '<span>Đường phía trước chưa có ổ gà đã xác nhận</span>';
    var d = phone.querySelector('.pt-alert-dist'); if (d && nt) d.textContent = 'Còn ' + SRE.fmtDist(Math.max(0, nt.dist));
  }

  /* ---------------- A7 Thông báo ---------------- */
  function myNotifs() {
    var area = A.pos ? SRE.areaOf(A.pos.lat, A.pos.lng) : null;
    return (SRE.state.notifications || []).filter(function (n) { return n.scope.all || !area || n.scope.districts.indexOf(area) >= 0; });
  }
  function seenAt() { return +(SRE.store.get('notif-seen') || 0); }
  function unreadCount() { var s = seenAt(); return myNotifs().filter(function (n) { return +n.t > s; }).length; }
  function appHead(title) {
    var u = A.tab === 'inbox' ? 0 : unreadCount();
    return '<div class="pt-app-head" style="display:flex;align-items:center;gap:8px"><h1 class="pt-app-title" style="flex:1">' + title + '</h1>' +
      (A.tab === 'inbox' ? '' : '<a class="rd-btn rd-btn--ghost rd-btn--icon rd-btn--lg pt-bell" href="#app-inbox" aria-label="Thông báo' + (u ? ', ' + u + ' chưa đọc' : '') + '">' + ic('bell') + (u ? '<span class="pt-bell__dot">' + u + '</span>' : '') + '</a>') + '</div>';
  }
  var lastNotifCount = -1;

  var SCREENS = {};
  SCREENS.inbox = function () {
    var list = myNotifs(), s = seenAt();
    setTimeout(function () { SRE.store.set('notif-seen', String(Date.now() + 1000)); }, 0);
    if (!list.length) return appHead('Thông báo') + '<div class="rd-state"><span class="rd-state__icon">' + ic('bell') + '</span><p class="rd-state__title">Chưa có thông báo nào.</p><span>Thông báo từ đơn vị quản lý đường, như đoạn đường đang sửa, sẽ hiện ở đây.</span></div>';
    return appHead('Thông báo') + '<div style="display:flex;flex-direction:column;gap:10px">' + list.map(function (n) { return SRE.notifHtml(n, { unread: +n.t > s }); }).join('') + '</div>' +
      '<a class="rd-btn rd-btn--secondary rd-btn--lg" href="#app-drive">' + ic('car-side') + 'Về Lái xe</a>';
  };
  SCREENS.drive = function () {
    var banners = (A.gpsWeak ? '<div class="rd-banner rd-banner--warning">' + ic('location-crosshairs') + 'Tín hiệu GPS yếu. Cảnh báo có thể chậm.</div>' : '') +
      (A.offline ? '<div class="rd-banner rd-banner--warning">' + ic('cloud-arrow-up') + 'Đang ngoại tuyến. Báo cáo sẽ tự gửi khi có mạng.</div>' : '');
    var head = '<div style="display:flex;align-items:center;justify-content:space-between;gap:8px">' +
      (A.running ? '<span class="rd-live" style="font-size:15px"><span class="rd-live__dot"></span>Đang theo dõi</span>' : appHead('Lái xe')) + b.sim + '</div>';
    var nt = A.path && nextTarget();
    var info = '<div class="pt-drive-info" aria-live="polite">' + (A.running && nt && nt.c ? '<span>Ổ gà đã xác nhận gần nhất</span><b>Còn ' + SRE.fmtDist(nt.dist) + '</b><span>' + esc(nt.c.area) + '</span>' :
      A.running ? '<span>Đường phía trước chưa có ổ gà đã xác nhận</span>' : '<span class="t-drive-label" style="color:var(--ink)">Sẵn sàng</span><span>Đặt điện thoại vào giá đỡ trước khi chạy.<br>Không thao tác điện thoại khi đang lái xe.</span>') + '</div>';
    var actions = A.running ? '<div class="pt-drive-actions"><button type="button" class="rd-btn rd-btn--danger rd-btn--drive" data-c="stop">' + ic('stop') + 'Dừng</button></div>' :
      '<div class="pt-drive-actions"><button type="button" class="rd-btn rd-btn--primary rd-btn--drive" data-c="start">' + ic('play') + 'Bắt đầu lái</button><a class="rd-btn rd-btn--secondary rd-btn--drive" href="#app-report" aria-label="Chụp báo cáo">' + ic('camera') + '</a></div>';
    return head + '<div class="pt-drive-map"></div>' + banners + info + actions;
  };
  SCREENS.report = function () {
    var s = SAMPLES[A.camIdx];
    if (A.step === 'review') {
      var pos = A.pos || { lat: s.lat, lng: s.lng };
      return appHead('Xem lại báo cáo') + '<div class="pt-viewfinder" style="aspect-ratio:16/9"><img src="' + SRE.imgSrc(s.image) + '" alt="Ảnh vừa chụp"></div>' +
        '<dl class="rd-dl" style="grid-template-columns:96px 1fr"><dt>Vị trí</dt><dd>' + b.id(SRE.fmtCoord(pos.lat) + ', ' + SRE.fmtCoord(pos.lng)) + '<br><span class="rd-muted" style="font-size:12px">Tự lấy từ GPS</span></dd><dt>Thời gian</dt><dd class="rd-tnum">' + SRE.fmtFull(SRE.now()) + '</dd><dt>Gửi bằng</dt><dd>Mã thiết bị ẩn danh</dd></dl>' +
        '<fieldset class="rd-choice-group"><legend>Bạn thấy gì? (không bắt buộc)</legend><div class="rd-filterbar">' + [['pothole', 'Ổ gà'], ['crack', 'Vết nứt'], ['', 'Không rõ']].map(function (o) { return '<button type="button" class="rd-chip" data-c="cls" data-v="' + o[0] + '" aria-pressed="' + (A.reportCls === o[0]) + '">' + o[1] + '</button>'; }).join('') + '</div></fieldset>' +
        (A.offline ? '<div class="rd-banner rd-banner--warning">' + ic('cloud-arrow-up') + 'Đang ngoại tuyến. Báo cáo sẽ vào hàng đợi và tự gửi khi có mạng.</div>' : '') +
        '<div class="pt-drive-actions"><button type="button" class="rd-btn rd-btn--secondary rd-btn--lg" data-c="retake">' + ic('rotate-left') + 'Chụp lại</button><button type="button" class="rd-btn rd-btn--primary rd-btn--lg" style="flex:1" data-c="send">' + ic('paper-plane') + 'Gửi báo cáo</button></div>';
    }
    return appHead('Chụp báo cáo') + modeSwitch('photo') + '<div class="pt-viewfinder"><img src="' + SRE.imgSrc(s.image) + '" alt="Khung ngắm camera"><div class="pt-viewfinder__hint">Giữ ổ gà trong khung. Chỉ chụp khi đã dừng xe an toàn.</div></div>' +
      '<p class="rd-muted" style="margin:0;font-size:13px">Prototype dùng ảnh dashcam mẫu thay cho camera. Chọn một ảnh:</p>' +
      '<div class="pt-samples" role="group" aria-label="Ảnh mẫu">' + SAMPLES.map(function (r, i) { return '<button type="button" data-c="sample" data-v="' + i + '" aria-pressed="' + (i === A.camIdx) + '"><img src="' + SRE.imgSrc(r.image) + '" alt="Ảnh mẫu ' + (i + 1) + '"></button>'; }).join('') + '</div>' +
      '<button type="button" class="rd-btn rd-btn--primary rd-btn--drive" data-c="shoot" style="margin-top:auto">' + ic('camera') + 'Chụp</button>';
  };

  /* ---------------- A4 Nhập video dashcam + GPX ---------------- */
  var V = A.video = { step: 'pick', video: null, gpx: null, err: null, progress: 0, results: [], sent: 0 };
  var vTimer = null;
  var SAMPLE_VIDEO = window.SRE_IMAGES ? null : '../demovideo.mp4'; // bản một tệp (artifact) không nhúng video 11 MB
  function modeSwitch(cur) {
    return '<div class="rd-seg" role="group" aria-label="Cách báo cáo" style="align-self:stretch;display:grid;grid-template-columns:1fr 1fr">' +
      '<a class="rd-btn ' + (cur === 'photo' ? '' : '') + '" href="#app-report" aria-pressed="' + (cur === 'photo') + '" style="min-height:44px;border:0;border-radius:8px;' + (cur === 'photo' ? 'background:var(--surface);box-shadow:var(--shadow-1);color:var(--ink)' : 'background:transparent;color:var(--ink-muted)') + '">' + ic('camera') + 'Chụp ảnh</a>' +
      '<a class="rd-btn" href="#app-video" aria-pressed="' + (cur === 'video') + '" style="min-height:44px;border:0;border-radius:8px;' + (cur === 'video' ? 'background:var(--surface);box-shadow:var(--shadow-1);color:var(--ink)' : 'background:transparent;color:var(--ink-muted)') + '">' + ic('film') + 'Video dashcam</a></div>';
  }
  function fmtClock(s) { s = Math.max(0, Math.round(s)); return Math.floor(s / 60) + ':' + String(s % 60).padStart(2, '0'); }
  function parseGpx(text, name) {
    var doc = new DOMParser().parseFromString(text, 'application/xml');
    if (doc.getElementsByTagName('parsererror').length) throw new Error('Tệp GPX không đọc được: không phải XML hợp lệ.');
    var nodes = [].slice.call(doc.getElementsByTagName('trkpt'));
    if (!nodes.length) nodes = [].slice.call(doc.getElementsByTagName('rtept'));
    if (!nodes.length) nodes = [].slice.call(doc.getElementsByTagName('wpt'));
    var pts = nodes.map(function (n) {
      var tm = n.getElementsByTagName('time')[0];
      return { lat: parseFloat(n.getAttribute('lat')), lng: parseFloat(n.getAttribute('lon')), t: tm ? Date.parse(tm.textContent) : NaN };
    }).filter(function (p) { return isFinite(p.lat) && isFinite(p.lng); });
    if (pts.length < 2) throw new Error('Tệp GPX cần ít nhất 2 điểm toạ độ (trkpt).');
    var timed = pts.every(function (p) { return isFinite(p.t); });
    if (!timed) pts.forEach(function (p, i) { p.t = i * 1000; }); // không có thời gian: coi mỗi điểm cách nhau 1 giây
    var km = 0; for (var i = 1; i < pts.length; i++) km += SRE.dist(pts[i - 1].lat, pts[i - 1].lng, pts[i].lat, pts[i].lng) / 1000;
    return { name: name, pts: pts, timed: timed, km: km, minutes: (pts[pts.length - 1].t - pts[0].t) / 60000 };
  }
  function pointAt(frac) {
    var pts = V.gpx.pts, t0 = pts[0].t, t = t0 + (pts[pts.length - 1].t - t0) * frac;
    for (var i = 1; i < pts.length; i++) if (pts[i].t >= t) {
      var a = pts[i - 1], b2 = pts[i], f = (t - a.t) / Math.max(1, b2.t - a.t);
      return { lat: a.lat + (b2.lat - a.lat) * f, lng: a.lng + (b2.lng - a.lng) * f };
    }
    return pts[pts.length - 1];
  }
  function buildResults() {
    var dur = V.video ? V.video.duration : 0, out = [];
    if (V.gpx && V.gpx.sample) {
      // Tuyến mẫu đi qua đúng vị trí 6 ảnh mẫu: lấy thời điểm xe gần mỗi vị trí nhất.
      var pts = V.gpx.pts, t0 = pts[0].t, span = pts[pts.length - 1].t - t0;
      SAMPLES.forEach(function (s, i) {
        var best = 0, bd = Infinity;
        pts.forEach(function (p, j) { var d = SRE.dist(p.lat, p.lng, s.lat, s.lng); if (d < bd) { bd = d; best = j; } });
        var frac = (pts[best].t - t0) / Math.max(1, span);
        out.push({ sample: i, frac: frac, lat: pts[best].lat, lng: pts[best].lng });
      });
    } else {
      var k = Math.min(4, SAMPLES.length);
      for (var i = 0; i < k; i++) {
        var frac = 0.15 + 0.7 * i / Math.max(1, k - 1), p = V.gpx ? pointAt(frac) : null;
        out.push({ sample: i, frac: frac, lat: p ? p.lat : null, lng: p ? p.lng : null });
      }
    }
    out.sort(function (a, b2) { return a.frac - b2.frac; });
    // Bỏ kết quả trùng: cùng chỗ (trong 30 m) gần như cùng lúc.
    out = out.filter(function (r, i) { return !out.slice(0, i).some(function (q) { return q.lat != null && r.lat != null && SRE.dist(q.lat, q.lng, r.lat, r.lng) < 30 && Math.abs(q.frac - r.frac) < 0.02; }); });
    return out.map(function (r) {
      r.at = dur * r.frac; r.include = r.lat != null; r.area = r.lat != null ? SRE.areaOf(r.lat, r.lng) : null; return r;
    });
  }
  function loadVideo(url, name, isSample) {
    V.err = null;
    var probe = document.createElement('video');
    probe.preload = 'metadata'; probe.muted = true;
    probe.onloadedmetadata = function () { V.video = { url: url, name: name, duration: probe.duration || 0, sample: isSample }; render(); };
    probe.onerror = function () { V.err = isSample ? 'Không mở được video mẫu. Hãy chọn một video từ máy.' : 'Không đọc được video này. Chọn tệp MP4 (H.264) hoặc WebM.'; render(); };
    probe.src = url;
  }
  function startProcessing() {
    V.step = 'run'; V.progress = 0; render();
    var total = Math.max(10, Math.ceil(V.video.duration * 2)), started = Date.now(), ms = 6000;
    clearInterval(vTimer);
    vTimer = setInterval(function () {
      V.progress = Math.min(1, (Date.now() - started) / ms);
      var bar = phone && phone.querySelector('.pt-vprog'), txt = phone && phone.querySelector('.pt-vprog-text'), vid = phone && phone.querySelector('.pt-vplayer');
      if (bar) bar.style.setProperty('--v', V.progress);
      if (txt) txt.textContent = 'Đang phân tích khung hình ' + Math.round(total * V.progress) + ' / ' + total + ' (2 khung/giây)';
      if (vid && vid.readyState >= 1) { try { vid.currentTime = V.video.duration * V.progress; } catch (e) {} }
      if (V.progress >= 1) { clearInterval(vTimer); V.results = buildResults(); V.step = 'done'; if (A.tab === 'video') render(); }
    }, 120);
  }
  function mountVideo() {
    var slot = phone.querySelector('.pt-video-map');
    if (!slot || !V.gpx) return;
    map = new SRE.MapView(slot, { mini: true });
    map.clusters = [];
    var step = Math.max(1, Math.floor(V.gpx.pts.length / 400));
    map.route = V.gpx.pts.filter(function (p, i) { return i % step === 0; });
    map.fitAll(V.gpx.pts.map(function (p) { return { lat: p.lat, lng: p.lng }; }));
    var mk = V.results.filter(function (r) { return r.lat != null; });
    setTimeout(function () {
      if (!map) return;
      var html = mk.map(function (r) { var p = map.project(r.lat, r.lng); return '<span class="rd-marker rd-marker--pothole" style="left:' + p.x + 'px;top:' + p.y + 'px;width:22px;height:22px;font-size:9px" aria-hidden="true">' + ic('road-circle-exclamation') + '</span>'; }).join('');
      map.overlay.insertAdjacentHTML('beforeend', html);
    }, 60);
  }
  function mismatchNote() {
    if (!V.gpx || !V.gpx.timed || !V.video) return '';
    var g = V.gpx.minutes * 60, v = V.video.duration;
    if (!v || Math.abs(g - v) / Math.max(g, v) < 0.2) return '';
    return '<p class="rd-help" style="margin:0">Tệp GPX dài ' + fmtClock(g) + ', video dài ' + fmtClock(v) + '. App ghép theo tỉ lệ thời gian; kết quả đúng nhất khi GPX và video ghi cùng lúc.</p>';
  }
  SCREENS.video = function () {
    var head = appHead('Nhập video dashcam') + modeSwitch('video');
    if (V.step === 'sent') {
      return head + '<div class="rd-state"><span class="rd-state__icon" style="background:var(--st-fixed-bg);color:var(--success)">' + ic('circle-check') + '</span><p class="rd-state__title">Đã gửi ' + V.sent + ' báo cáo. Cảm ơn bạn.</p>' +
        '<span>Mỗi báo cáo kèm vị trí lấy từ tệp GPX. Cán bộ quản lý sẽ xác minh trước khi cảnh báo người lái khác.</span></div>' +
        '<div class="pt-drive-actions"><a class="rd-btn rd-btn--secondary rd-btn--lg" href="#app-history">' + ic('clock-rotate-left') + 'Xem lịch sử</a><button type="button" class="rd-btn rd-btn--primary rd-btn--lg" style="flex:1" data-c="vreset">' + ic('film') + 'Nhập video khác</button></div>';
    }
    if (V.step === 'run') {
      return head + '<video class="pt-vplayer" src="' + esc(V.video.url) + '" muted playsinline preload="auto" style="width:100%;aspect-ratio:16/9;border-radius:14px;background:#000"></video>' +
        '<div class="rd-progress pt-vprog" style="--v:' + V.progress + '"><i></i></div><p class="rd-muted pt-vprog-text" style="margin:0;font-size:13px">Đang chuẩn bị…</p>' +
        '<div class="rd-banner rd-banner--warning">' + ic('circle-info') + 'Giữ app mở trong lúc xử lý. Video không rời khỏi máy cho tới khi bạn bấm Gửi.</div>' +
        '<button type="button" class="rd-btn rd-btn--secondary rd-btn--lg" data-c="vcancel" style="margin-top:auto">' + ic('xmark') + 'Huỷ xử lý</button>';
    }
    if (V.step === 'done') {
      var inc = V.results.filter(function (r) { return r.include; }).length;
      var list = V.results.map(function (r, i) {
        var s = SAMPLES[r.sample];
        return '<label class="pt-list__item" style="cursor:pointer"><img class="pt-thumb" src="' + SRE.imgSrc(s.image) + '" alt=""><div><b>Phát hiện ổ gà</b> · ' + fmtClock(r.at) +
          '<small>' + (r.lat != null ? esc(r.area) + ' · ' + SRE.fmtCoord(r.lat) + ', ' + SRE.fmtCoord(r.lng) : 'Chưa có vị trí') + '</small></div>' +
          '<input type="checkbox" class="rd-check" data-vinc="' + i + '"' + (r.include ? ' checked' : '') + (r.lat == null ? ' disabled' : '') + ' aria-label="Gửi phát hiện lúc ' + fmtClock(r.at) + '" style="width:22px;height:22px"></label>';
      }).join('');
      return head + '<p style="margin:0;font-size:14px"><b>' + V.results.length + ' đoạn nghi có ổ gà</b> trong ' + fmtClock(V.video.duration) + ' video</p>' +
        (V.gpx ? '<div class="pt-video-map rd-map" style="flex:none;height:170px;border-radius:14px"></div>' + mismatchNote() : '<div class="rd-banner rd-banner--danger">' + ic('location-crosshairs') + 'Chưa có tệp GPX nên không biết vị trí. Quay lại chọn tệp GPX để gửi được.</div>') +
        '<div class="pt-list">' + list + '</div>' +
        '<div class="rd-banner rd-banner--warning">' + ic('flask') + 'Bản prototype chưa chạy mô hình trên video của bạn: ảnh và loại hư hỏng lấy từ dữ liệu mẫu để minh hoạ. Thời điểm và vị trí lấy đúng từ video và tệp GPX.</div>' +
        (A.offline ? '<div class="rd-banner rd-banner--warning">' + ic('cloud-arrow-up') + 'Đang ngoại tuyến. Báo cáo sẽ vào hàng đợi và tự gửi khi có mạng.</div>' : '') +
        '<div class="pt-drive-actions"><button type="button" class="rd-btn rd-btn--secondary rd-btn--lg" data-c="vreset">' + ic('rotate-left') + 'Làm lại</button><button type="button" class="rd-btn rd-btn--primary rd-btn--lg" style="flex:1" data-c="vsend"' + (inc ? '' : ' disabled') + '>' + ic('paper-plane') + 'Gửi ' + inc + ' báo cáo</button></div>';
    }
    var vInfo = V.video ? '<div class="pt-list__item" style="grid-template-columns:40px minmax(0,1fr) auto">' + ic('film') + '<div style="min-width:0;overflow-wrap:anywhere">' + esc(V.video.name) + '<small>' + fmtClock(V.video.duration) + (V.video.sample ? ' · video mẫu' : '') + '</small></div>' + b.status('da_sua').replace('Đã sửa', 'Đã chọn') + '</div>' : '';
    var gInfo = V.gpx ? '<div class="pt-list__item" style="grid-template-columns:40px minmax(0,1fr) auto">' + ic('route') + '<div style="min-width:0;overflow-wrap:anywhere">' + esc(V.gpx.name) + '<small>' + V.gpx.pts.length + ' điểm · ' + SRE.fmtDec(V.gpx.km, 1) + ' km' + (V.gpx.timed ? ' · ' + Math.round(V.gpx.minutes) + ' phút' : ' · không có thời gian') + '</small></div>' + b.status('da_sua').replace('Đã sửa', 'Đã chọn') + '</div>' : '';
    return head + '<p class="rd-muted" style="margin:0;font-size:14px;line-height:20px">Chọn video từ camera hành trình và tệp GPX ghi cùng chuyến đi. App tìm các đoạn nghi có ổ gà và gắn vị trí từ GPX.</p>' +
      '<div class="pt-list">' +
      '<label class="pt-list__item" style="cursor:pointer;grid-template-columns:40px minmax(0,1fr) auto">' + ic('film') + '<div>Video dashcam<small>MP4 hoặc WebM</small></div><span class="rd-btn rd-btn--secondary rd-btn--sm">Chọn</span><input type="file" accept="video/*" id="pt-vfile" class="rd-visually-hidden"></label>' +
      '<label class="pt-list__item" style="cursor:pointer;grid-template-columns:40px minmax(0,1fr) auto">' + ic('route') + '<div>Tệp GPX<small>Ghi vị trí theo thời gian</small></div><span class="rd-btn rd-btn--secondary rd-btn--sm">Chọn</span><input type="file" accept=".gpx,application/gpx+xml,application/xml,text/xml" id="pt-gfile" class="rd-visually-hidden"></label></div>' +
      vInfo + gInfo +
      (V.err ? '<div class="rd-banner rd-banner--danger" role="alert">' + ic('triangle-exclamation') + esc(V.err) + '</div>' : '') +
      '<button type="button" class="rd-btn rd-btn--secondary" data-c="vsample">' + ic('wand-magic-sparkles') + (SAMPLE_VIDEO ? 'Dùng video và GPX mẫu' : 'Dùng GPX mẫu (bản web không kèm video mẫu)') + '</button>' +
      (V.video && !V.gpx ? '<p class="rd-help" style="margin:0">Chưa có GPX: vẫn phân tích được nhưng không gửi được vì thiếu vị trí.</p>' : '') +
      '<button type="button" class="rd-btn rd-btn--primary rd-btn--drive" data-c="vrun" style="margin-top:auto"' + (V.video ? '' : ' disabled') + '>' + ic('magnifying-glass') + 'Phân tích video</button>';
  };
  SCREENS.history = function () {
    var items = A.sent.slice().reverse();
    var queued = items.filter(function (s) { return s.state === 'queued'; }).length;
    if (!items.length) return appHead('Lịch sử') + '<div class="rd-state"><span class="rd-state__icon">' + ic('clock-rotate-left') + '</span><p class="rd-state__title">Bạn chưa gửi báo cáo nào.</p><span>Báo cáo đã gửi và đang chờ mạng sẽ hiện ở đây.</span><a class="rd-btn rd-btn--secondary rd-btn--sm" href="#app-report">Chụp báo cáo</a></div>';
    return appHead('Lịch sử') + (queued ? '<div class="rd-banner rd-banner--warning">' + ic('cloud-arrow-up') + queued + ' báo cáo đang chờ mạng. Sẽ tự gửi khi có mạng.</div>' : '') +
      '<div class="pt-list">' + items.map(function (s) {
        var st = s.state === 'sent' ? '<span class="rd-badge rd-status--da_sua">' + ic('check') + 'Đã gửi</span>' : '<span class="rd-badge rd-status--cho_xac_minh">' + ic('cloud-arrow-up') + 'Chờ mạng</span>';
        return '<div class="pt-list__item"><img class="pt-thumb" src="' + SRE.imgSrc(SAMPLES[s.sample].image) + '" alt=""><div>' + (s.cls ? SRE.CLS[s.cls][1] : 'Hư hỏng mặt đường') + '<small>' + SRE.fmtFull(s.at) + '</small></div>' + st + '</div>';
      }).join('') + '</div>';
  };
  SCREENS.setup = function () {
    var S = A.settings;
    return appHead('Cài đặt') +
      '<fieldset class="rd-choice-group pt-settings"><legend style="padding-top:12px">Giọng đọc cảnh báo</legend>' +
      [['vi', 'Tiếng Việt', '"Chú ý, phía trước có ổ gà"'], ['en', 'Tiếng Anh', 'Dùng khi máy không có giọng Việt'], ['beep', 'Chỉ phát bíp', 'Không đọc chữ']].map(function (o) {
        return '<label class="rd-choice" style="min-height:56px"><input type="radio" name="pt-voice" value="' + o[0] + '"' + (S.voice === o[0] ? ' checked' : '') + '><span>' + o[1] + '<small>' + o[2] + '</small></span></label>';
      }).join('') + '<button type="button" class="rd-btn rd-btn--secondary" data-c="testvoice" style="margin:4px 0 12px">' + ic('volume-high') + 'Nghe thử</button></fieldset>' +
      '<div class="pt-settings"><div class="rd-field" style="padding:12px 0"><label class="rd-label" for="pt-warn">Cảnh báo trước khi tới</label><select id="pt-warn" class="rd-input" style="min-height:56px">' +
      [7, 9, 11].map(function (v) { return '<option value="' + v + '"' + (S.warnSec === v ? ' selected' : '') + '>' + v + ' giây (≈ ' + Math.round(40 / 3.6 * v / 10) * 10 + ' m ở 40 km/h)</option>'; }).join('') + '</select></div>' +
      '<label class="rd-switch rd-switch--lg" style="min-height:56px"><input type="checkbox" role="switch" id="pt-dark"' + (S.dark ? ' checked' : '') + '>Chế độ tối</label>' +
      '<label class="rd-switch rd-switch--lg" style="min-height:56px"><input type="checkbox" role="switch" id="pt-awake"' + (S.keepAwake ? ' checked' : '') + '>Giữ màn hình luôn sáng khi lái</label></div>' +
      '<div class="pt-settings" style="padding:12px 16px;font-size:13px;line-height:20px;color:var(--ink-muted)"><b style="color:var(--ink)">Quyền riêng tư</b><br>Bạn không cần tài khoản. Báo cáo gửi kèm mã thiết bị ẩn danh (' + deviceId + '), vị trí GPS và ảnh. Ảnh chỉ nhân viên quản lý đường được xem; bản đồ công khai không hiện ảnh và làm tròn toạ độ.</div>';
  };

  function onClick(e) {
    var t = e.target.closest('[data-c]'); if (!t) return;
    var c = t.dataset.c;
    if (c === 'start') start();
    else if (c === 'stop') stop();
    else if (c === 'jump') C.jump();
    else if (c === 'sample') { A.camIdx = +t.dataset.v; render(); }
    else if (c === 'shoot') { A.step = 'review'; A.reportCls = ''; render(); }
    else if (c === 'retake') { A.step = 'camera'; render(); }
    else if (c === 'cls') { A.reportCls = t.dataset.v; render(); }
    else if (c === 'send') {
      var item = { sample: A.camIdx, cls: A.reportCls, at: SRE.now(), state: 'new' };
      A.sent.push(item);
      var ok = sendReport(item);
      A.step = 'camera';
      SRE.toast(ok ? 'Đã gửi báo cáo. Cảm ơn bạn.' : 'Đang ngoại tuyến. Báo cáo sẽ tự gửi khi có mạng.', ok ? 'circle-check' : 'cloud-arrow-up');
      location.hash = 'app-history';
    }
    else if (c === 'vsample') {
      V.err = null;
      try { V.gpx = parseGpx(window.SRE_SAMPLE_GPX, 'sample_track.gpx'); V.gpx.sample = true; } catch (er) { V.err = er.message; }
      if (SAMPLE_VIDEO) loadVideo(SAMPLE_VIDEO, 'demovideo.mp4', true); else render();
    }
    else if (c === 'vrun') { if (V.video) startProcessing(); }
    else if (c === 'vcancel') { clearInterval(vTimer); V.step = 'pick'; render(); }
    else if (c === 'vreset') { clearInterval(vTimer); V.step = 'pick'; V.results = []; render(); }
    else if (c === 'vsend') {
      var sent = 0, queued = 0;
      V.results.forEach(function (r) {
        if (!r.include) return;
        var it = { sample: r.sample, cls: 'pothole', at: SRE.now(), state: 'new', lat: r.lat, lng: r.lng, via: 'video' };
        A.sent.push(it);
        if (sendReport(it)) sent++; else queued++;
      });
      V.sent = sent + queued; V.step = 'sent';
      SRE.toast(queued ? 'Đang ngoại tuyến. ' + queued + ' báo cáo sẽ tự gửi khi có mạng.' : 'Đã gửi ' + sent + ' báo cáo từ video. Cảm ơn bạn.', queued ? 'cloud-arrow-up' : 'circle-check');
      render();
    }
    else if (c === 'testvoice') { primeAudio(); var u = speak(); SRE.toast(u === 'vi' ? 'Đang đọc: "Chú ý, phía trước có ổ gà"' : u === 'en' ? 'Máy không có giọng Việt, đọc bằng tiếng Anh.' : 'Đang phát âm báo.', 'volume-high'); }
  }
  function onChange(e) {
    var t = e.target;
    if (t.id === 'pt-speed') A.speed = +t.value;
    else if (t.id === 'pt-gps') { A.gpsWeak = t.checked; render(); }
    else if (t.id === 'pt-net') { A.offline = t.checked; if (!A.offline) flushQueue(); render(); }
    else if (t.name === 'pt-voice') A.settings.voice = t.value;
    else if (t.id === 'pt-warn') A.settings.warnSec = +t.value;
    else if (t.id === 'pt-dark') { A.settings.dark = t.checked; render(); }
    else if (t.id === 'pt-awake') A.settings.keepAwake = t.checked;
    else if (t.id === 'pt-vfile' && t.files[0]) {
      if (V.video && !V.video.sample) URL.revokeObjectURL(V.video.url);
      loadVideo(URL.createObjectURL(t.files[0]), t.files[0].name, false);
    }
    else if (t.id === 'pt-gfile' && t.files[0]) {
      var f = t.files[0];
      if (f.size > 20 * 1024 * 1024) { V.err = 'Tệp GPX quá lớn (tối đa 20 MB).'; render(); return; }
      var rd = new FileReader();
      rd.onload = function () { try { V.gpx = parseGpx(String(rd.result), f.name); V.err = null; } catch (er) { V.err = er.message; V.gpx = null; } render(); };
      rd.onerror = function () { V.err = 'Không đọc được tệp GPX.'; render(); };
      rd.readAsText(f);
    }
    else if (t.dataset.vinc != null) { V.results[+t.dataset.vinc].include = t.checked; render(); }
  }
  C.show = function (tab) { A.tab = tab; if (tab !== 'report') A.step = A.step; render(); };
})();
