"""Máy chủ Smart Road Eyes: API có đăng nhập, phân quyền theo vai trò, và phục vụ giao diện prototype.

Toàn bộ quyền được kiểm tra ở đây. Giao diện chỉ ẩn/hiện nút; gọi API sai quyền luôn nhận 403.
Chỉ dùng thư viện chuẩn của Python (http.server, sqlite3, hashlib) để chạy được ngay, không cần cài gói.
"""
from __future__ import annotations

import json
import mimetypes
import random
import re
import threading
import time
from http import HTTPStatus
from http.cookies import SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit, unquote

from . import security as sec
from .db import ROOT, Database, default_config

SESSION_COOKIE = "sre_session"
SESSION_IDLE = 2 * 3600        # hết hạn sau 2 giờ không thao tác
SESSION_MAX = 8 * 3600         # tối đa 8 giờ kể từ khi đăng nhập
LOCK_AFTER = 5                 # khoá tạm sau 5 lần sai liên tiếp
LOCK_SECONDS = 15 * 60
MAX_BODY = 64 * 1024
CLASSES = {"pothole", "crack", "manhole"}
STATUSES = {"cho_xac_minh": "Chờ xác minh", "da_xac_minh": "Đã xác minh", "da_giao": "Đã giao việc", "da_sua": "Đã sửa", "mo_lai": "Mở lại"}
PID_RE = re.compile(r"^P-\d{4,6}$")


def _district_names():
    try:
        t = (ROOT / "demo" / "prototype" / "districts.js").read_text(encoding="utf-8")
        return {f["properties"]["name"] for f in json.loads(t[t.index("{"):t.rindex("}") + 1])["features"]}
    except (OSError, ValueError, KeyError):
        return set()


DISTRICT_NAMES = _district_names()
DEVICE_RE = re.compile(r"^[A-Za-z0-9-]{4,16}$")
HCMC_BBOX = (10.3, 106.3, 11.2, 107.1)

STATIC = {  # tiền tố URL -> thư mục
    "/demo/prototype/": ROOT / "demo" / "prototype",
    "/demo/design_system/": ROOT / "demo" / "design_system",
    "/data/raw/images/": ROOT / "data" / "raw" / "images",
}
CSP = ("default-src 'self'; script-src 'self' https://cdnjs.cloudflare.com; "
       "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com https://cdnjs.cloudflare.com; "
       "font-src 'self' https://fonts.gstatic.com data:; img-src 'self' data: blob: https://server.arcgisonline.com; "
       "connect-src 'self'; frame-ancestors 'none'; base-uri 'self'; form-action 'self'")


class ApiError(Exception):
    def __init__(self, status: int, message: str):
        super().__init__(message)
        self.status, self.message = status, message


class Response:
    def __init__(self, status=200, body=b"", ctype="application/json; charset=utf-8", headers=None):
        self.status, self.body, self.ctype = status, body, ctype
        self.headers = list(headers or [])


def jresp(obj, status=200, headers=None):
    return Response(status, json.dumps(obj, ensure_ascii=False).encode("utf-8"), headers=headers)


