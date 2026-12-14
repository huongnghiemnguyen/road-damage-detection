"""Hàm dựng HTML dùng chung cho trang tài liệu design system."""
import html as _html
import textwrap

IMG = "__IMG__"  # thay bằng đường dẫn ảnh mẫu lúc build
SECTIONS = []    # (group, id, title, html, badge)

TAGS = {
    "shared": ("doc-tag--shared", "Shared"),
    "citizen": ("doc-tag--citizen", "Citizen App"),
    "dash": ("doc-tag--dash", "Dashboard/CMS"),
    "new": ("doc-tag--new", "Mới"),
    "prop": ("doc-tag--prop", "Đề xuất, chờ duyệt"),
}


def add(group, sid, title, body, badge=None):
    SECTIONS.append((group, sid, title, body, badge))


def esc(s):
    return _html.escape(s, quote=False)


def ic(name, cls=""):
    return f'<i class="fa-solid fa-{name}{(" " + cls) if cls else ""}" aria-hidden="true"></i>'


def tags(keys):
    return "".join(f'<span class="doc-tag {TAGS[k][0]}">{TAGS[k][1]}</span>' for k in keys)


def ul(items, cls=""):
    return f'<ul{f" class={chr(34)}{cls}{chr(34)}" if cls else ""}>' + "".join(f"<li>{i}</li>" for i in items) + "</ul>"


def ol(items, cls=""):
    return f'<ol{f" class={chr(34)}{cls}{chr(34)}" if cls else ""}>' + "".join(f"<li>{i}</li>" for i in items) + "</ol>"


def table(headers, rows):
    th = "".join(f"<th>{h}</th>" for h in headers)
    tr = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows)
    return f'<div class="doc-table-wrap"><table class="doc-table"><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table></div>'


def code(snippet, lang="html"):
    s = textwrap.dedent(snippet).strip("\n")
    return f'<div class="doc-code"><button type="button" class="doc-code__copy">Sao chép</button><pre><code data-lang="{lang}">{esc(s)}</code></pre></div>'


def note(text, icon="circle-info"):
    return f'<div class="doc-note">{ic(icon)}<div>{text}</div></div>'


def prev(body, label="Preview", split=False, stage="", flush=False, center=False):
    cls = "doc-stage" + (" doc-stage--flush" if flush else "") + (" doc-stage--center" if center else "")
    st = f' style="{stage}"' if stage else ""
    if split:
        bar = f'<div class="doc-preview__bar"><span>{label}</span><span class="doc-val">Sáng · Tối</span></div>'
        stages = (f'<div class="doc-stages doc-stages--split"><div class="{cls}" data-theme="light"{st}>{body}</div>'
                  f'<div class="{cls}" data-theme="dark"{st}>{body}</div></div>')
    else:
        bar = (f'<div class="doc-preview__bar"><span>{label}</span><div class="rd-seg" role="group" aria-label="Chế độ màu của preview">'
               '<button type="button" aria-pressed="true" data-pt="">Theo trang</button>'
               '<button type="button" aria-pressed="false" data-pt="light">Sáng</button>'
               '<button type="button" aria-pressed="false" data-pt="dark">Tối</button></div></div>')
        stages = f'<div class="doc-stages"><div class="{cls}"{st}>{body}</div></div>'
    return f'<div class="doc-preview">{bar}{stages}</div>'


def dd(pairs):
    """pairs: [((do_stage, do_text), (dont_stage, dont_text)), ...]"""
    out = []
    for (ds, dt), (ns, nt) in pairs:
        out.append(
            '<div class="doc-dd">'
            f'<div class="doc-dd__item"><div class="doc-dd__stage">{ds}</div><div class="doc-dd__label doc-dd__label--do">{ic("check")}Nên</div><div class="doc-dd__text">{dt}</div></div>'
            f'<div class="doc-dd__item"><div class="doc-dd__stage">{ns}</div><div class="doc-dd__label doc-dd__label--dont">{ic("xmark")}Không nên</div><div class="doc-dd__text">{nt}</div></div>'
            "</div>")
    return "".join(out)


def h3(sid, key, title):
    return f'<h3 id="{sid}-{key}">{title}</h3>'


