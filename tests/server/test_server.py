"""Kiểm thử đăng nhập, phiên và phân quyền ở máy chủ.

Chạy (từ thư mục road_damage_project):
    python -m unittest discover -s tests/server -t .
"""
import json
import time
import unittest

from server import security as sec
from server.app import App, LOCK_AFTER
from server.db import Database

PW = {"admin": "Admin-pass-123", "coord": "Coord-pass-123", "viewer": "Viewer-pass-123"}


class Client:
    """Gọi App.handle như trình duyệt: giữ cookie, gửi header chống CSRF."""

    def __init__(self, app, ip="127.0.0.1"):
        self.app, self.ip, self.cookie = app, ip, ""

    def req(self, method, path, body=None, csrf=True, origin=None):
        headers = {"host": "127.0.0.1:8000"}
        if self.cookie:
            headers["cookie"] = self.cookie
        if csrf:
            headers["x-sre-request"] = "1"
        if origin:
            headers["origin"] = origin
        raw = json.dumps(body).encode() if body is not None else b""
        r = self.app.handle(method, path, headers, raw, self.ip)
        for k, v in r.headers:
            if k == "Set-Cookie":
                self.cookie = v.split(";")[0] if "Max-Age=0" not in v else ""
                self.last_cookie_header = v
        try:
            r.json = json.loads(r.body.decode() or "null")
        except (UnicodeDecodeError, json.JSONDecodeError):
            r.json = None
        return r

    def login(self, username, password):
        return self.req("POST", "/api/auth/login", {"username": username, "password": password})


def make_app():
    db = Database(":memory:")
    app = App(db, simulate=False)
    for username, role in (("admin", "quan_tri"), ("coord", "dieu_phoi"), ("viewer", "nguoi_xem")):
        db.run("INSERT INTO users(username, name, role, pw_hash, created_at) VALUES(?,?,?,?,?)",
               (username, username.title(), role, sec.hash_password(PW[username]), time.time()))
    return app


class PasswordTests(unittest.TestCase):
    def test_hash_and_verify(self):
        h = sec.hash_password("Mot-mat-khau-1")
        self.assertTrue(h.startswith("scrypt$"))
        self.assertTrue(sec.verify_password("Mot-mat-khau-1", h))
        self.assertFalse(sec.verify_password("mot-mat-khau-1", h))
        self.assertNotEqual(h, sec.hash_password("Mot-mat-khau-1"))  # muối khác nhau

    def test_password_policy(self):
        self.assertIsNotNone(sec.password_problem("ngan1"))
        self.assertIsNotNone(sec.password_problem("chicochuthoi"))
        self.assertIsNone(sec.password_problem("du-dai-va-co-so-9"))


