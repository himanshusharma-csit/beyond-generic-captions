"""Minimal BibTeX reader (no third-party dependency)."""
import re


def parse_bib(text):
    entries = []
    i = 0
    while True:
        m = re.compile(r"@(\w+)\s*\{\s*([^,\s]+)\s*,").search(text, i)
        if not m:
            break
        etype, key = m.group(1).lower(), m.group(2)
        j = m.end()
        depth = 1
        k = j
        while k < len(text) and depth:
            if text[k] == "{": depth += 1
            elif text[k] == "}": depth -= 1
            k += 1
        body = text[j:k - 1]
        entries.append({"ENTRYTYPE": etype, "ID": key, **parse_fields(body)})
        i = k
    return entries


def parse_fields(body):
    fields, i, n = {}, 0, len(body)
    while i < n:
        m = re.compile(r"\s*,?\s*([A-Za-z_\-]+)\s*=\s*").match(body, i)
        if not m:
            break
        name = m.group(1).lower()
        i = m.end()
        if i < n and body[i] == "{":
            depth, j = 1, i + 1
            while j < n and depth:
                if body[j] == "{": depth += 1
                elif body[j] == "}": depth -= 1
                j += 1
            val = body[i + 1:j - 1]
            i = j
        elif i < n and body[i] == '"':
            j = body.index('"', i + 1)
            val = body[i + 1:j]
            i = j + 1
        else:
            m2 = re.compile(r"[^,\s]+").match(body, i)
            val = m2.group(0) if m2 else ""
            i = m2.end() if m2 else i + 1
        fields[name] = re.sub(r"\s+", " ", val).strip()
    return fields


def clean(s):
    s = re.sub(r"\\[a-zA-Z]+\s*", "", s or "")
    s = s.replace("{", "").replace("}", "").replace("\\&", "&")
    return re.sub(r"\s+", " ", s).strip()