def comp(sid, name, tg, purpose, preview, *, anatomy=None, variants=None, sizes=None, states=None,
         usage=None, dos=None, a11y=None, snippet=None, extra=""):
    p = [f'<p class="doc-eyebrow">{tags(tg)}<span>Component</span></p>', f"<h2>{name}</h2>",
         f'<p class="doc-lead">{purpose}</p>', preview]
    if anatomy:
        p += [h3(sid, "anatomy", "Anatomy"), anatomy]
    if variants:
        p += [h3(sid, "variants", "Variants"), variants]
    if sizes:
        p += [h3(sid, "sizes", "Sizes"), sizes]
    if states:
        p += [h3(sid, "states", "States"), states]
    if usage:
        p += [h3(sid, "usage", "Usage"), usage]
    if dos:
        p += [h3(sid, "do-dont", "Do &amp; Don't"), dos]
    if a11y:
        p += [h3(sid, "a11y", "Accessibility"), a11y]
    if extra:
        p.append(extra)
    if snippet:
        p += [h3(sid, "code", "Code"), snippet]
    return "".join(p)


# ---------- Dữ liệu nghiệp vụ dùng lại trong preview ----------
SEV = {1: "Nhẹ", 2: "Trung bình", 3: "Nặng"}
STATUS = {
    "cho_xac_minh": ("hourglass-half", "Chờ xác minh", False),
    "da_xac_minh": ("circle-check", "Đã xác minh", False),
    "da_giao": ("helmet-safety", "Đã giao việc", True),
    "da_sua": ("check-double", "Đã sửa", False),
    "mo_lai": ("rotate-left", "Mở lại", True),
}
CLS = {"pothole": ("road-circle-exclamation", "Ổ gà"), "crack": ("bolt", "Vết nứt"), "manhole": ("circle-dot", "Nắp cống")}


def sev(n):
    return f'<span class="rd-sev rd-sev--{n}"><span class="rd-sev__bars"><i></i><i></i><i></i></span>{SEV[n]}</span>'


def status(code_):
    icon, label, prop = STATUS[code_]
    return f'<span class="rd-badge rd-status--{code_}{" rd-badge--proposed" if prop else ""}">{ic(icon)}{label}</span>'


def cls_tag(c):
    icon, label = CLS[c]
    return f'<span class="rd-cls rd-cls--{c}">{ic(icon)}{label}</span>'


SIM = f'<span class="rd-sim">{ic("flask")}Dữ liệu mô phỏng</span>'


def conf(v):
    kind = "accept" if v >= .5 else "review" if v >= .25 else "reject"
    label = {"accept": "Nhận", "review": "Chờ duyệt", "reject": "Loại"}[kind]
    return (f'<div class="rd-conf rd-conf--{kind}" style="--v:{v}"><div class="rd-conf__track"><span class="rd-conf__fill"></span>'
            '<i class="rd-conf__tick" style="left:25%"></i><i class="rd-conf__tick" style="left:50%"></i></div>'
            f'<span class="rd-conf__val">{round(v * 100)}%</span><span class="rd-conf__label">{label}</span></div>')


def prio(score):
    k, l = ("high", "Cao") if score >= 70 else ("med", "Trung bình") if score >= 40 else ("low", "Thấp")
    return f'<span class="rd-prio rd-prio--{k}"><span class="rd-prio__score">{score}</span>{l}</span>'


BOXES = [(.5727, .6319, .1141, .0861, 91), (.3719, .8569, .1313, .0972, 65), (.4383, .6444, .0672, .0778, 55)]


def detect_img(alt="Ảnh dashcam có ba ổ gà được khoanh", corner=True):
    bx = "".join(
        f'<div class="rd-box rd-box--pothole" style="left:{(x - w / 2) * 100:.2f}%;top:{(y - h / 2) * 100:.2f}%;width:{w * 100:.2f}%;height:{h * 100:.2f}%"><span class="rd-box__tag">Ổ gà {p}%</span></div>'
        for x, y, w, h, p in BOXES)
    return f'<figure class="rd-detect"><img src="{IMG}" alt="{alt}">{bx}{f"<span class=rd-detect__corner>{SIM}</span>" if corner else ""}</figure>'