class App:
    def __init__(self, db: Database, simulate: bool = True, secure_cookie: bool = False, sim_interval: float = 14.0):
        self.db = db
        self.canonical = None  # tên máy chủ chuẩn; trang mở bằng tên khác sẽ được chuyển về tên này
        self.secure_cookie = secure_cookie
        self.ip_fail: dict[str, list[float]] = {}
        self.ip_reports: dict[str, list[float]] = {}
        self.rl_lock = threading.Lock()
        if not db.seeded():
            db.seed_reports()
        self.samples = self._public_samples()
        self.sim_stop = threading.Event()
        if simulate:
            threading.Thread(target=self._simulate, args=(sim_interval,), daemon=True).start()
        self.routes = {
            ("GET", "/api/health"): (self.health, None, False),
            ("POST", "/api/auth/login"): (self.login, None, True),
            ("POST", "/api/auth/logout"): (self.logout, None, True),
            ("GET", "/api/auth/me"): (self.me, None, False),
            ("POST", "/api/auth/password"): (self.change_password, "self", True),
            ("GET", "/api/state"): (self.state, "view", False),
            ("POST", "/api/review"): (self.review, "review", True),
            ("POST", "/api/status"): (self.status, "status", True),
            ("PUT", "/api/config"): (self.put_config, "config", True),
            ("GET", "/api/log"): (self.log, "log", False),
            ("GET", "/api/users"): (self.list_users, "users", False),
            ("POST", "/api/users"): (self.create_user, "users", True),
            ("GET", "/api/public/state"): (self.public_state, None, False),
            ("POST", "/api/reports"): (self.citizen_report, None, True),
            ("POST", "/api/notifications"): (self.send_notification, "notify", True),
        }

    # ================= Điểm vào =================
    def handle(self, method: str, raw_path: str, headers: dict, body: bytes, ip: str = "") -> Response:
        parts = urlsplit(raw_path)
        path, query = unquote(parts.path), parse_qs(parts.query)
        try:
            if path.startswith("/api/"):
                resp = self._api(method, path, query, headers, body, ip)
                resp.headers.append(("Cache-Control", "no-store"))
                return resp
            if method not in ("GET", "HEAD"):
                raise ApiError(405, "Phương thức không được hỗ trợ.")
            host = headers.get("host", "")
            if self.canonical and host != self.canonical and host.split(":")[0] in ("127.0.0.1", "localhost", "[::1]"):
                return Response(302, b"", headers=[("Location", f"http://{self.canonical}{raw_path}")])
            return self._static(path, headers)
        except ApiError as e:
            return jresp({"error": e.message}, e.status)
        except Exception:  # không lộ chi tiết lỗi ra ngoài
            import traceback
            traceback.print_exc()
            return jresp({"error": "Lỗi máy chủ. Thử lại sau."}, 500)

    def _api(self, method, path, query, headers, body, ip):
        m = re.fullmatch(r"/api/users/(\d+)", path)
        if m and method == "PATCH":
            fn, perm, csrf, args = self.update_user, "users", True, (int(m.group(1)),)
        else:
            if (method, path) not in self.routes:
                raise ApiError(404, "Không tìm thấy API.")
            fn, perm, csrf = self.routes[(method, path)]
            args = ()
        if csrf:
            self._check_csrf(headers)
        user, token = self._session(headers)
        if perm == "self" and not user:
            raise ApiError(401, "Bạn cần đăng nhập.")
        if perm and perm != "self":
            if not user:
                raise ApiError(401, "Bạn cần đăng nhập.")
            if not sec.can(user["role"], perm):
                self.db.audit(user, "Bị từ chối", f"{method} {path} (thiếu quyền {perm})", ip)
                raise ApiError(403, "Vai trò của bạn không có quyền thực hiện thao tác này.")
        data = self._json(body) if method in ("POST", "PUT", "PATCH") else {}
        ctx = {"user": user, "token": token, "query": query, "ip": ip, "headers": headers}
        return fn(data, ctx, *args)

    # ================= An ninh =================
    def _check_csrf(self, headers):
        # Header tuỳ biến không gửi được từ trang khác nếu không qua CORS (máy chủ không bật CORS).
        if headers.get("x-sre-request") != "1":
            raise ApiError(403, "Yêu cầu không hợp lệ.")
        origin, host = headers.get("origin"), headers.get("host")
        if origin and host and urlsplit(origin).netloc != host:
            raise ApiError(403, "Yêu cầu không hợp lệ.")

    def _session(self, headers):
        cookie = SimpleCookie()
        try:
            cookie.load(headers.get("cookie", ""))
        except Exception:
            return None, None
        if SESSION_COOKIE not in cookie:
            return None, None
        token = cookie[SESSION_COOKIE].value
        th = sec.token_hash(token)
        row = self.db.one("SELECT s.created_at, s.last_seen, u.* FROM sessions s JOIN users u ON u.id = s.user_id WHERE s.token_hash = ?", (th,))
        now = time.time()
        if not row or not row["active"] or now - row["last_seen"] > SESSION_IDLE or now - row["created_at"] > SESSION_MAX:
            if row:
                self.db.run("DELETE FROM sessions WHERE token_hash = ?", (th,))
            return None, None
        if now - row["last_seen"] > 60:
            self.db.run("UPDATE sessions SET last_seen = ? WHERE token_hash = ?", (now, th))
        return dict(row), token

    def _cookie(self, token, max_age):
        c = f"{SESSION_COOKIE}={token}; Path=/; HttpOnly; SameSite=Strict; Max-Age={max_age}"
        return ("Set-Cookie", c + ("; Secure" if self.secure_cookie else ""))

    def _rate(self, store, ip, limit, window):
        now = time.time()
        with self.rl_lock:
            hits = [t for t in store.get(ip, []) if now - t < window]
            store[ip] = hits
            return len(hits) >= limit

    def _hit(self, store, ip):
        with self.rl_lock:
            store.setdefault(ip, []).append(time.time())

    @staticmethod
    def _json(body):
        if len(body) > MAX_BODY:
            raise ApiError(413, "Dữ liệu gửi lên quá lớn.")
        try:
            data = json.loads(body.decode("utf-8") or "{}")
        except (UnicodeDecodeError, json.JSONDecodeError):
            raise ApiError(400, "Dữ liệu gửi lên không phải JSON hợp lệ.")
        if not isinstance(data, dict):
            raise ApiError(400, "Dữ liệu gửi lên phải là một đối tượng JSON.")
        return data

    @staticmethod
    def _public_user(u):
        return {"id": u["id"], "username": u["username"], "name": u["name"], "role": u["role"], "roleName": sec.ROLES[u["role"]],
                "perms": sorted(sec.PERMISSIONS[u["role"]])}

    # ================= Xác thực =================
    def health(self, data, ctx):
        return jresp({"ok": True, "server": "smart-road-eyes", "rev": self.db.rev()})

    def login(self, data, ctx):
        ip = ctx["ip"]
        if self._rate(self.ip_fail, ip, 20, 600):
            raise ApiError(429, "Quá nhiều lần đăng nhập sai từ máy này. Thử lại sau 10 phút.")
        username = str(data.get("username", "")).strip().lower()
        password = data.get("password", "")
        if not isinstance(password, str):
            password = ""
        u = self.db.one("SELECT * FROM users WHERE username = ?", (username,))
        now = time.time()
        if u and u["locked_until"] > now:
            mins = int((u["locked_until"] - now) // 60) + 1
            raise ApiError(429, f"Tài khoản tạm khoá do nhập sai nhiều lần. Thử lại sau {mins} phút.")
        ok = sec.verify_password(password, u["pw_hash"] if u else sec.DUMMY_HASH)
        if not u or not ok:
            self._hit(self.ip_fail, ip)
            if u:
                failed = u["failed"] + 1
                if failed >= LOCK_AFTER:
                    self.db.run("UPDATE users SET failed = 0, locked_until = ? WHERE id = ?", (now + LOCK_SECONDS, u["id"]))
                    self.db.audit(dict(u), "Khoá tạm tài khoản", f"{LOCK_AFTER} lần nhập sai liên tiếp", ip)
                else:
                    self.db.run("UPDATE users SET failed = ? WHERE id = ?", (failed, u["id"]))
            raise ApiError(401, "Tên đăng nhập hoặc mật khẩu không đúng.")
        if not u["active"]:
            raise ApiError(403, "Tài khoản đã bị khoá. Liên hệ quản trị viên.")
        token = sec.new_token()
        self.db.run("UPDATE users SET failed = 0, locked_until = 0, last_login = ? WHERE id = ?", (now, u["id"]))
        self.db.run("INSERT INTO sessions(token_hash, user_id, created_at, last_seen) VALUES(?,?,?,?)", (sec.token_hash(token), u["id"], now, now))
        self.db.audit(dict(u), "Đăng nhập", "", ip)
        return jresp({"user": self._public_user(u)}, headers=[self._cookie(token, SESSION_MAX)])

    def logout(self, data, ctx):
        if ctx["token"]:
            self.db.run("DELETE FROM sessions WHERE token_hash = ?", (sec.token_hash(ctx["token"]),))
            self.db.audit(ctx["user"], "Đăng xuất", "", ctx["ip"])
        return jresp({"ok": True}, headers=[self._cookie("", 0)])

    def me(self, data, ctx):
        return jresp({"user": self._public_user(ctx["user"]) if ctx["user"] else None})

    def change_password(self, data, ctx):
        u = ctx["user"]
        if not sec.verify_password(str(data.get("current", "")), u["pw_hash"]):
            raise ApiError(400, "Mật khẩu hiện tại không đúng.")
        new = data.get("new", "")
        problem = sec.password_problem(new)
        if problem:
            raise ApiError(400, problem)
        self.db.run("UPDATE users SET pw_hash = ? WHERE id = ?", (sec.hash_password(new), u["id"]))
        self.db.run("DELETE FROM sessions WHERE user_id = ? AND token_hash != ?", (u["id"], sec.token_hash(ctx["token"])))
        self.db.audit(u, "Đổi mật khẩu", "Đăng xuất các phiên khác", ctx["ip"])
        return jresp({"ok": True})

    # ================= Dữ liệu =================
    def _state_payload(self):
        hist = {}
        for h in self.db.q("SELECT pid, text, at FROM history ORDER BY at DESC, id DESC"):
            hist.setdefault(h["pid"], []).append({"t": h["at"], "text": h["text"]})
        return {
            "rev": self.db.rev(),
            "reports": self.db.reports(),
            "review": {r["det_key"]: {"decision": r["decision"], "cls": r["cls"]} for r in self.db.q("SELECT * FROM review")},
            "status": {r["pid"]: r["status"] for r in self.db.q("SELECT pid, status FROM status")},
            "history": hist,
            "cfg": self.db.config(),
            "notifications": [{"id": n["id"], "title": n["title"], "body": n["body"], "level": n["level"], "scope": json.loads(n["scope"]),
                               "sender": n["sender"], "t": n["at"]} for n in self.db.q("SELECT * FROM notifications ORDER BY at DESC, id DESC LIMIT 100")],
        }

    def state(self, data, ctx):
        since = ctx["query"].get("since", [""])[0]
        rev = self.db.rev()
        if since.isdigit() and int(since) == rev:
            return jresp({"rev": rev, "unchanged": True})
        return jresp(self._state_payload())

    def public_state(self, data, ctx):
        """Cho app người dân: không có ảnh, không có mã xe; ảnh chỉ có cho các ảnh mẫu dùng làm camera giả lập."""
        since = ctx["query"].get("since", [""])[0]
        rev = self.db.rev()
        if since.isdigit() and int(since) == rev:
            return jresp({"rev": rev, "unchanged": True})
        p = self._state_payload()
        p["reports"] = [{k: v for k, v in r.items() if k not in ("image", "image_url", "vehicle_id")} | ({"image": r["image"]} if r["report_id"] in self.samples else {})
                        for r in p["reports"]]
        p["history"] = {}
        for n in p["notifications"]:
            n.pop("sender", None)  # app người dân không cần biết ai gửi
        p["samples"] = sorted(self.samples)
        return jresp(p)

    def _det_exists(self, key):
        m = re.fullmatch(r"(.+)#(\d+)", key or "")
        if not m:
            return False
        row = self.db.one("SELECT data FROM reports WHERE report_id = ?", (m.group(1),))
        return bool(row) and int(m.group(2)) < len(json.loads(row["data"])["detections"])

    def review(self, data, ctx):
        items = data.get("items")
        if not isinstance(items, list) or not 1 <= len(items) <= 200:
            raise ApiError(400, "Cần từ 1 đến 200 phát hiện.")
        for it in items:
            if not isinstance(it, dict) or not self._det_exists(it.get("key")):
                raise ApiError(400, "Có phát hiện không tồn tại.")
            if it.get("decision") not in (None, "accept", "reject") or it.get("cls") not in (None, *CLASSES):
                raise ApiError(400, "Quyết định hoặc loại không hợp lệ.")
        now, uid = time.time(), ctx["user"]["id"]
        with self.db.tx() as c:
            for it in items:
                if it.get("decision") is None and it.get("cls") is None:
                    c.execute("DELETE FROM review WHERE det_key = ?", (it["key"],))
                else:
                    c.execute("INSERT INTO review(det_key, decision, cls, user_id, at) VALUES(?,?,?,?,?) ON CONFLICT(det_key) DO UPDATE SET decision = excluded.decision, cls = excluded.cls, user_id = excluded.user_id, at = excluded.at",
                              (it["key"], it.get("decision"), it.get("cls"), uid, now))
        counts = {}
        for it in items:
            label = {"accept": "Nhận", "reject": "Loại", None: "Đổi loại" if it.get("cls") else "Hoàn tác"}[it.get("decision")]
            counts[label] = counts.get(label, 0) + 1
        self.db.audit(ctx["user"], "Duyệt báo cáo", ", ".join(f"{k} {v} phát hiện" for k, v in counts.items()), ctx["ip"])
        return jresp({"rev": self.db.rev()})

    def status(self, data, ctx):
        items = data.get("items")
        if not isinstance(items, list) or not 1 <= len(items) <= 200:
            raise ApiError(400, "Cần từ 1 đến 200 vị trí.")
        for it in items:
            if not isinstance(it, dict) or not PID_RE.match(str(it.get("pid", ""))):
                raise ApiError(400, "Mã vị trí không hợp lệ.")
            if it.get("status") not in (None, *STATUSES) or it.get("prev") not in (None, *STATUSES):
                raise ApiError(400, "Trạng thái không hợp lệ.")
        now, u = time.time(), ctx["user"]
        with self.db.tx() as c:
            for it in items:
                if it.get("status") is None:
                    c.execute("DELETE FROM status WHERE pid = ?", (it["pid"],))
                    c.execute("DELETE FROM history WHERE id = (SELECT id FROM history WHERE pid = ? ORDER BY at DESC, id DESC LIMIT 1)", (it["pid"],))
                    continue
                c.execute("INSERT INTO status(pid, status, user_id, at) VALUES(?,?,?,?) ON CONFLICT(pid) DO UPDATE SET status = excluded.status, user_id = excluded.user_id, at = excluded.at",
                          (it["pid"], it["status"], u["id"], now))
                prev = STATUSES.get(it.get("prev"), "?")
                c.execute("INSERT INTO history(pid, text, at) VALUES(?,?,?)",
                          (it["pid"], f"{prev} → {STATUSES[it['status']]} · {sec.ROLES[u['role']]} {u['name']}", now))
        restored = [it["pid"] for it in items if it.get("status") is None]
        changed = [f"{it['pid']}: {STATUSES[it['status']]}" for it in items if it.get("status")]
        self.db.audit(u, "Đổi trạng thái", "; ".join(changed + ([f"Hoàn tác {', '.join(restored)}"] if restored else [])), ctx["ip"])
        return jresp({"rev": self.db.rev()})

    def put_config(self, data, ctx):
        cfg = data.get("cfg")
        clean = validate_config(cfg)
        old = self.db.config()
        changes = diff_config(old, clean)
        if not changes:
            return jresp({"rev": self.db.rev(), "changes": []})
        with self.db.tx() as c:
            c.execute("INSERT INTO config(id, data) VALUES(1, ?) ON CONFLICT(id) DO UPDATE SET data = excluded.data", (json.dumps(clean),))
        self.db.audit(ctx["user"], "Lưu cấu hình", "; ".join(changes), ctx["ip"])
        return jresp({"rev": self.db.rev(), "changes": changes})

    def log(self, data, ctx):
        rows = self.db.q("SELECT at, username, role, action, detail FROM audit_log ORDER BY id DESC LIMIT 300")
        return jresp({"log": [{"t": r["at"], "who": (sec.ROLES.get(r["role"], "") + " " + (r["username"] or "")).strip() or "Hệ thống",
                               "text": r["action"] + (": " + r["detail"] if r["detail"] else "")} for r in rows]})

    # ================= Người dùng (C3) =================
    def list_users(self, data, ctx):
        now = time.time()
        rows = self.db.q("SELECT id, username, name, role, active, locked_until, created_at, last_login FROM users ORDER BY role, username")
        return jresp({"users": [{"id": r["id"], "username": r["username"], "name": r["name"], "role": r["role"], "active": bool(r["active"]),
                                 "lockedMinutes": int((r["locked_until"] - now) // 60) + 1 if r["locked_until"] > now else 0,
                                 "created": r["created_at"], "lastLogin": r["last_login"]} for r in rows],
                      "roles": sec.ROLES})

    def _active_admins(self, excluding=None):
        return self.db.one("SELECT COUNT(*) n FROM users WHERE role = 'quan_tri' AND active = 1 AND id != ?", (excluding or -1,))["n"]

    def create_user(self, data, ctx):
        username = str(data.get("username", "")).strip().lower()
        name = str(data.get("name", "")).strip()
        role = data.get("role")
        if not sec.USERNAME_RE.match(username):
            raise ApiError(400, "Tên đăng nhập 3–32 ký tự, chỉ gồm chữ thường không dấu, số, dấu chấm, gạch dưới, gạch ngang.")
        if not 2 <= len(name) <= 80:
            raise ApiError(400, "Họ tên cần từ 2 đến 80 ký tự.")
        if role not in sec.ROLES:
            raise ApiError(400, "Vai trò không hợp lệ.")
        problem = sec.password_problem(data.get("password", ""))
        if problem:
            raise ApiError(400, problem)
        if self.db.one("SELECT 1 FROM users WHERE username = ?", (username,)):
            raise ApiError(409, "Tên đăng nhập đã tồn tại.")
        self.db.run("INSERT INTO users(username, name, role, pw_hash, created_at) VALUES(?,?,?,?,?)",
                    (username, name, role, sec.hash_password(data["password"]), time.time()))
        self.db.audit(ctx["user"], "Tạo tài khoản", f"{username} ({sec.ROLES[role]})", ctx["ip"])
        return jresp({"ok": True}, 201)

    def update_user(self, data, ctx, uid):
        target = self.db.one("SELECT * FROM users WHERE id = ?", (uid,))
        if not target:
            raise ApiError(404, "Không tìm thấy tài khoản.")
        me = ctx["user"]
        sets, notes, kill_sessions = [], [], False
        if "name" in data:
            name = str(data["name"]).strip()
            if not 2 <= len(name) <= 80:
                raise ApiError(400, "Họ tên cần từ 2 đến 80 ký tự.")
            sets.append(("name", name)); notes.append("đổi họ tên")
        if "role" in data and data["role"] != target["role"]:
            if data["role"] not in sec.ROLES:
                raise ApiError(400, "Vai trò không hợp lệ.")
            if uid == me["id"]:
                raise ApiError(400, "Bạn không thể tự đổi vai trò của chính mình.")
            if target["role"] == "quan_tri" and target["active"] and self._active_admins(excluding=uid) == 0:
                raise ApiError(400, "Hệ thống cần ít nhất một Quản trị đang hoạt động.")
            sets.append(("role", data["role"])); notes.append(f"vai trò → {sec.ROLES[data['role']]}"); kill_sessions = True
        if "active" in data and bool(data["active"]) != bool(target["active"]):
            if uid == me["id"]:
                raise ApiError(400, "Bạn không thể tự khoá tài khoản của chính mình.")
            if not data["active"] and target["role"] == "quan_tri" and self._active_admins(excluding=uid) == 0:
                raise ApiError(400, "Hệ thống cần ít nhất một Quản trị đang hoạt động.")
            sets.append(("active", 1 if data["active"] else 0)); notes.append("mở khoá" if data["active"] else "khoá tài khoản")
            kill_sessions = kill_sessions or not data["active"]
        if data.get("unlock"):
            sets += [("failed", 0), ("locked_until", 0)]; notes.append("gỡ khoá tạm")
        if "password" in data:
            problem = sec.password_problem(data["password"])
            if problem:
                raise ApiError(400, problem)
            sets.append(("pw_hash", sec.hash_password(data["password"]))); notes.append("đặt lại mật khẩu"); kill_sessions = True
        if not sets:
            return jresp({"ok": True})
        self.db.run("UPDATE users SET " + ", ".join(f"{k} = ?" for k, _ in sets) + " WHERE id = ?", [v for _, v in sets] + [uid])
        if kill_sessions:
            self.db.run("DELETE FROM sessions WHERE user_id = ?", (uid,))
        self.db.audit(me, "Sửa tài khoản", f"{target['username']}: " + ", ".join(notes), ctx["ip"])
        return jresp({"ok": True})

    # ================= Thông báo cho app (C4) =================
    def send_notification(self, data, ctx):
        title, body, level = str(data.get("title", "")).strip(), str(data.get("body", "")).strip(), data.get("level")
        scope = data.get("scope") or {}
        if not 4 <= len(title) <= 80:
            raise ApiError(400, "Tiêu đề cần từ 4 đến 80 ký tự.")
        if not 10 <= len(body) <= 400:
            raise ApiError(400, "Nội dung cần từ 10 đến 400 ký tự.")
        if level not in ("info", "warning"):
            raise ApiError(400, "Mức thông báo không hợp lệ.")
        if scope.get("all") is True:
            scope = {"all": True}
        else:
            names = scope.get("districts")
            if not isinstance(names, list) or not names or len(names) > 30 or any(n not in DISTRICT_NAMES for n in names):
                raise ApiError(400, "Chọn toàn TP.HCM hoặc ít nhất một quận/huyện hợp lệ.")
            scope = {"districts": sorted(set(names))}
        u = ctx["user"]
        with self.db.tx() as c:
            c.execute("INSERT INTO notifications(title, body, level, scope, sender, at) VALUES(?,?,?,?,?,?)",
                      (title, body, level, json.dumps(scope, ensure_ascii=False), f"{sec.ROLES[u['role']]} {u['name']}", time.time()))
        where = "toàn TP.HCM" if scope.get("all") else ", ".join(scope["districts"])
        self.db.audit(u, "Gửi thông báo", f"\"{title}\" tới {where}", ctx["ip"])
        return jresp({"ok": True, "rev": self.db.rev()}, 201)

    # ================= Báo cáo từ app người dân =================
    def _public_samples(self):
        out = []
        for r in self.db.reports():
            if len(out) < 6 and any(d["class_name"] == "pothole" for d in r["detections"]):
                out.append(r["report_id"])
        return set(out)

    def _add_report(self, base, lat, lng, vehicle, source, keep_conf):
        now = time.time()
        rid = f"{source}-{int(now * 1000):x}-{random.randrange(16 ** 4):04x}"
        dets = []
        for d in base["detections"]:
            c = d["confidence"] if keep_conf else round(0.3 + random.random() * 0.65, 2)
            dets.append({"class_id": d["class_id"], "class_name": d["class_name"], "confidence": c, "bbox": d["bbox"],
                         "area_ratio": d["area_ratio"], "severity": d["severity"], "score": c})
        r = {"report_id": rid, "vehicle_id": vehicle, "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S", time.localtime(now)),
             "lat": lat, "lng": lng, "image": base["image"], "status": "cho_xac_minh", "is_simulated": True, "source": source, "detections": dets}
        with self.db.tx() as c:
            c.execute("INSERT INTO reports(report_id, data, source, created_at) VALUES(?,?,?,?)", (rid, json.dumps(r, ensure_ascii=False), source, now))
        return r

    def citizen_report(self, data, ctx):
        ip = ctx["ip"]
        if self._rate(self.ip_reports, ip, 12, 60):
            raise ApiError(429, "Bạn gửi quá nhiều báo cáo trong một phút. Thử lại sau.")
        base_id, device = data.get("base"), str(data.get("device", ""))
        try:
            lat, lng = float(data.get("lat")), float(data.get("lng"))
        except (TypeError, ValueError):
            raise ApiError(400, "Thiếu vị trí GPS.")
        if base_id not in self.samples:
            raise ApiError(400, "Ảnh không hợp lệ.")
        if not (HCMC_BBOX[0] <= lat <= HCMC_BBOX[2] and HCMC_BBOX[1] <= lng <= HCMC_BBOX[3]):
            raise ApiError(400, "Vị trí nằm ngoài khu vực TP.HCM.")
        if not DEVICE_RE.match(device):
            raise ApiError(400, "Mã thiết bị không hợp lệ.")
        base = json.loads(self.db.one("SELECT data FROM reports WHERE report_id = ?", (base_id,))["data"])
        self._hit(self.ip_reports, ip)
        r = self._add_report(base, lat, lng, "Ẩn danh " + device, "app", keep_conf=True)
        self.db.audit(None, "Người dân gửi báo cáo", f"{r['report_id']} · thiết bị {device}", ip)
        return jresp({"ok": True, "report_id": r["report_id"], "rev": self.db.rev()}, 201)

    def _simulate(self, interval):
        """Giả lập xe khác gửi báo cáo, để dashboard thấy dữ liệu tự cập nhật."""
        seeds = [r for r in self.db.reports() if not r["report_id"].startswith(("sim-", "app-"))]
        n = 0
        while not self.sim_stop.wait(interval) and n < 500:
            base = random.choice(seeds)
            near = random.random() < 0.7
            j = 0.00012 if near else 0.012
            self._add_report(base, base["lat"] + (random.random() - .5) * j, base["lng"] + (random.random() - .5) * j,
                             f"XE-0{random.randint(10, 17)}", "sim", keep_conf=False)
            n += 1

    # ================= Tệp tĩnh =================
    def _static(self, path, headers):
        if path in ("/", "/demo/prototype"):
            return Response(302, b"", headers=[("Location", "/demo/prototype/")])
        if path == "/demo/demovideo.mp4":  # video mẫu cho màn A4
            return Response(200, (ROOT / "demo" / "demovideo.mp4").read_bytes(), "video/mp4", [("Cache-Control", "max-age=3600")])
        if path == "/demo/prototype/data.js":  # thay bản demo bằng cấu hình rỗng: dữ liệu lấy qua API
            js = "window.SRE_SERVER = true;\nwindow.SRE_DATA = " + json.dumps({"reports": [], "config": default_config()}) + ";\n"
            return Response(200, js.encode("utf-8"), "application/javascript; charset=utf-8", [("Cache-Control", "no-store")])
        for prefix, folder in STATIC.items():
            if path.startswith(prefix):
                rel = path[len(prefix):] or "index.html"
                target = (folder / rel).resolve()
                if folder.resolve() not in target.parents or not target.is_file():
                    break
                if prefix == "/data/raw/images/" and not self._image_allowed(target.name, headers):
                    return jresp({"error": "Bạn cần đăng nhập để xem ảnh."}, 401)
                ctype = mimetypes.guess_type(target.name)[0] or "application/octet-stream"
                if ctype.startswith("text/") or ctype in ("application/javascript", "application/json"):
                    ctype += "; charset=utf-8"
                hdrs = [("Cache-Control", "no-cache")]
                if ctype.startswith("text/html"):
                    hdrs.append(("Content-Security-Policy", CSP))
                return Response(200, target.read_bytes(), ctype, hdrs)
        return jresp({"error": "Không tìm thấy."}, 404)

    def _image_allowed(self, name, headers):
        user, _ = self._session(headers)
        if user:
            return True
        sample_images = {json.loads(r["data"])["image"] for r in self.db.q("SELECT data FROM reports WHERE report_id IN (%s)" % ",".join("?" * len(self.samples)), tuple(self.samples))}
        return name in sample_images


def validate_config(cfg) -> dict:
    def num(v, lo, hi, name, integer=False):
        if isinstance(v, bool) or not isinstance(v, (int, float)) or not lo <= v <= hi or (integer and int(v) != v):
            raise ApiError(400, f"{name} phải là {'số nguyên' if integer else 'số'} trong khoảng {lo}–{hi}.")
        return int(v) if integer else float(v)

    if not isinstance(cfg, dict):
        raise ApiError(400, "Thiếu cấu hình.")
    out = {
        "accept": num(cfg.get("accept"), 0, 1, "Ngưỡng nhận"),
        "review": num(cfg.get("review"), 0, 1, "Ngưỡng chờ duyệt"),
        "min_sightings": num(cfg.get("min_sightings"), 1, 20, "Số lần thấy tối thiểu", True),
        "radius_m": num(cfg.get("radius_m"), 1, 200, "Bán kính gộp"),
        "thresholds": {}, "weights": {}, "sevFactor": {},
    }
    if not out["review"] < out["accept"]:
        raise ApiError(400, "Ngưỡng chờ duyệt phải nhỏ hơn ngưỡng nhận.")
    for cls in ("pothole", "crack", "manhole"):
        t = (cfg.get("thresholds") or {}).get(cls)
        if not isinstance(t, list) or len(t) != 2:
            raise ApiError(400, f"Thiếu ngưỡng mức độ của {cls}.")
        a, b = num(t[0], 0, 1, "Ngưỡng mức độ"), num(t[1], 0, 1, "Ngưỡng mức độ")
        if not 0 < a < b:
            raise ApiError(400, "Ngưỡng Nhẹ/Trung bình phải nhỏ hơn ngưỡng Trung bình/Nặng.")
        out["thresholds"][cls] = [a, b]
        out["weights"][cls] = num((cfg.get("weights") or {}).get(cls), 0, 5, "Trọng số")
    if out["weights"]["manhole"] != 0:
        raise ApiError(400, "Trọng số nắp cống phải bằng 0 vì nắp cống không phải hư hỏng.")
    for k in ("1", "2", "3"):
        out["sevFactor"][k] = num((cfg.get("sevFactor") or {}).get(k), 0, 2, "Hệ số mức độ")
    return out


def diff_config(old, new, prefix=""):
    out = []
    for k, v in new.items():
        o = old.get(k) if isinstance(old, dict) else None
        if isinstance(v, dict):
            out += diff_config(o or {}, v, f"{prefix}{k}.")
        elif v != o:
            out.append(f"{prefix}{k}: {o} → {v}")
    return out


class Handler(BaseHTTPRequestHandler):
    app: App = None
    server_version = "SmartRoadEyes"
    sys_version = ""

    def _serve(self):
        length = int(self.headers.get("Content-Length") or 0)
        if length > MAX_BODY:
            self.send_error(413)
            return
        body = self.rfile.read(length) if length else b""
        headers = {k.lower(): v for k, v in self.headers.items()}
        resp = self.app.handle(self.command, self.path, headers, body, self.client_address[0])
        self.send_response(resp.status)
        self.send_header("Content-Type", resp.ctype)
        self.send_header("Content-Length", str(len(resp.body)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "same-origin")
        self.send_header("X-Frame-Options", "DENY")
        for k, v in resp.headers:
            self.send_header(k, v)
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(resp.body)

    do_GET = do_POST = do_PUT = do_PATCH = do_HEAD = _serve

    def log_message(self, fmt, *args):  # ẩn mật khẩu: không ghi body, chỉ dòng yêu cầu
        if "/api/state" in self.path or "/api/public/state" in self.path:
            return
        super().log_message(fmt, *args)


PUBLIC_NAME = "smartroadeyes.localhost"  # trình duyệt tự trỏ *.localhost về máy này, không cần sửa hosts


def serve(host="127.0.0.1", port=8000, db_path=None, simulate=True, secure_cookie=False, open_browser=False):
    from .db import DEFAULT_DB
    app = App(Database(db_path or DEFAULT_DB), simulate=simulate, secure_cookie=secure_cookie)
    app.canonical = PUBLIC_NAME + ("" if port == 80 else f":{port}")
    Handler.app = app
    httpd = ThreadingHTTPServer((host, port), Handler)
    url = f"http://{app.canonical}/"
    print(f"Smart Road Eyes đang chạy: {url}  (Ctrl+C để dừng)")
    print(f"Nếu trình duyệt không mở được tên trên, dùng http://127.0.0.1:{port}/")
    if open_browser:
        import webbrowser
        threading.Timer(1.0, lambda: webbrowser.open(url)).start()
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        httpd.server_close()
