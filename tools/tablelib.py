"""Shared helpers for the table extractor and generator."""
import re

# Framework tables: file stem -> (category default, has a third "task-like" column)
FRAMEWORK_TABLES = {
    "GIC": ("GIC", False),
    "MIC": ("MIC", False),
    "RemoteSensingIC": ("RS", True),
    "UnderwaterIC": ("UW", False),
    "MediaIC": ("Media", True),
    "CHIC": ("CHIC", True),
    "I&E-COM": ("ECom", True),
    "AssistiveIC": ("Assistive", True),
    "LinguisticIC": ("Ling", True),
    "SZICTable": ("Style", False),
}
# The order in which rows are emitted is the CSV order (sorted by table, then
# row_order), so the regenerated tables keep the original row order.

ROW_START = re.compile(r"^\s*(\d{4})\s*&", re.M)


def split_cells(row):
    """Split a tabular row on unescaped '&'."""
    cells, buf, i = [], [], 0
    depth = 0
    while i < len(row):
        c = row[i]
        if c == "\\" and i + 1 < len(row):
            buf.append(row[i:i + 2]); i += 2; continue
        if c == "{": depth += 1
        elif c == "}": depth -= 1
        if c == "&" and depth == 0:
            cells.append("".join(buf)); buf = []
        else:
            buf.append(c)
        i += 1
    cells.append("".join(buf))
    return [norm_ws(c) for c in cells]


def norm_ws(s):
    return re.sub(r"\s+", " ", s).strip()


def find_rows(text):
    """Yield (start, end, row_body) for each data row beginning with a year.

    A row runs from the year to the terminating '\\\\' (end of row)."""
    for m in ROW_START.finditer(text):
        start = m.start()
        # the row ends at the first '\\' that is not part of a control word
        j = start
        while True:
            k = text.find("\\\\", j)
            if k < 0:
                raise ValueError("unterminated row at %d" % start)
            # skip '\\[2pt]'-style only for headers; data rows end at plain \\
            break
        yield start, k + 2, text[start:k]


def split_template(text):
    """Return (head, [row bodies], tail, separators) for a table file."""
    rows = list(find_rows(text))
    if not rows:
        return text, [], "", []
    head = text[:rows[0][0]]
    tail = text[rows[-1][1]:]
    seps = [text[rows[i][1]:rows[i + 1][0]] for i in range(len(rows) - 1)]
    return head, [r[2] for r in rows], tail, seps


def tex_ws_equal(a, b):
    return norm_ws(a) == norm_ws(b)
