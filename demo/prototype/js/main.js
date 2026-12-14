/* Smart Road Eyes prototype — điều hướng, trang chính, đăng nhập, chế độ màu. */
(function () {
  'use strict';
  var SRE = window.SRE, ic = SRE.ic, b = SRE.b;
  var app = document.getElementById('pt-app'), mounted = null;
  var docEl = document.documentElement;

  /* ---------- Chế độ màu (trang + dashboard) ---------- */
  function setTheme(t, save) {
    docEl.setAttribute('data-theme', t);
    if (save) SRE.store.set('theme', t);
    document.querySelectorAll('[data-theme-btn]').forEach(function (x) { x.setAttribute('aria-pressed', String(x.dataset.themeBtn === t)); });
    SRE.emit('theme');
  }
  var initTheme = SRE.store.get('theme') || docEl.getAttribute('data-theme') ||
    (window.matchMedia && matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light');
  setTheme(initTheme, false);

  /* ---------- Trang chính ---------- */
  function hub() {
    var k = SRE.KPI();
    var screens = [
      ['A1', 'car-side', 'Chế độ lái', '#app-drive'], ['A2', 'triangle-exclamation', 'Cảnh báo phía trước', '#app-drive'], ['A3', 'camera', 'Chụp báo cáo', '#app-report'], ['A4', 'film', 'Nhập video dashcam + GPX', '#app-video'],
      ['A5', 'clock-rotate-left', 'Lịch sử và hàng đợi', '#app-history'], ['A6', 'gear', 'Cài đặt app', '#app-setup'], ['A7', 'bell', 'Thông báo trong app', '#app-inbox'],
      ['C0', 'lock', 'Đăng nhập nhân viên', '#login'], ['B1', 'gauge-high', 'Tổng quan', '#dash-overview'], ['B2', 'map-location-dot', 'Bản đồ', '#dash-map'],
      ['B3', 'list', 'Danh sách ổ gà', '#dash-list'], ['B4', 'table-columns', 'Chi tiết ổ gà (ngăn kéo)', '#dash-list'], ['C1', 'inbox', 'Hàng chờ duyệt', '#dash-review'],
      ['B5', 'chart-column', 'Thống kê và xu hướng', '#dash-stats'], ['C2', 'sliders', 'Cấu hình ngưỡng và trọng số', '#dash-config'], ['C3', 'users', 'Người dùng và vai trò', '#dash-users'], ['C4', 'bullhorn', 'Gửi thông báo cho app', '#dash-notify'], ['C5', 'clock-rotate-left', 'Nhật ký hoạt động', '#dash-log']
    ];
    return '<main class="pt-hub"><div class="pt-hub__head"><span class="rd-brand__mark" style="width:44px;height:44px;font-size:20px">' + ic('road') + '</span>' +
      '<div style="flex:1;min-width:240px"><h1 class="pt-hub__title">Smart Road Eyes</h1><p class="rd-muted" style="margin:0">Prototype giao diện · đồ án Khoa học dữ liệu ứng dụng, Nguyễn Hương Nghiêm - USSH</p></div>' + b.sim + '</div>' +
      (SRE.server ? '<div class="rd-banner rd-banner--warning" style="background:var(--st-verified-bg);color:var(--st-verified)">' + ic('server') + 'Đang chạy với máy chủ: tài khoản thật, quyền kiểm tra ở máy chủ, dữ liệu lưu trong cơ sở dữ liệu.</div>' : '') +
      '<p class="pt-hub__lead">Mô hình YOLO phát hiện ổ gà, vết nứt và nắp cống trên ảnh camera gắn trên xe. App cảnh báo người lái và nhận báo cáo; dashboard giúp cán bộ quản lý biết chỗ nào cần sửa trước. Dữ liệu: ' + SRE.state.reports.length + ' báo cáo mô phỏng gộp thành ' + SRE.state.clusters.length + ' vị trí, ' + k.queue + ' phát hiện đang chờ duyệt. Bản đồ: ' + (SRE.sat ? 'ảnh vệ tinh Esri' : 'bản đồ giản lược (ảnh vệ tinh chỉ hiện khi mở từ thư mục dự án và có mạng)') + ', chia theo 22 quận/huyện trước 07/2025.</p>' +
      '<div class="pt-grid-3">' +
      '<section class="pt-flow"><h2>' + ic('car-side') + ' Luồng 1 · Lái xe nhận cảnh báo</h2><ol><li>Mở app, bấm Bắt đầu lái.</li><li>Xe tới gần ổ gà đã xác nhận.</li><li>Cảnh báo hiện, đọc to, tự ẩn sau 5 giây.</li></ol><a class="rd-btn rd-btn--primary" href="#app-drive">Mở Citizen App ' + ic('arrow-right') + '</a></section>' +
      '<section class="pt-flow"><h2>' + ic('gauge-high') + ' Luồng 2 · Quản lý theo dõi</h2><ol><li>Đăng nhập, xem Tổng quan và điểm nóng.</li><li>Lọc \"Nặng + Chờ xác minh\" ở Danh sách.</li><li>Mở chi tiết, Xác minh rồi Giao việc.</li></ol><a class="rd-btn rd-btn--primary" href="#login">Mở Dashboard ' + ic('arrow-right') + '</a></section>' +
      '<section class="pt-flow"><h2>' + ic('inbox') + ' Luồng 3 · Duyệt báo cáo</h2><ol><li>Vào Hàng chờ duyệt.</li><li>Xem ảnh và hộp phát hiện, Nhận hoặc Loại (phím N, L).</li><li>Quay lại Tổng quan thấy số liệu đổi.</li></ol><a class="rd-btn rd-btn--primary" href="#login" data-next="dash-review">Mở Hàng chờ duyệt ' + ic('arrow-right') + '</a></section></div>' +
      '<section><h2 style="margin:0 0 12px;font:600 16px/24px var(--font-sans)">Tất cả màn hình</h2><div class="pt-screens">' +
      screens.map(function (s) { return '<a class="pt-screen-link" href="' + s[3] + '"><code>' + s[0] + '</code>' + ic(s[1]) + s[2] + '</a>'; }).join('') + '</div></section>' +
      '<p class="rd-muted" style="margin:0;font-size:13px">Chưa dựng (P1/P2): ' + (SRE.server ? '' : 'C3 Người dùng chỉ chạy khi có máy chủ. ') + 'A0 Giới thiệu. Thiết kế thành phần cho các màn hình này đã có trong design system.</p></main>';
  }

  /* ---------- C0 Đăng nhập ---------- */
  var nextAfterLogin = 'dash-overview';
  function login() {
    var roles = [['dieu_phoi', 'Nguyễn Hà', 'NH', 'Điều phối', 'Duyệt báo cáo, đổi trạng thái, gửi thông báo'],
      ['quan_tri', 'Trần Minh', 'TM', 'Quản trị', 'Mọi quyền, gồm cấu hình ngưỡng'], ['nguoi_xem', 'Lê An', 'LA', 'Người xem', 'Chỉ xem nhóm Giám sát']];
    return '<div class="pt-login" data-theme="light"><img class="pt-login__bg" src="' + (window.SRE_LOGIN_BG || 'assets/login_bg.jpg') + '" alt="">' +
      '<form class="rd-login" id="pt-login-form" novalidate><h1 class="rd-login__title">Đăng nhập</h1>' +
      '<div class="rd-field"><label class="rd-label" for="pt-u">Tên đăng nhập</label><div class="rd-control">' + ic('user', 'rd-control__icon') + '<input id="pt-u" class="rd-input" autocomplete="username" placeholder="ten.dangnhap"></div></div>' +
      '<div class="rd-field"><label class="rd-label" for="pt-p">Mật khẩu</label><div class="rd-control">' + ic('lock', 'rd-control__icon') + '<input id="pt-p" type="password" class="rd-input" autocomplete="current-password" placeholder="Nhập mật khẩu"><button type="button" class="rd-btn rd-btn--ghost rd-btn--icon rd-control__action" id="pt-eye" aria-label="Hiện mật khẩu">' + ic('eye-slash') + '</button></div></div>' +
      '<div class="rd-banner rd-banner--danger" id="pt-login-err" role="alert" hidden>' + ic('triangle-exclamation') + '<span id="pt-login-msg">Prototype chưa có máy chủ. Chọn một vai trò demo bên dưới.</span></div>' +
      '<button class="rd-btn rd-btn--primary rd-btn--block" id="pt-login-btn">Đăng nhập</button>' +
      (SRE.server ? '' : (location.protocol === 'file:'
        ? '<div class="rd-banner rd-banner--warning">' + ic('plug-circle-xmark') + '<span>Chưa kết nối máy chủ. Chạy <b>start_server.bat</b> (hoặc <code>python -m server run</code>) rồi mở <b>http://smartroadeyes.localhost/</b> để đăng nhập bằng tài khoản thật.</span></div>'
        // Bản đăng trên web (GitHub Pages): không có máy chủ là bình thường, nên báo nhẹ nhàng thay vì như lỗi.
        : '<div class="rd-banner" style="background:var(--brand-soft);color:var(--brand-ink);border-color:transparent">' + ic('circle-info') + '<span>Bản trình diễn trực tuyến: chọn một vai trò bên dưới để vào dashboard, không cần mật khẩu.</span></div>') +
      '<div class="pt-login__roles"><p class="rd-login__note" style="text-align:left">Chế độ demo, không có máy chủ:</p>' +
      roles.map(function (r) { return '<button type="button" class="rd-btn rd-btn--secondary rd-btn--block" style="justify-content:flex-start" data-role="' + r[0] + '" data-name="' + r[1] + '" data-init="' + r[2] + '">' + ic('user-shield') + '<span style="flex:1;text-align:left">' + r[3] + '<br><small class="rd-muted" style="font-weight:500">' + r[4] + '</small></span></button>'; }).join('') +
      '</div>') + '<p class="rd-login__note">Chỉ dành cho nhân viên quản lý. Tài khoản do quản trị viên cấp.</p></form></div>';
  }
  function bindLogin() {
    var f = document.getElementById('pt-login-form');
    f.addEventListener('submit', function (e) {
      e.preventDefault();
      var box = document.getElementById('pt-login-err'), msg = document.getElementById('pt-login-msg'), btn = document.getElementById('pt-login-btn');
      if (!SRE.server) { box.hidden = false; return; }
      var u = document.getElementById('pt-u').value.trim(), p = document.getElementById('pt-p').value;
      if (!u || !p) { msg.textContent = 'Nhập tên đăng nhập và mật khẩu.'; box.hidden = false; return; }
      btn.disabled = true; btn.textContent = 'Đang đăng nhập…'; box.hidden = true;
      SRE.login(u, p).then(function () { location.hash = nextAfterLogin; }, function (err) {
        msg.textContent = err.message; box.hidden = false; btn.disabled = false; btn.textContent = 'Đăng nhập';
        document.getElementById('pt-p').select();
      });
    });
    document.getElementById('pt-eye').addEventListener('click', function () {
      var p = document.getElementById('pt-p'), show = p.type === 'password';
      p.type = show ? 'text' : 'password';
      this.setAttribute('aria-label', show ? 'Ẩn mật khẩu' : 'Hiện mật khẩu');
      this.innerHTML = ic(show ? 'eye' : 'eye-slash');
    });
    f.querySelectorAll('[data-role]').forEach(function (btn) {
      btn.addEventListener('click', function () {
        SRE.state.role = btn.dataset.role; SRE.store.set('role', btn.dataset.role);
        SRE.state.user = { name: btn.dataset.name, initials: btn.dataset.init };
        SRE.addLog('Đăng nhập (' + SRE.roleName() + ')');
        location.hash = nextAfterLogin;
      });
    });
  }

  /* ---------- Điều hướng ---------- */
  function route() {
    var h = (location.hash || '#home').slice(1) || 'home';
    var area = h.split('-')[0];
    if (mounted && mounted.area !== area) { mounted.unmount && mounted.unmount(); mounted = null; }
    if (area === 'dash') {
      if (!SRE.state.user) { nextAfterLogin = h; location.replace('#login'); return; }
      app.innerHTML = ''; SRE.dash.unmount(); SRE.dash.mount(app, h.slice(5)); mounted = { area: 'dash', unmount: SRE.dash.unmount };
      document.title = 'Smart Road Eyes · Dashboard';
    } else if (area === 'app') {
      var tab = h.slice(4) || 'drive';
      if (mounted && mounted.area === 'app') SRE.citizen.show(tab);
      else { app.innerHTML = ''; SRE.citizen.mount(app, tab); mounted = { area: 'app', unmount: SRE.citizen.unmount }; }
      document.title = 'Smart Road Eyes · App người dân';
    } else if (h === 'login') {
      app.innerHTML = login(); bindLogin(); mounted = { area: 'login' };
      document.title = 'Smart Road Eyes · Đăng nhập';
    } else {
      app.innerHTML = hub(); mounted = { area: 'home' };
      app.querySelectorAll('[data-next]').forEach(function (a) { a.addEventListener('click', function () { nextAfterLogin = a.dataset.next; }); });
      document.title = 'Smart Road Eyes · Prototype';
    }
    window.scrollTo(0, 0);
  }
  window.addEventListener('hashchange', route);

  /* ---------- Nút nổi của prototype ---------- */
  var dock = document.createElement('div');
  dock.className = 'pt-dock';
  dock.innerHTML = '<div class="rd-menu pt-dock__menu" role="menu" hidden>' +
    '<div class="rd-menu__label">Prototype</div>' +
    '<a class="rd-menu__item" role="menuitem" href="#home">' + ic('house') + 'Trang chính và các luồng</a>' +
    '<a class="rd-menu__item" role="menuitem" href="#app-drive">' + ic('mobile-screen') + 'Citizen App</a>' +
    '<a class="rd-menu__item" role="menuitem" href="#dash-overview">' + ic('display') + 'Dashboard / CMS</a>' +
    '<div class="rd-menu__sep"></div><div class="rd-menu__label">Chế độ màu (trang, dashboard)</div>' +
    '<div style="padding:4px 8px 8px"><div class="rd-seg" role="group" aria-label="Chế độ màu"><button type="button" data-theme-btn="light">' + ic('sun') + 'Sáng</button><button type="button" data-theme-btn="dark">' + ic('moon') + 'Tối</button></div></div>' +
    '<div class="rd-menu__sep"></div><button type="button" class="rd-menu__item rd-menu__item--danger" role="menuitem" data-reset>' + ic('rotate-left') + 'Đặt lại dữ liệu mô phỏng</button></div>' +
    '<button type="button" class="rd-btn rd-btn--secondary rd-btn--icon" aria-haspopup="menu" aria-expanded="false" aria-label="Menu prototype" title="Menu prototype" data-dock>' + ic('layer-group') + '</button>';
  document.body.appendChild(dock);
  var menu = dock.querySelector('.rd-menu'), dbtn = dock.querySelector('[data-dock]');
  function closeDock() { menu.hidden = true; dbtn.setAttribute('aria-expanded', 'false'); }
  dbtn.addEventListener('click', function () { menu.hidden = !menu.hidden; dbtn.setAttribute('aria-expanded', String(!menu.hidden)); });
  menu.addEventListener('click', function (e) {
    var t = e.target.closest('[data-theme-btn],[data-reset],a');
    if (!t) return;
    if (t.dataset.themeBtn) { setTheme(t.dataset.themeBtn, true); return; }
    if (t.hasAttribute('data-reset')) { var u = SRE.state.user; SRE.reset(); SRE.state.user = u; SRE.emit('data'); route(); SRE.toast('Đã đặt lại dữ liệu mô phỏng.', 'rotate-left'); }
    closeDock();
  });
  document.addEventListener('click', function (e) { if (!dock.contains(e.target)) closeDock(); });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape') closeDock(); });
  setTheme(docEl.getAttribute('data-theme'), false);

  // ?autologin=dieu_phoi|quan_tri|nguoi_xem : vào thẳng dashboard khi trình diễn hoặc chụp màn hình.
  var al = /[?&]autologin=(\w+)/.exec(location.search);
  if (al && !SRE.server && { dieu_phoi: 1, quan_tri: 1, nguoi_xem: 1 }[al[1]]) {
    SRE.state.role = al[1];
    SRE.state.user = { dieu_phoi: { name: 'Nguyễn Hà', initials: 'NH' }, quan_tri: { name: 'Trần Minh', initials: 'TM' }, nguoi_xem: { name: 'Lê An', initials: 'LA' } }[al[1]];
  }
  var th = /[?&]theme=(light|dark)/.exec(location.search);
  if (th) setTheme(th[1], false);

  app.innerHTML = '<p class="rd-muted" style="padding:24px">Đang tải bản đồ…</p>';
  // Mở từ tệp: nếu máy chủ đang chạy thì chuyển sang link máy chủ để dùng tài khoản thật.
  function findServer() {
    if (location.protocol !== 'file:' || /[?&]demo(&|=|$)/.test(location.search)) return Promise.resolve(null);
    var bases = ['http://smartroadeyes.localhost/', 'http://smartroadeyes.localhost:8000/'];
    return new Promise(function (resolve) {
      var left = bases.length, done = false;
      var timer = setTimeout(function () { if (!done) { done = true; resolve(null); } }, 1500);
      bases.forEach(function (base) {
        var img = new Image();
        img.onload = function () { if (!done) { done = true; clearTimeout(timer); resolve(base); } };
        img.onerror = function () { if (--left === 0 && !done) { done = true; clearTimeout(timer); resolve(null); } };
        img.src = base + 'demo/prototype/assets/login_bg.jpg?probe=' + Date.now();
      });
    });
  }
  var ready = SRE.server ? SRE.boot() : findServer().then(function (base) {
    if (base) { app.innerHTML = '<p class="rd-muted" style="padding:24px">Đã thấy máy chủ, đang chuyển sang ' + base + '…</p>'; location.replace(base + 'demo/prototype/' + location.hash); return new Promise(function () {}); }
  });
  Promise.all([SRE.satReady.catch(function () {}), ready.catch(function () {})]).then(route, route);
  if (SRE.server) dock.querySelector('[data-reset]').hidden = true;
})();