class AuthTests(unittest.TestCase):
    def setUp(self):
        self.app = make_app()
        self.c = Client(self.app)

    def test_login_sets_httponly_strict_cookie(self):
        r = self.c.login("admin", PW["admin"])
        self.assertEqual(r.status, 200)
        self.assertIn("HttpOnly", self.c.last_cookie_header)
        self.assertIn("SameSite=Strict", self.c.last_cookie_header)
        self.assertEqual(self.c.req("GET", "/api/auth/me").json["user"]["role"], "quan_tri")

    def test_wrong_password_and_unknown_user_same_message(self):
        a = self.c.login("admin", "sai-mat-khau-1")
        b = self.c.login("khongton", "sai-mat-khau-1")
        self.assertEqual((a.status, b.status), (401, 401))
        self.assertEqual(a.json["error"], b.json["error"])

    def test_lockout_after_repeated_failures(self):
        for _ in range(LOCK_AFTER):
            self.c.login("coord", "sai-mat-khau-1")
        r = self.c.login("coord", PW["coord"])
        self.assertEqual(r.status, 429)

    def test_inactive_user_cannot_login(self):
        self.app.db.run("UPDATE users SET active = 0 WHERE username = 'viewer'")
        self.assertEqual(self.c.login("viewer", PW["viewer"]).status, 403)

    def test_logout_invalidates_session(self):
        self.c.login("admin", PW["admin"])
        stolen = self.c.cookie
        self.c.req("POST", "/api/auth/logout")
        other = Client(self.app); other.cookie = stolen
        self.assertEqual(other.req("GET", "/api/state").status, 401)

    def test_csrf_header_required_and_origin_checked(self):
        self.c.login("coord", PW["coord"])
        self.assertEqual(self.c.req("POST", "/api/status", {"items": [{"pid": "P-0001", "status": "da_xac_minh"}]}, csrf=False).status, 403)
        self.assertEqual(self.c.req("POST", "/api/status", {"items": [{"pid": "P-0001", "status": "da_xac_minh"}]}, origin="http://evil.example").status, 403)

    def test_change_password_kills_other_sessions(self):
        self.c.login("coord", PW["coord"])
        other = Client(self.app); other.login("coord", PW["coord"])
        r = self.c.req("POST", "/api/auth/password", {"current": PW["coord"], "new": "Mat-khau-moi-2"})
        self.assertEqual(r.status, 200)
        self.assertEqual(other.req("GET", "/api/state").status, 401)
        self.assertEqual(self.c.req("GET", "/api/state").status, 200)

    def test_expired_session_rejected(self):
        self.c.login("admin", PW["admin"])
        self.app.db.run("UPDATE sessions SET last_seen = last_seen - 3 * 3600")
        self.assertEqual(self.c.req("GET", "/api/state").status, 401)


class RbacTests(unittest.TestCase):
    def setUp(self):
        self.app = make_app()
        self.key = self.app.db.reports()[0]["report_id"] + "#0"

    def as_(self, who):
        c = Client(self.app)
        c.login(who, PW[who])
        return c

    def test_anonymous_gets_401(self):
        c = Client(self.app)
        for m, p in (("GET", "/api/state"), ("GET", "/api/log"), ("GET", "/api/users")):
            self.assertEqual(c.req(m, p).status, 401, p)

    def test_viewer_is_read_only(self):
        c = self.as_("viewer")
        self.assertEqual(c.req("GET", "/api/state").status, 200)
        self.assertEqual(c.req("POST", "/api/review", {"items": [{"key": self.key, "decision": "accept"}]}).status, 403)
        self.assertEqual(c.req("POST", "/api/status", {"items": [{"pid": "P-0001", "status": "da_xac_minh"}]}).status, 403)
        self.assertEqual(c.req("PUT", "/api/config", {"cfg": self.app.db.config()}).status, 403)
        self.assertEqual(c.req("GET", "/api/users").status, 403)
        self.assertEqual(c.req("GET", "/api/log").status, 403)

    def test_coordinator_reviews_but_cannot_configure(self):
        c = self.as_("coord")
        self.assertEqual(c.req("POST", "/api/review", {"items": [{"key": self.key, "decision": "accept"}]}).status, 200)
        self.assertEqual(c.req("POST", "/api/status", {"items": [{"pid": "P-0001", "status": "da_xac_minh", "prev": "cho_xac_minh"}]}).status, 200)
        self.assertEqual(c.req("PUT", "/api/config", {"cfg": self.app.db.config()}).status, 403)
        self.assertEqual(c.req("GET", "/api/users").status, 403)
        state = c.req("GET", "/api/state").json
        self.assertEqual(state["review"][self.key]["decision"], "accept")
        self.assertEqual(state["status"]["P-0001"], "da_xac_minh")

    def test_denied_attempt_is_audited(self):
        self.as_("viewer").req("PUT", "/api/config", {"cfg": self.app.db.config()})
        log = self.as_("admin").req("GET", "/api/log").json["log"]
        self.assertTrue(any("Bị từ chối" in e["text"] for e in log))

    def test_admin_config_validated_server_side(self):
        c = self.as_("admin")
        cfg = self.app.db.config()
        cfg["accept"] = 0.6
        r = c.req("PUT", "/api/config", {"cfg": cfg})
        self.assertEqual(r.status, 200)
        self.assertEqual(self.app.db.config()["accept"], 0.6)
        bad = dict(cfg, review=0.7)
        self.assertEqual(c.req("PUT", "/api/config", {"cfg": bad}).status, 400)
        bad = json.loads(json.dumps(cfg)); bad["weights"]["manhole"] = 1
        self.assertEqual(c.req("PUT", "/api/config", {"cfg": bad}).status, 400)

    def test_review_rejects_unknown_detection(self):
        c = self.as_("coord")
        self.assertEqual(c.req("POST", "/api/review", {"items": [{"key": "khong-co#0", "decision": "accept"}]}).status, 400)
        self.assertEqual(c.req("POST", "/api/review", {"items": [{"key": self.key, "decision": "xoa-het"}]}).status, 400)


