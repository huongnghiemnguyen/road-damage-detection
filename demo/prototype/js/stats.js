/* Smart Road Eyes prototype — B5 Thống kê và xu hướng.
   Mỗi biểu đồ một chuỗi số liệu, một màu, nhãn trực tiếp trên từng cột; danh tính không dựa vào màu.
   Mức độ dùng màu mức độ của design system (khác nhau về độ sáng). Có tooltip khi rê chuột và bảng số liệu. */
(function () {
  'use strict';
  var SRE = window.SRE, ic = SRE.ic, esc = SRE.esc, b = SRE.b;
  var RANGE = { key: 'all' };
  var RANGES = [['7', '7 ngày'], ['14', '14 ngày'], ['all', 'Tất cả']];

  function inRange(d) {
    if (RANGE.key === 'all') return true;
    return SRE.now() - d <= +RANGE.key * 86400e3;
  }
  var pad = function (n) { return String(n).padStart(2, '0'); };
  function dayKey(d) { return d.getFullYear() + '-' + pad(d.getMonth() + 1) + '-' + pad(d.getDate()); }

  /* ---------- Biểu đồ SVG ---------- */
  // Cột đứng: data [{label, value, tip}]; một màu (fill), đầu cột bo 4px, khe 2px giữa các cột.
  function vbars(data, opt) {
    var W = 720, H = 220, L = 36, R = 8, T = 16, B = 28;
    var max = Math.max(1, Math.max.apply(0, data.map(function (d) { return d.value; })));
    var step = niceStep(max), top = Math.ceil(max / step) * step;
    var n = data.length, bw = (W - L - R) / n, inner = Math.max(2, Math.min(bw - 2, 40)), off = (bw - inner) / 2;
    var y = function (v) { return T + (H - T - B) * (1 - v / top); };
    var grid = '';
    for (var v = 0; v <= top; v += step) grid += '<line x1="' + L + '" x2="' + (W - R) + '" y1="' + y(v) + '" y2="' + y(v) + '" class="pt-ch-grid"/><text x="' + (L - 6) + '" y="' + (y(v) + 4) + '" class="pt-ch-ax" text-anchor="end">' + v + '</text>';
    var every = Math.ceil(n / 12);
    var bars = data.map(function (d, i) {
      var x = L + i * bw + off, h = Math.max(0, y(0) - y(d.value)), r = Math.min(4, inner / 2, h);
      var path = h ? 'M' + x + ',' + y(0) + 'V' + (y(d.value) + r) + 'q0,-' + r + ' ' + r + ',-' + r + 'H' + (x + inner - r) + 'q' + r + ',0 ' + r + ',' + r + 'V' + y(0) + 'Z' : '';
      return '<g class="pt-ch-hit" data-tip="' + esc(d.tip) + '"><rect x="' + (L + i * bw) + '" y="' + T + '" width="' + bw + '" height="' + (H - T - B) + '" fill="transparent"/>' +
        (path ? '<path d="' + path + '" class="pt-ch-bar"' + (opt && opt.hl === i ? ' style="fill:var(--brand-hover)"' : '') + '/>' : '') + '</g>' +
        (i % every === 0 ? '<text x="' + (L + i * bw + bw / 2) + '" y="' + (H - 8) + '" class="pt-ch-ax" text-anchor="middle">' + esc(d.label) + '</text>' : '');
    }).join('');
    return '<svg viewBox="0 0 ' + W + ' ' + H + '" class="pt-ch" role="img" aria-label="' + esc(opt.aria) + '">' + grid + '<line x1="' + L + '" x2="' + (W - R) + '" y1="' + y(0) + '" y2="' + y(0) + '" class="pt-ch-base"/>' + bars + '</svg>';
  }
  // Thanh ngang: data [{label (HTML), value, tip, color?, open?}]; nhãn trái, giá trị ghi ở đầu thanh.
  function hbars(data, opt) {
    var max = Math.max(1, Math.max.apply(0, data.map(function (d) { return d.value; })));
    return '<div class="pt-hb" role="list" aria-label="' + esc(opt.aria) + '">' + data.map(function (d) {
      var w = d.value ? Math.max(1.5, d.value / max * 100) : 0;
      return '<div class="pt-hb__row pt-ch-hit" role="listitem" data-tip="' + esc(d.tip) + '"' + (d.open ? ' data-goto="' + esc(d.open) + '" tabindex="0"' : '') + '>' +
        '<div class="pt-hb__label">' + d.label + '</div><div class="pt-hb__track"><i style="width:' + w + '%' + (d.color ? ';background:' + d.color : '') + '"></i></div>' +
        '<div class="pt-hb__val">' + SRE.fmtInt(d.value) + '</div></div>';
    }).join('') + '</div>';
  }
  function niceStep(max) { var raw = max / 4, p = Math.pow(10, Math.floor(Math.log10(raw || 1))); return [1, 2, 5, 10].map(function (m) { return m * p; }).find(function (s) { return s >= raw; }) || p * 10; }
  function table(head, rows) {
    return '<details class="pt-ch-table"><summary>Bảng số liệu</summary><div class="rd-table-wrap"><table class="rd-table"><thead><tr>' + head.map(function (h, i) { return '<th' + (i ? ' class="rd-num"' : '') + '>' + h + '</th>'; }).join('') + '</tr></thead><tbody>' +
      rows.map(function (r) { return '<tr>' + r.map(function (c, i) { return '<td' + (i ? ' class="rd-num"' : '') + '>' + c + '</td>'; }).join('') + '</tr>'; }).join('') + '</tbody></table></div></details>';
  }
  function card(title, sub, body, wide) {
    return '<section class="rd-card' + (wide ? ' pt-st-wide' : '') + '"><div class="rd-card__head"><div style="flex:1;min-width:0"><h2 class="rd-card__title">' + title + '</h2>' + (sub ? '<div class="rd-card__sub">' + sub + '</div>' : '') + '</div></div><div class="rd-card__body">' + body + '</div></section>';
  }

  /* ---------- Trang ---------- */
  function page() {
    var S = SRE.state, reports = S.reports.filter(function (r) { return inRange(r.time); });
    var ids = {}; reports.forEach(function (r) { ids[r.report_id] = 1; });
    var dets = S.dets.filter(function (d) { return ids[d.report.report_id]; });
    var clusters = S.clusters.filter(function (c) { return inRange(c.last); });
    var open = clusters.filter(function (c) { return c.weight > 0 && c.status !== 'da_sua'; });

    // 1. Báo cáo theo ngày
    var days = [], byDay = {};
    reports.forEach(function (r) { var k = dayKey(r.time); byDay[k] = (byDay[k] || 0) + 1; });
    if (reports.length) {
      var first = new Date(Math.min.apply(0, reports.map(function (r) { return +r.time; }))), last = SRE.now();
      first.setHours(0, 0, 0, 0);
      for (var d = new Date(first); d <= last; d.setDate(d.getDate() + 1)) days.push(new Date(d));
    }
    var dayData = days.map(function (d) { var v = byDay[dayKey(d)] || 0; return { label: SRE.fmtDay(d), value: v, tip: SRE.fmtDay(d) + ': ' + v + ' báo cáo' }; });

    // 2. Theo quận/huyện (hư hỏng đang mở)
    var byArea = {}; open.forEach(function (c) { byArea[c.area] = (byArea[c.area] || 0) + 1; });
    var areaData = Object.keys(byArea).sort(function (a, b2) { return byArea[b2] - byArea[a] || a.localeCompare(b2, 'vi'); }).slice(0, 12)
      .map(function (a) { return { label: esc(a), value: byArea[a], tip: a + ': ' + byArea[a] + ' hư hỏng đang mở', open: a }; });

    // 3. Theo loại (phát hiện được nhận)
    var acc = dets.filter(function (x) { return x.decision === 'accept'; });
    var clsData = ['pothole', 'crack', 'manhole'].map(function (k) { var v = acc.filter(function (x) { return x.cls === k; }).length; return { label: b.cls(k), value: v, tip: SRE.CLS[k][1] + ': ' + v + ' phát hiện' + (k === 'manhole' ? ' (không phải hư hỏng)' : '') }; });

    // 4. Theo mức độ (hư hỏng đang mở)
    var sevData = [3, 2, 1].map(function (s) { var v = open.filter(function (c) { return c.sev === s; }).length; return { label: b.sev(s), value: v, tip: SRE.SEV[s] + ': ' + v + ' vị trí', color: 'var(--sev-' + s + ')' }; });

    // 5. Theo trạng thái
    var stData = Object.keys(SRE.STATUS).map(function (k) { var v = clusters.filter(function (c) { return c.weight > 0 && c.status === k; }).length; return { label: b.status(k), value: v, tip: SRE.STATUS[k][1] + ': ' + v + ' vị trí' }; });

    // 6. Phân bố độ tin cậy (mọi phát hiện)
    var bins = []; for (var i = 0; i < 10; i++) bins.push(0);
    dets.forEach(function (x) { bins[Math.min(9, Math.floor(x.conf * 10))]++; });
    var cfg = S.cfg;
    var confData = bins.map(function (v, i) { return { label: SRE.fmtDec(i / 10, 1), value: v, tip: SRE.fmtDec(i / 10, 1) + '–' + SRE.fmtDec((i + 1) / 10, 1) + ': ' + v + ' phát hiện' }; });

    // 7. Thời gian xử lý: từ lần thấy đầu tới khi chuyển "Đã sửa" trong hệ thống
    var fixDurations = [];
    Object.keys(S.history).forEach(function (pid) {
      var c = S.byId[pid]; if (!c) return;
      var fix = S.history[pid].filter(function (h) { return / → Đã sửa/.test(h.text); }).map(function (h) { return h.t; }).sort(function (a, b2) { return a - b2; })[0];
      if (fix) fixDurations.push((fix - c.first) / 3600e3);
    });
    fixDurations.sort(function (a, b2) { return a - b2; });
    var median = fixDurations.length ? fixDurations[Math.floor(fixDurations.length / 2)] : null;
    var fmtH = function (h) { return h >= 48 ? SRE.fmtDec(h / 24, 1) + ' ngày' : SRE.fmtDec(h, 1) + ' giờ'; };

    var queue = dets.filter(function (x) { return x.decision === 'review'; }).length;
    var rejected = dets.filter(function (x) { return x.decision === 'reject'; }).length;
    var fixed = clusters.filter(function (c) { return c.weight > 0 && c.status === 'da_sua'; }).length;
    var defects = clusters.filter(function (c) { return c.weight > 0; }).length;
    var kpi = function (icon, label, value, foot) { return '<div class="rd-kpi"><div class="rd-kpi__head"><span class="rd-kpi__icon">' + ic(icon) + '</span>' + label + '</div><div class="rd-kpi__value">' + value + '</div><div class="rd-kpi__foot">' + foot + '</div></div>'; };

    var maxDay = dayData.reduce(function (m, d, i) { return d.value > (dayData[m] || { value: -1 }).value ? i : m; }, 0);
    return '<div class="pt-page-head"><h2>Thống kê và xu hướng</h2><div class="rd-seg" role="group" aria-label="Khoảng thời gian">' +
      RANGES.map(function (r) { return '<button type="button" data-range="' + r[0] + '" aria-pressed="' + (RANGE.key === r[0]) + '">' + r[1] + '</button>'; }).join('') + '</div>' + b.sim + '</div>' +
      '<div class="rd-grid-kpi">' +
      kpi('file-image', 'Báo cáo', SRE.fmtInt(reports.length), SRE.fmtInt(dets.length) + ' phát hiện') +
      kpi('inbox', 'Tỉ lệ chờ duyệt', dets.length ? Math.round(queue / dets.length * 100) + '%' : '—', queue + ' phát hiện · ' + rejected + ' bị loại') +
      kpi('check-double', 'Tỉ lệ đã sửa', defects ? Math.round(fixed / defects * 100) + '%' : '—', fixed + ' / ' + defects + ' vị trí hư hỏng') +
      kpi('stopwatch', 'Thời gian xử lý (trung vị)', median == null ? '—' : fmtH(median), median == null ? 'Chưa có vị trí nào được chuyển sang Đã sửa trong hệ thống' : 'Từ lần thấy đầu tới Đã sửa · ' + fixDurations.length + ' vị trí') + '</div>' +
      '<div class="pt-st-grid">' +
      card('Báo cáo theo ngày', reports.length + ' báo cáo' + (days.length ? ' · nhiều nhất ' + dayData[maxDay].label + ' (' + dayData[maxDay].value + ')' : ''),
        (dayData.length ? vbars(dayData, { aria: 'Số báo cáo theo ngày', hl: maxDay }) : '<p class="rd-muted">Không có báo cáo trong khoảng này.</p>') + table(['Ngày', 'Báo cáo'], dayData.map(function (d) { return [d.label, d.value]; })), true) +
      card('Hư hỏng đang mở theo quận/huyện', '12 quận/huyện nhiều nhất · bấm một dòng để xem danh sách', areaData.length ? hbars(areaData, { aria: 'Hư hỏng đang mở theo quận' }) + table(['Quận/huyện', 'Hư hỏng đang mở'], areaData.map(function (d) { return [d.label, d.value]; })) : '<p class="rd-muted">Không có hư hỏng đang mở.</p>') +
      card('Hư hỏng đang mở theo mức độ', open.length + ' vị trí · ổ gà và vết nứt', hbars(sevData, { aria: 'Theo mức độ' }) + table(['Mức độ', 'Vị trí'], sevData.map(function (d, i) { return [SRE.SEV[3 - i], d.value]; }))) +
      card('Phát hiện được nhận theo loại', 'Nắp cống được phát hiện nhưng không tính là hư hỏng', hbars(clsData, { aria: 'Theo loại' }) + table(['Loại', 'Phát hiện'], clsData.map(function (d, i) { return [SRE.CLS[['pothole', 'crack', 'manhole'][i]][1], d.value]; }))) +
      card('Vị trí theo trạng thái', 'Vòng đời: chờ xác minh → đã xác minh → đã giao → đã sửa', hbars(stData, { aria: 'Theo trạng thái' }) + table(['Trạng thái', 'Vị trí'], stData.map(function (d, i) { return [SRE.STATUS[Object.keys(SRE.STATUS)[i]][1], d.value]; }))) +
      card('Phân bố độ tin cậy của mô hình', 'Vạch đứt: ngưỡng chờ duyệt ' + SRE.fmtDec(cfg.review) + ' và ngưỡng nhận ' + SRE.fmtDec(cfg.accept) + ' (chỉnh ở Cấu hình)',
        confHist(confData, cfg) + table(['Khoảng', 'Phát hiện'], confData.map(function (d) { return [d.tip.split(':')[0], d.value]; })), true) +
      '</div><div class="pt-tip" role="tooltip" hidden></div>';
  }
  function confHist(data, cfg) {
    var svg = vbars(data, { aria: 'Phân bố độ tin cậy' });
    var W = 720, L = 36, R = 8, T = 16, H = 220, B = 28, n = data.length, bw = (W - L - R) / n;
    var line = function (v, text) { var x = L + v * 10 * bw; return '<line x1="' + x + '" x2="' + x + '" y1="' + T + '" y2="' + (H - B) + '" class="pt-ch-thr"/><text x="' + (x + 4) + '" y="' + (T + 10) + '" class="pt-ch-ax">' + text + '</text>'; };
    return svg.replace('</svg>', line(cfg.review, 'Chờ duyệt') + line(cfg.accept, 'Nhận') + '</svg>');
  }

  function after(pageEl) {
    var tip = pageEl.querySelector('.pt-tip');
    pageEl.addEventListener('mousemove', function (e) {
      var h = e.target.closest('[data-tip]');
      if (!h) { tip.hidden = true; return; }
      tip.textContent = h.dataset.tip; tip.hidden = false;
      tip.style.left = (e.clientX + 14) + 'px'; tip.style.top = (e.clientY - 10) + 'px';
    });
    pageEl.addEventListener('mouseleave', function () { tip.hidden = true; });
    pageEl.addEventListener('click', function (e) {
      var r = e.target.closest('[data-range]'); if (r) { RANGE.key = r.dataset.range; SRE.dash.rerender(); return; }
      var g = e.target.closest('[data-goto]');
      if (g) { SRE.dash.filters.area = [g.dataset.goto]; SRE.dash.filters.status = []; location.hash = 'dash-list'; }
    });
    pageEl.addEventListener('keydown', function (e) { var g = e.target.closest('[data-goto]'); if (g && e.key === 'Enter') g.click(); });
  }

  SRE.dash.PAGES.stats = page;
  SRE.dash.PAGES.statsAfter = after;
})();
