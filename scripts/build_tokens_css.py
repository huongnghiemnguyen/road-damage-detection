"""Sinh tokens.css từ tokens.json của design system.

Cách chạy:
    python scripts/build_tokens_css.py demo/design_system/tokens.json demo/design_system/tokens.css

Bố cục giống bản trang Design System sinh ra: theme đầu tiên trên :root,
mỗi theme sau là một khối [data-theme="<id>"]; spacing/radius/size/font trên :root;
mỗi kiểu chữ là một lớp CSS.
"""
import json
import re
import sys
from pathlib import Path

ALIAS = re.compile(r"^\{([A-Za-z0-9_.-]+)\}$")


def css_value(v):
    m = ALIAS.match(v) if isinstance(v, str) else None
    return f"var(--{m.group(1)})" if m else v


def per_theme(token, theme, first):
    v = token["value"]
    if isinstance(v, str):
        return v if theme == first else None
    return v.get(theme) if theme != first else v.get(first)


def main(src, dst):
    t = json.loads(Path(src).read_text(encoding="utf-8"))
    themes = [th["id"] for th in t["color"]["themes"]]
    first = themes[0]
    themed = t["color"]["tokens"] + t.get("shadow", {}).get("tokens", [])
    out = [f"/* {t['name']} — generated from tokens.json */"]

    lines = [f"  --{tok['name']}: {css_value(per_theme(tok, first, first))};" for tok in themed]
    out.append(f':root, [data-theme="{first}"] {{\n' + "\n".join(lines) + "\n}")
    for th in themes[1:]:
        lines = []
        for tok in themed:
            v = per_theme(tok, th, first)
            if v is not None or ALIAS.match(str(tok["value"]) if isinstance(tok["value"], str) else ""):
                lines.append(f"  --{tok['name']}: {css_value(v if v is not None else tok['value'])};")
        out.append(f'[data-theme="{th}"] {{\n  color-scheme: dark;\n' + "\n".join(lines) + "\n}")

    static = []
    for fam in ("spacing", "radius", "size"):
        static += [f"  --{tok['name']}: {tok['value']};" for tok in t.get(fam, {}).get("tokens", [])]
    static += [f"  --font-{k}: {v};" for k, v in t["type"]["families"].items()]
    out.append(":root {\n" + "\n".join(static) + "\n}")

    for group in t["type"]["groups"]:
        for s in group["styles"]:
            fam = s.get("family", group["family"])
            props = [f"font-family: var(--font-{fam})", f"font-size: {s['fontSize']}",
                     f"line-height: {s['lineHeight']}", f"font-weight: {s['fontWeight']}"]
            if "letterSpacing" in s:
                props.append(f"letter-spacing: {s['letterSpacing']}")
            out.append(f".{s['name']} {{ " + "; ".join(props) + "; }")

    Path(dst).write_text("\n\n".join(out) + "\n", encoding="utf-8")
    print(f"wrote {dst}")


if __name__ == "__main__":
    main(*sys.argv[1:3])
