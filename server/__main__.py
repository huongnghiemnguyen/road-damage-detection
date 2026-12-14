"""Dòng lệnh máy chủ Smart Road Eyes.

    python -m server init                  # tạo CSDL, nạp báo cáo mẫu, tạo 3 tài khoản ban đầu (mật khẩu ngẫu nhiên)
    python -m server run [--port 80]       # chạy máy chủ tại http://smartroadeyes.localhost/
    python -m server create-user <tên_đăng_nhập> "<Họ tên>" <quan_tri|dieu_phoi|nguoi_xem>
    python -m server reset-password <tên_đăng_nhập>

Chạy từ thư mục road_damage_project.
"""
from __future__ import annotations

import argparse
import getpass
import sys
import time

from . import security as sec
from .db import DEFAULT_DB, INSTANCE, Database

INITIAL = [("tranminh", "Trần Minh", "quan_tri"), ("nguyenha", "Nguyễn Hà", "dieu_phoi"), ("lean", "Lê An", "nguoi_xem")]
PASSWORD_FILE = INSTANCE / "initial_passwords.txt"


def cmd_init(args):
    db = Database(args.db)
    if not db.seeded():
        db.seed_reports()
        print("Đã nạp báo cáo mẫu từ demo/mock_reports.json.")
    created = []
    for username, name, role in INITIAL:
        if db.one("SELECT 1 FROM users WHERE username = ?", (username,)):
            continue
        pw = sec.generate_password()
        db.run("INSERT INTO users(username, name, role, pw_hash, created_at) VALUES(?,?,?,?,?)", (username, name, role, sec.hash_password(pw), time.time()))
        created.append((username, name, role, pw))
    (INSTANCE / ".gitignore").write_text("*\n", encoding="utf-8")
    if created:
        lines = ["# Mật khẩu ban đầu. Đăng nhập rồi đổi mật khẩu ngay, sau đó xoá tệp này.", ""]
        lines += [f"{u:10}  {sec.ROLES[r]:10}  {pw}   ({n})" for u, n, r, pw in created]
        PASSWORD_FILE.write_text("\n".join(lines) + "\n", encoding="utf-8")
        print(f"Đã tạo {len(created)} tài khoản. Mật khẩu ban đầu ghi ở {PASSWORD_FILE} (không in ra màn hình).")
    else:
        print("Các tài khoản ban đầu đã có sẵn, không tạo thêm.")


def _ask_password():
    while True:
        pw = getpass.getpass("Mật khẩu mới: ")
        problem = sec.password_problem(pw)
        if problem:
            print(problem)
            continue
        if getpass.getpass("Nhập lại: ") != pw:
            print("Hai lần nhập không khớp.")
            continue
        return pw


def cmd_create_user(args):
    if args.role not in sec.ROLES or not sec.USERNAME_RE.match(args.username):
        sys.exit("Tên đăng nhập hoặc vai trò không hợp lệ.")
    db = Database(args.db)
    if db.one("SELECT 1 FROM users WHERE username = ?", (args.username,)):
        sys.exit("Tên đăng nhập đã tồn tại.")
    pw = _ask_password()
    db.run("INSERT INTO users(username, name, role, pw_hash, created_at) VALUES(?,?,?,?,?)", (args.username, args.name, args.role, sec.hash_password(pw), time.time()))
    db.audit(None, "Tạo tài khoản (dòng lệnh)", f"{args.username} ({sec.ROLES[args.role]})")
    print("Đã tạo tài khoản", args.username)


def cmd_reset_password(args):
    db = Database(args.db)
    u = db.one("SELECT id FROM users WHERE username = ?", (args.username,))
    if not u:
        sys.exit("Không tìm thấy tài khoản.")
    pw = _ask_password()
    db.run("UPDATE users SET pw_hash = ?, failed = 0, locked_until = 0 WHERE id = ?", (sec.hash_password(pw), u["id"]))
    db.run("DELETE FROM sessions WHERE user_id = ?", (u["id"],))
    db.audit(None, "Đặt lại mật khẩu (dòng lệnh)", args.username)
    print("Đã đặt lại mật khẩu và đăng xuất mọi phiên của", args.username)


def main():
    p = argparse.ArgumentParser(prog="python -m server")
    p.add_argument("--db", default=str(DEFAULT_DB), help="đường dẫn tệp SQLite")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("init")
    r = sub.add_parser("run")
    r.add_argument("--host", default="127.0.0.1")
    r.add_argument("--port", type=int, default=None, help="mặc định 80 (link http://smartroadeyes.localhost/), bận thì 8000")
    r.add_argument("--no-open", action="store_true", help="không tự mở trình duyệt")
    r.add_argument("--no-sim", action="store_true", help="tắt giả lập báo cáo mới")
    r.add_argument("--secure-cookie", action="store_true", help="bật cờ Secure cho cookie (khi chạy sau HTTPS)")
    c = sub.add_parser("create-user")
    c.add_argument("username"); c.add_argument("name"); c.add_argument("role")
    rp = sub.add_parser("reset-password")
    rp.add_argument("username")
    args = p.parse_args()
    if args.cmd == "init":
        cmd_init(args)
    elif args.cmd == "run":
        from .app import serve
        db = Database(args.db)
        if not db.one("SELECT 1 FROM users LIMIT 1"):
            print("Chưa có tài khoản nào, khởi tạo lần đầu…")
            cmd_init(args)
        if args.port is None:
            import socket
            args.port = 8000
            s = socket.socket()
            try:
                s.bind((args.host, 80)); args.port = 80
            except OSError:
                pass
            finally:
                s.close()
        serve(args.host, args.port, args.db, simulate=not args.no_sim, secure_cookie=args.secure_cookie, open_browser=not args.no_open)
    elif args.cmd == "create-user":
        cmd_create_user(args)
    elif args.cmd == "reset-password":
        cmd_reset_password(args)


if __name__ == "__main__":
    main()