class UserAdminTests(unittest.TestCase):
    def setUp(self):
        self.app = make_app()
        self.admin = Client(self.app)
        self.admin.login("admin", PW["admin"])

    def uid(self, username):
        return self.app.db.one("SELECT id FROM users WHERE username = ?", (username,))["id"]

    def test_create_user_and_login(self):
        r = self.admin.req("POST", "/api/users", {"username": "moi.nguoi", "name": "Người Mới", "role": "dieu_phoi", "password": "Mat-khau-dai-1"})
        self.assertEqual(r.status, 201)
        self.assertEqual(Client(self.app).login("moi.nguoi", "Mat-khau-dai-1").status, 200)
        self.assertEqual(self.admin.req("POST", "/api/users", {"username": "moi.nguoi", "name": "X Y", "role": "dieu_phoi", "password": "Mat-khau-dai-1"}).status, 409)
        self.assertEqual(self.admin.req("POST", "/api/users", {"username": "a", "name": "X Y", "role": "dieu_phoi", "password": "Mat-khau-dai-1"}).status, 400)
        self.assertEqual(self.admin.req("POST", "/api/users", {"username": "role.bay", "name": "X Y", "role": "superuser", "password": "Mat-khau-dai-1"}).status, 400)

    def test_cannot_demote_or_lock_self_or_last_admin(self):
        me = self.uid("admin")
        self.assertEqual(self.admin.req("PATCH", f"/api/users/{me}", {"role": "nguoi_xem"}).status, 400)
        self.assertEqual(self.admin.req("PATCH", f"/api/users/{me}", {"active": False}).status, 400)

    def test_role_change_takes_effect_and_logs_out(self):
        viewer = Client(self.app); viewer.login("viewer", PW["viewer"])
        self.assertEqual(self.admin.req("PATCH", f"/api/users/{self.uid('viewer')}", {"role": "dieu_phoi"}).status, 200)
        self.assertEqual(viewer.req("GET", "/api/state").status, 401)  # phiên cũ bị huỷ
        viewer.login("viewer", PW["viewer"])
        key = self.app.db.reports()[0]["report_id"] + "#0"
        self.assertEqual(viewer.req("POST", "/api/review", {"items": [{"key": key, "decision": "reject"}]}).status, 200)

    def test_lock_user_kills_sessions(self):
        coord = Client(self.app); coord.login("coord", PW["coord"])
        self.admin.req("PATCH", f"/api/users/{self.uid('coord')}", {"active": False})
        self.assertEqual(coord.req("GET", "/api/state").status, 401)

    def test_user_list_has_no_password_hashes(self):
        body = self.admin.req("GET", "/api/users").body.decode()
        self.assertNotIn("scrypt$", body)
        self.assertNotIn("pw_hash", body)


