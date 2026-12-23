import json, re, sys

def compile_theme(lines):
    modes, tokens = [], {"color": {}, "space": {}, "radius": {}, "type": {}}
    for i, raw in enumerate(lines, 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("@modes "):
            modes = line.split()[1:]
        elif line.startswith("color "):
            parts = line.split()
            name, vals = parts[1], parts[2:]
            if len(vals) != len(modes):
                raise ValueError(f"Line {i}: color '{name}' has {len(vals)} values, expected {len(modes)} ({modes})")
            tokens["color"][name] = dict(zip(modes, vals))
        elif line.startswith(("space ", "radius ")):
            kind, *pairs = line.split()
            for p in pairs:
                k, v = p.split("=")
                tokens[kind][k] = int(v)
        elif line.startswith("type "):
            parts = line.split()
            name, size_lh, weight = parts[1], parts[2], parts[3]
            sz, lh = map(int, size_lh.split("/"))
            entry = {"size": sz, "line_height": lh, "weight": int(weight.lstrip("w"))}
            if len(parts) > 4:
                entry["family"] = parts[4]
            tokens["type"][name] = entry
    return {"modes": modes, "tokens": tokens}

def check_token_refs(text, theme):
    known = {f"{k}" for group in theme["tokens"].values() for k in group.keys()}
    missing = sorted({m for m in re.findall(r"\$([a-zA-Z0-9_.]+)", text) if m not in known})
    if missing:
        raise ValueError(f"Unknown token references: {missing}")

if __name__ == "__main__":
    src = open(sys.argv[1]).read()
    theme_part, ui_part = src.split("@ui ", 1)
    theme = compile_theme(theme_part.splitlines())
    check_token_refs(ui_part, theme)
    print(json.dumps({"ok": True, "theme": theme}, indent=2))
