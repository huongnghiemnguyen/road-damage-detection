/* Smart Road Eyes prototype — bản đồ.
   Chế độ vệ tinh: Leaflet + ảnh Esri World Imagery, khi tải được ô ảnh (mở từ thư mục dự án, có mạng).
   Chế độ dự phòng: canvas tự vẽ, khi ảnh ngoài bị chặn (trang artifact) hoặc mất mạng.
   Cả hai vẽ ranh giới 22 quận/huyện TP.HCM trước 07/2025 (districts.js) và cùng các lớp:
   heatmap, điểm, cụm, popup, chú giải, điều khiển. */
(function () {
  'use strict';
  var SRE = window.SRE, ic = SRE.ic, esc = SRE.esc;
  var DIST = window.SRE_DISTRICTS;
  var ESRI = 'https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}';
  var ATTR = 'Ảnh vệ tinh © Esri, Maxar, Earthstar Geographics · Ranh giới quận: geoBoundaries (CC BY 3.0 IGO)';

  // Kiểm tra một lần xem có tải được ô ảnh vệ tinh không.
  SRE.satReady = new Promise(function (resolve) {
    if (!window.L || /[?&]nosat/.test(location.search)) { resolve(false); return; }
    var img = new Image(), done = false;
    var fin = function (ok) { if (!done) { done = true; SRE.sat = ok; resolve(ok); } };
    img.onload = function () { fin(true); };
    img.onerror = function () { fin(false); };
    setTimeout(function () { fin(false); }, 3500);
    img.src = ESRI.replace('{z}', '12').replace('{y}', '1922').replace('{x}', '3260');
  });

  function cssVar(el, name) { return getComputedStyle(el).getPropertyValue(name).trim(); }
  function hexRgb(h) {
    h = h.replace('#', ''); if (h.length === 3) h = h.split('').map(function (c) { return c + c; }).join('');
    return [parseInt(h.slice(0, 2), 16), parseInt(h.slice(2, 4), 16), parseInt(h.slice(4, 6), 16)];
  }
  function zoomOf(ppd) { return Math.log(ppd * 360 / 256) / Math.LN2; } // pixel/độ -> mức zoom Web Mercator (xấp xỉ)

  function MapView(host, opts) {
    var self = this;
    opts = opts || {};
    this.o = opts;
    this.sat = !!(SRE.sat && window.L);
    this.layer = opts.layer || 'heat';
    this.clusters = [];
    this.route = null; this.vehicle = null;
    this.showManhole = false;
    this.showDistricts = true;
    host.classList.add('rd-map', 'pt-map');
    if (this.sat) host.classList.add('pt-map--sat');
    host.innerHTML =
      (this.sat ? '<div class="pt-map__leaflet"></div>' : '') +
      '<canvas aria-hidden="true"></canvas><div class="pt-map__layer"></div>' +
      (opts.mini ? '' :
        '<div class="pt-map__tl"><div class="rd-seg" role="group" aria-label="Lớp bản đồ">' +
        '<button type="button" data-layer="heat">' + ic('fire') + 'Heatmap</button>' +
        '<button type="button" data-layer="points">' + ic('location-dot') + 'Điểm</button>' +
        '<button type="button" data-layer="cluster">' + ic('circle-nodes') + 'Cụm</button></div>' +
        (DIST ? '<button type="button" class="rd-chip pt-map__dist" data-dist aria-pressed="true">' + ic('draw-polygon') + 'Ranh giới quận</button>' : '') + SRE.b.sim + '</div>' +
        '<div class="pt-map__tr"><span class="rd-live pt-live-slot"><span class="rd-live__dot"></span><span class="pt-live-time"></span></span></div>' +
        '<div class="rd-map__ctl"><button type="button" data-zoom="1" aria-label="Phóng to">' + ic('plus') + '</button><button type="button" data-zoom="-1" aria-label="Thu nhỏ">' + ic('minus') + '</button><button type="button" data-fit aria-label="Về vị trí mặc định">' + ic('location-crosshairs') + '</button></div>' +
        '<div class="pt-map__scale"><i></i><span></span></div>' +
        '<div class="rd-legend"><span class="rd-legend__title pt-legend-title">Mật độ hư hỏng</span><div class="rd-legend__ramp pt-legend-ramp"></div><div class="rd-legend__scale pt-legend-scale"><span>Ít</span><span>Nhiều</span></div>' +
        '<div class="rd-legend__row"><span class="rd-marker rd-marker--pothole" style="position:static;transform:none;width:20px;height:20px;font-size:9px">' + ic('road-circle-exclamation') + '</span>Ổ gà</div>' +
        '<div class="rd-legend__row"><span class="rd-marker rd-marker--crack" style="position:static;transform:none;width:20px;height:20px;font-size:9px">' + ic('bolt') + '</span>Vết nứt</div>' +
        '<div class="rd-legend__row pt-legend-cluster"><span class="rd-cluster" style="position:static;transform:none;width:20px;height:20px;border-width:2px;font-size:9px">3</span>Cụm nhiều điểm</div>' +
        (DIST ? '<div class="rd-legend__row"><span class="pt-legend-dist" aria-hidden="true"></span>Ranh giới quận/huyện (trước 07/2025)</div>' : '') +
        '<div class="rd-legend__row">Nắp cống không tính vào heatmap</div></div>' +
        (this.sat ? '' : '<div class="pt-map__note">' + (DIST ? 'Bản đồ giản lược: ảnh vệ tinh không tải được ở chế độ này' : 'Nền giản lược theo lưới toạ độ') + ' · toạ độ giả lập</div>'));
    this.host = host;
    this.cv = host.querySelector('canvas');
    this.ctx = this.cv.getContext('2d');
    this.overlay = host.querySelector('.pt-map__layer');
    this.view = { lat: 10.79, lng: 106.70, scale: 5200 }; // chế độ canvas: pixel trên mỗi độ vĩ
    this.popupId = null;
    host.tabIndex = opts.mini ? -1 : 0;
    host.setAttribute('aria-label', opts.mini ? 'Bản đồ nhỏ' : 'Bản đồ hư hỏng mặt đường TP.HCM. Dùng phím mũi tên để di chuyển, + và - để phóng.');

    if (this.sat) this.initLeaflet();

    host.addEventListener('click', function (e) {
      var t = e.target.closest('[data-layer],[data-zoom],[data-fit],[data-pid],[data-cell],[data-open],[data-dist]');
      if (!t) { if (!e.target.closest('.rd-popup') && !e.target.closest('.leaflet-control')) { if (self.popupId) { self.popupId = null; self.render(); } } return; }
      if (t.dataset.layer) self.setLayer(t.dataset.layer);
      else if (t.hasAttribute('data-dist')) { self.showDistricts = !self.showDistricts; t.setAttribute('aria-pressed', String(self.showDistricts)); self.updateDistricts(); self.render(); }
      else if (t.dataset.zoom) self.zoomBy(t.dataset.zoom > 0 ? 1.6 : 1 / 1.6);
      else if (t.hasAttribute('data-fit')) self.fitAll();
      else if (t.dataset.pid) { self.popupId = self.popupId === t.dataset.pid ? null : t.dataset.pid; self.render(); }
      else if (t.dataset.cell) { var p = t.dataset.cell.split(','); self.zoomTo(+p[0], +p[1], 2.2); }
      else if (t.dataset.open) { if (opts.onOpen) opts.onOpen(t.dataset.open); }
    });
    if (!this.sat) {
      var drag = null;
      this.cv.addEventListener('pointerdown', function (e) { if (opts.mini) return; drag = { x: e.clientX, y: e.clientY, lat: self.view.lat, lng: self.view.lng }; self.cv.setPointerCapture(e.pointerId); });
      this.cv.addEventListener('pointermove', function (e) {
        if (!drag) return;
        self.view.lng = drag.lng - (e.clientX - drag.x) / (self.view.scale * self.k());
        self.view.lat = drag.lat + (e.clientY - drag.y) / self.view.scale;
        self.render();
      });
      this.cv.addEventListener('pointerup', function () { drag = null; });
      host.addEventListener('wheel', function (e) {
        if (opts.mini) return;
        e.preventDefault();
        var r = self.cv.getBoundingClientRect(), mx = e.clientX - r.left, my = e.clientY - r.top;
        var before = self.unproject(mx, my);
        self.view.scale = Math.max(1500, Math.min(400000, self.view.scale * (e.deltaY < 0 ? 1.25 : 0.8)));
        var after = self.unproject(mx, my);
        self.view.lat += before.lat - after.lat; self.view.lng += before.lng - after.lng;
        self.render();
      }, { passive: false });
    }
    host.addEventListener('keydown', function (e) {
      if (opts.mini || e.target !== host) return;
      if (e.key === '+' || e.key === '=') self.zoomBy(1.6);
      else if (e.key === '-') self.zoomBy(1 / 1.6);
      else if (/^Arrow/.test(e.key)) self.panBy(e.key === 'ArrowLeft' ? -80 : e.key === 'ArrowRight' ? 80 : 0, e.key === 'ArrowUp' ? -80 : e.key === 'ArrowDown' ? 80 : 0);
      else return;
      e.preventDefault();
    });
    if (window.ResizeObserver) { this.ro = new ResizeObserver(function () { if (self.lmap) self.lmap.invalidateSize(); self.render(); }); this.ro.observe(host); }
    this.unsub = SRE.on(function (w) { if (w === 'theme') self.render(); });
    this.setLayer(this.layer, true);
  }

  /* ---------- Leaflet + Esri ---------- */
  MapView.prototype.initLeaflet = function () {
    var self = this, mini = this.o.mini;
    var el = this.host.querySelector('.pt-map__leaflet');
    var m = this.lmap = L.map(el, {
      zoomControl: false, attributionControl: true, zoomSnap: 0.25, minZoom: 10, maxZoom: 19,
      dragging: !mini, scrollWheelZoom: !mini, doubleClickZoom: !mini, boxZoom: false, keyboard: false, touchZoom: !mini
    }).setView([10.79, 106.70], 12);
    m.attributionControl.setPrefix(false);
    L.tileLayer(ESRI, { maxZoom: 19, attribution: ATTR }).addTo(m);
    if (DIST) {
      this.distLayer = L.geoJSON(DIST, {
        style: function (f) {
          var td = f.properties.name === 'TP Thủ Đức';
          return { color: '#ffffff', weight: td ? 0 : 1.6, opacity: 0.9, fillColor: '#0b1019', fillOpacity: 0.08 };
        },
        onEachFeature: function (f, lyr) {
          if (mini) return;
          lyr.on('mouseover', function () { lyr.setStyle({ fillOpacity: 0.22 }); });
          lyr.on('mouseout', function () { lyr.setStyle({ fillOpacity: 0.08 }); });
        },
        interactive: !mini
      }).addTo(m);
      // Đường bao TP Thủ Đức (đã bỏ ranh nội bộ của Quận 2, Quận 9, quận Thủ Đức cũ)
      var td = DIST.features.find(function (f) { return f.properties.outline; });
      this.tdLine = td ? L.polyline(td.properties.outline.map(function (s) { return [[s[0][1], s[0][0]], [s[1][1], s[1][0]]]; }), { color: '#ffffff', weight: 1.6, opacity: 0.9, interactive: false }).addTo(m) : null;
      this.labels = L.layerGroup(DIST.features.map(function (f) {
        return L.marker([f.properties.center[1], f.properties.center[0]], { interactive: false, keyboard: false,
          icon: L.divIcon({ className: 'pt-dlabel', html: '<span>' + esc(f.properties.name) + '</span>', iconSize: null }) });
      }));
      if (!mini) this.labels.addTo(m);
    }
    m.on('move zoom', function () { self.render(); });
    m.on('zoomend', function () { self.updateDistricts(); });
    m.on('click', function () { if (self.popupId) { self.popupId = null; self.render(); } });
  };
  MapView.prototype.updateDistricts = function () {
    if (!this.lmap || !this.distLayer) return;
    var m = this.lmap, on = this.showDistricts;
    [this.distLayer, this.tdLine].forEach(function (l) { if (!l) return; if (on && !m.hasLayer(l)) l.addTo(m); if (!on && m.hasLayer(l)) m.removeLayer(l); });
    if (this.labels && !this.o.mini) { var show = on && m.getZoom() >= 11; if (show && !m.hasLayer(this.labels)) this.labels.addTo(m); if (!show && m.hasLayer(this.labels)) m.removeLayer(this.labels); }
  };

  /* ---------- Chiếu toạ độ ---------- */
  MapView.prototype.k = function () { return Math.cos(this.view.lat * Math.PI / 180); };
  MapView.prototype.project = function (lat, lng) {
    if (this.lmap) { var p = this.lmap.latLngToContainerPoint([lat, lng]); return { x: p.x, y: p.y }; }
    return { x: (lng - this.view.lng) * this.view.scale * this.k() + this.w / 2, y: -(lat - this.view.lat) * this.view.scale + this.h / 2 };
  };
  MapView.prototype.unproject = function (x, y) {
    if (this.lmap) { var ll = this.lmap.containerPointToLatLng([x, y]); return { lat: ll.lat, lng: ll.lng }; }
    return { lng: (x - this.w / 2) / (this.view.scale * this.k()) + this.view.lng, lat: -(y - this.h / 2) / this.view.scale + this.view.lat };
  };
  MapView.prototype.ppd = function () { // pixel trên mỗi độ vĩ
    if (!this.lmap) return this.view.scale;
    var a = this.unproject(0, 0), b = this.unproject(0, 100);
    return 100 / Math.max(1e-9, Math.abs(a.lat - b.lat));
  };
  MapView.prototype.zoomBy = function (f) {
    if (this.lmap) { this.lmap.setZoom(this.lmap.getZoom() + Math.log(f) / Math.LN2); return; }
    this.view.scale = Math.max(1500, Math.min(400000, this.view.scale * f)); this.render();
  };
  MapView.prototype.zoomTo = function (lat, lng, f) {
    if (this.lmap) { this.lmap.setView([lat, lng], this.lmap.getZoom() + Math.log(f) / Math.LN2); return; }
    this.view.lat = lat; this.view.lng = lng; this.zoomBy(f);
  };
  MapView.prototype.panBy = function (dx, dy) {
    if (this.lmap) { this.lmap.panBy([dx, dy]); return; }
    this.view.lng += dx / (this.view.scale * this.k()); this.view.lat -= dy / this.view.scale; this.render();
  };
  MapView.prototype.getView = function () {
    if (this.lmap) { var c = this.lmap.getCenter(); return { lat: c.lat, lng: c.lng, zoom: this.lmap.getZoom() }; }
    return { lat: this.view.lat, lng: this.view.lng, scale: this.view.scale };
  };
  MapView.prototype.setView = function (v) {
    if (this.lmap) { this.lmap.setView([v.lat, v.lng], v.zoom != null ? v.zoom : zoomOf(v.scale), { animate: false }); return; }
    this.view.lat = v.lat; this.view.lng = v.lng; this.view.scale = v.scale || Math.pow(2, v.zoom) * 256 / 360; this.render();
  };
  MapView.prototype.setLayer = function (l, silent) {
    this.layer = l;
    this.host.querySelectorAll('[data-layer]').forEach(function (b) { b.setAttribute('aria-pressed', String(b.dataset.layer === l)); });
    var heat = l === 'heat';
    ['.pt-legend-title', '.pt-legend-ramp', '.pt-legend-scale'].forEach(function (s) { var e = this.host.querySelector(s); if (e) e.hidden = !heat; }, this);
    var lc = this.host.querySelector('.pt-legend-cluster'); if (lc) lc.hidden = l !== 'cluster';
    if (!silent) this.render();
  };
  MapView.prototype.setData = function (clusters) { this.clusters = clusters; this.render(); };
  MapView.prototype.fitAll = function (list) {
    list = list || this.clusters;
    if (!list.length) return;
    var la = list.map(function (c) { return c.lat; }), ln = list.map(function (c) { return c.lng; });
    var minLa = Math.min.apply(0, la), maxLa = Math.max.apply(0, la), minLn = Math.min.apply(0, ln), maxLn = Math.max.apply(0, ln);
    if (this.lmap) { this.lmap.invalidateSize(); this.lmap.fitBounds([[minLa, minLn], [maxLa, maxLn]], { padding: [70, 70], maxZoom: 15, animate: false }); return; }
    this.view.lat = (minLa + maxLa) / 2; this.view.lng = (minLn + maxLn) / 2;
    var w = this.host.clientWidth || 600, h = this.host.clientHeight || 400;
    var sx = (w - 120) / Math.max(0.002, (maxLn - minLn) * this.k()), sy = (h - 140) / Math.max(0.002, maxLa - minLa);
    this.view.scale = Math.max(1500, Math.min(400000, Math.min(sx, sy)));
    this.render();
  };
  MapView.prototype.focus = function (lat, lng, scale) {
    if (this.lmap) { this.lmap.setView([lat, lng], scale ? zoomOf(scale) : this.lmap.getZoom(), { animate: false }); return; }
    this.view.lat = lat; this.view.lng = lng; if (scale) this.view.scale = scale; this.render();
  };

  /* ---------- Vẽ ---------- */
  MapView.prototype.drawDistricts = function (ctx) {
    if (!DIST || !this.showDistricts) return;
    var self = this, host = this.host, ppd = this.ppd();
    ctx.lineJoin = 'round';
    DIST.features.forEach(function (f, i) {
      ctx.beginPath();
      f.geometry.coordinates.forEach(function (poly) {
        poly.forEach(function (ring) { ring.forEach(function (pt, j) { var p = self.project(pt[1], pt[0]); if (j) ctx.lineTo(p.x, p.y); else ctx.moveTo(p.x, p.y); }); ctx.closePath(); });
      });
      ctx.fillStyle = cssVar(host, i % 2 ? '--surface' : '--map-land'); ctx.globalAlpha = 0.55; ctx.fill('evenodd'); ctx.globalAlpha = 1;
      if (!f.properties.outline) { ctx.strokeStyle = cssVar(host, '--border-strong'); ctx.lineWidth = 1.2; ctx.stroke(); }
      else {
        ctx.beginPath();
        f.properties.outline.forEach(function (s) { var a = self.project(s[0][1], s[0][0]), b = self.project(s[1][1], s[1][0]); ctx.moveTo(a.x, a.y); ctx.lineTo(b.x, b.y); });
        ctx.strokeStyle = cssVar(host, '--border-strong'); ctx.lineWidth = 1.2; ctx.stroke();
      }
    });
    if (!this.o.mini && ppd > 1800) {
      ctx.font = '600 11px ' + cssVar(host, '--font-sans'); ctx.textAlign = 'center';
      DIST.features.forEach(function (f) {
        var p = self.project(f.properties.center[1], f.properties.center[0]);
        if (p.x < 0 || p.y < 0 || p.x > self.w || p.y > self.h) return;
        ctx.fillStyle = cssVar(host, '--ink-muted'); ctx.fillText(f.properties.name, p.x, p.y);
      });
      ctx.textAlign = 'start';
    }
  };

  MapView.prototype.render = function () {
    var host = this.host, cv = this.cv, ctx = this.ctx;
    var w = this.w = host.clientWidth, h = this.h = host.clientHeight;
    if (!w || !h) return;
    var dpr = window.devicePixelRatio || 1;
    if (cv.width !== Math.round(w * dpr) || cv.height !== Math.round(h * dpr)) { cv.width = Math.round(w * dpr); cv.height = Math.round(h * dpr); }
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.clearRect(0, 0, w, h);
    if (!this.sat) {
      ctx.fillStyle = cssVar(host, '--map-water'); ctx.fillRect(0, 0, w, h); // ngoài ranh giới
      if (DIST) this.drawDistricts(ctx);
      else { ctx.fillStyle = cssVar(host, '--map-land'); ctx.fillRect(0, 0, w, h); }
    }
    // Thước tỉ lệ
    var sc = host.querySelector('.pt-map__scale');
    if (sc) {
      var a = this.unproject(0, h / 2), b2 = this.unproject(100, h / 2), mpp = SRE.dist(a.lat, a.lng, b2.lat, b2.lng) / 100;
      var nice = [20, 50, 100, 200, 500, 1000, 2000, 5000, 10000], m = nice[0];
      nice.forEach(function (n) { if (n / mpp <= 120) m = n; });
      sc.querySelector('i').style.width = Math.round(m / mpp) + 'px'; sc.querySelector('span').textContent = m >= 1000 ? (m / 1000) + ' km' : m + ' m';
    }

    var self = this, list = this.clusters.filter(function (c) { return self.showManhole || c.weight > 0; });
    if (this.route) {
      ctx.strokeStyle = this.sat ? '#ffffff' : cssVar(host, '--brand'); ctx.lineWidth = 5; ctx.lineJoin = 'round'; ctx.globalAlpha = this.sat ? .8 : .55;
      ctx.beginPath();
      this.route.forEach(function (pt, i) { var p = self.project(pt.lat, pt.lng); if (i) ctx.lineTo(p.x, p.y); else ctx.moveTo(p.x, p.y); });
      ctx.stroke(); ctx.globalAlpha = 1;
    }
    if (this.layer === 'heat' && !this.o.mini) this.drawHeat(list.filter(function (c) { return c.status !== 'da_sua'; }));
    if (this.vehicle) {
      var v = this.project(this.vehicle.lat, this.vehicle.lng);
      ctx.fillStyle = cssVar(host, '--brand'); ctx.strokeStyle = '#ffffff'; ctx.lineWidth = 3;
      ctx.beginPath(); ctx.arc(v.x, v.y, 9, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
    }

    var html = [];
    var inView = function (p) { return p.x > -30 && p.y > -30 && p.x < w + 30 && p.y < h + 30; };
    if (this.layer === 'cluster' && !this.o.mini) {
      var cells = {};
      list.forEach(function (c) {
        var p = self.project(c.lat, c.lng); if (!inView(p)) return;
        var k = Math.floor(p.x / 72) + ':' + Math.floor(p.y / 72);
        (cells[k] = cells[k] || []).push({ c: c, p: p });
      });
      Object.keys(cells).forEach(function (k) {
        var g = cells[k];
        if (g.length === 1) { html.push(self.markerHtml(g[0].c, g[0].p)); return; }
        var cx = 0, cy = 0, la = 0, ln = 0;
        g.forEach(function (e) { cx += e.p.x; cy += e.p.y; la += e.c.lat; ln += e.c.lng; });
        cx /= g.length; cy /= g.length;
        var size = g.length >= 100 ? ' rd-cluster--lg' : g.length >= 10 ? ' rd-cluster--md' : '';
        html.push('<button type="button" class="rd-cluster' + size + '" style="left:' + cx + 'px;top:' + cy + 'px" data-cell="' + (la / g.length) + ',' + (ln / g.length) + '" aria-label="Cụm ' + g.length + ' hư hỏng, bấm để phóng tới">' + g.length + '</button>');
      });
    } else {
      list.forEach(function (c) {
        if (self.layer === 'heat' && !self.o.mini && !c.isNew) return; // heatmap chỉ nổi điểm mới
        if (self.o.mini && !c.alertable) return;
        var p = self.project(c.lat, c.lng); if (inView(p)) html.push(self.markerHtml(c, p));
      });
    }
    var pc = this.popupId && SRE.state.byId[this.popupId];
    if (pc && !this.o.mini) { var pp = this.project(pc.lat, pc.lng); if (inView(pp)) html.push(this.popupHtml(pc, pp)); }
    this.overlay.innerHTML = html.join('');
  };

  MapView.prototype.markerHtml = function (c, p) {
    var label = SRE.CLS[c.cls][1] + ' ' + c.id + ', ' + (c.sev ? SRE.SEV[c.sev] + ', ' : '') + SRE.STATUS[c.status][1] + ', ' + c.area;
    var sz = this.o.mini ? ';width:24px;height:24px;font-size:10px' : '';
    return '<button type="button" class="rd-marker rd-marker--' + c.cls + (c.isNew ? ' rd-marker--new' : '') + (c.status === 'da_sua' ? ' is-fixed' : '') + '" style="left:' + p.x + 'px;top:' + p.y + 'px' + sz + '" data-pid="' + c.id + '" aria-label="' + esc(label) + '" title="' + esc(c.id + ' · ' + SRE.CLS[c.cls][1] + ' · ' + c.area) + '">' + ic(SRE.CLS[c.cls][0]) + '</button>';
  };
  MapView.prototype.popupHtml = function (c, p) {
    var b = SRE.b, sight = c.seen + ' lần · lần cuối ' + SRE.fmtDT(c.last);
    return '<div class="rd-popup" style="left:' + p.x + 'px;top:' + p.y + 'px" role="dialog" aria-label="' + c.id + '"><img class="rd-popup__img" src="' + SRE.imgSrc(c.lastReport.image) + '" alt="Ảnh lần thấy gần nhất của ' + c.id + '">' +
      '<div class="rd-popup__body"><div class="rd-popup__head">' + b.id(c.id) + b.status(c.status) + '</div>' +
      '<div style="display:flex;flex-wrap:wrap;gap:8px">' + b.cls(c.cls) + (c.sev ? b.sev(c.sev) : '') + '</div>' +
      '<div class="rd-muted" style="font-size:12px;line-height:16px">' + esc(c.area) + ' · thấy ' + sight + '</div>' +
      '<button type="button" class="rd-btn rd-btn--secondary rd-btn--sm rd-btn--block" data-open="' + c.id + '">Xem chi tiết</button></div></div>';
  };

  MapView.prototype.drawHeat = function (list) {
    var w = this.w, h = this.h, dpr = window.devicePixelRatio || 1;
    var off = this._off || (this._off = document.createElement('canvas'));
    off.width = Math.round(w * dpr); off.height = Math.round(h * dpr);
    var o = off.getContext('2d', { willReadFrequently: true }); o.setTransform(dpr, 0, 0, dpr, 0, 0); o.clearRect(0, 0, w, h);
    var r = Math.max(28, Math.min(90, this.ppd() * 0.006)), self = this;
    list.forEach(function (c) {
      var p = self.project(c.lat, c.lng);
      var a = Math.min(1, 0.25 + 0.2 * c.sev * c.weight + 0.08 * c.seen);
      var g = o.createRadialGradient(p.x, p.y, 0, p.x, p.y, r);
      g.addColorStop(0, 'rgba(0,0,0,' + a + ')'); g.addColorStop(1, 'rgba(0,0,0,0)');
      o.fillStyle = g; o.fillRect(p.x - r, p.y - r, r * 2, r * 2);
    });
    var img = o.getImageData(0, 0, off.width, off.height), d = img.data;
    var ramp = [1, 2, 3, 4, 5].map(function (i) { return hexRgb(cssVar(self.host, '--heat-' + i)); });
    for (var i = 3; i < d.length; i += 4) {
      var al = d[i] / 255; if (al < 0.02) { d[i] = 0; continue; }
      var t = Math.min(0.999, al) * 4, k = Math.floor(t), f = t - k, A = ramp[k], B = ramp[k + 1];
      d[i - 3] = A[0] + (B[0] - A[0]) * f; d[i - 2] = A[1] + (B[1] - A[1]) * f; d[i - 1] = A[2] + (B[2] - A[2]) * f;
      d[i] = Math.min(220, 70 + al * 200);
    }
    o.putImageData(img, 0, 0);
    this.ctx.save(); this.ctx.setTransform(1, 0, 0, 1, 0, 0); this.ctx.drawImage(off, 0, 0); this.ctx.restore();
  };
  MapView.prototype.destroy = function () {
    if (this.ro) this.ro.disconnect(); if (this.unsub) this.unsub();
    if (this.lmap) { this.lmap.remove(); this.lmap = null; }
  };

  SRE.MapView = MapView;
})();