class PublicAndStaticTests(unittest.TestCase):
    def setUp(self):
        self.app = make_app()
        self.c = Client(self.app)

    def test_public_state_strips_private_fields(self):
        st = self.c.req("GET", "/api/public/state").json
        self.assertTrue(st["reports"])
        self.assertFalse(any("vehicle_id" in r for r in st["reports"]))
        with_img = [r for r in st["reports"] if "image" in r]
        self.assertEqual({r["report_id"] for r in with_img}, set(st["samples"]))

    def test_images_need_login_except_camera_samples(self):
        reports = self.app.db.reports()
        sample = next(r for r in reports if r["report_id"] in self.app.samples)["image"]
        private = next(r["image"] for r in reports if r["image"] != sample and r["report_id"] not in self.app.samples
                       and r["image"] not in {x["image"] for x in reports if x["report_id"] in self.app.samples})
        self.assertEqual(self.c.req("GET", "/data/raw/images/" + sample).status, 200)
        self.assertEqual(self.c.req("GET", "/data/raw/images/" + private).status, 401)
        self.c.login("viewer", PW["viewer"])
        self.assertEqual(self.c.req("GET", "/data/raw/images/" + private).status, 200)

    def test_citizen_report_validation(self):
        base = sorted(self.app.samples)[0]
        ok = self.c.req("POST", "/api/reports", {"base": base, "lat": 10.78, "lng": 106.70, "device": "TB-1A2B"})
        self.assertEqual(ok.status, 201)
        self.assertEqual(self.c.req("POST", "/api/reports", {"base": "khong-co", "lat": 10.78, "lng": 106.70, "device": "TB-1A2B"}).status, 400)
        self.assertEqual(self.c.req("POST", "/api/reports", {"base": base, "lat": 21.0, "lng": 105.8, "device": "TB-1A2B"}).status, 400)
        self.assertEqual(self.c.req("POST", "/api/reports", {"base": base, "lat": 10.78, "lng": 106.70, "device": "TB-1A2B"}, csrf=False).status, 403)

    def test_static_files_and_traversal(self):
        self.assertEqual(self.c.req("GET", "/demo/prototype/index.html").status, 200)
        data_js = self.c.req("GET", "/demo/prototype/data.js").body.decode()
        self.assertIn("SRE_SERVER = true", data_js)
        self.assertNotIn("vehicle_id", data_js)
        self.assertEqual(self.c.req("GET", "/demo/prototype/../../server/instance/sre.sqlite3").status, 404)
        self.assertEqual(self.c.req("GET", "/server/app.py").status, 404)


class NotificationTests(unittest.TestCase):
    def setUp(self):
        self.app = make_app()

    def as_(self, who):
        c = Client(self.app); c.login(who, PW[who]); return c

    def test_send_requires_notify_permission(self):
        msg = {"title": "Đang sửa đường", "body": "Đoạn đường đang được sửa, đi chậm và chú ý biển báo.", "level": "warning", "scope": {"districts": ["Quận 7"]}}
        self.assertEqual(self.as_("viewer").req("POST", "/api/notifications", msg).status, 403)
        self.assertEqual(Client(self.app).req("POST", "/api/notifications", msg).status, 401)
        self.assertEqual(self.as_("coord").req("POST", "/api/notifications", msg).status, 201)
        pub = Client(self.app).req("GET", "/api/public/state").json["notifications"]
        self.assertEqual(pub[0]["scope"], {"districts": ["Quận 7"]})
        self.assertNotIn("sender", pub[0])

    def test_notification_validation(self):
        c = self.as_("admin")
        base = {"title": "Thông báo thử", "body": "Nội dung đủ dài để gửi đi.", "level": "info", "scope": {"all": True}}
        self.assertEqual(c.req("POST", "/api/notifications", base).status, 201)
        self.assertEqual(c.req("POST", "/api/notifications", dict(base, title="ab")).status, 400)
        self.assertEqual(c.req("POST", "/api/notifications", dict(base, level="khan")).status, 400)
        self.assertEqual(c.req("POST", "/api/notifications", dict(base, scope={"districts": ["Quận 99"]})).status, 400)
        self.assertEqual(c.req("POST", "/api/notifications", dict(base, scope={})).status, 400)


if __name__ == "__main__":
    unittest.main()
