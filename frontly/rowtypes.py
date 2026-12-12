"""Type checks for row values, from a data source's field_data (what the editor's "Edit Fields" panel stores).

Column settings seen in real apps: type text | integer | float | date | boolean, componentId Input | Select |
Switch | Checkbox | DateTimePicker | TextArea, options (Select), is_array. Values are entered in Google Sheets as
if typed by a person, so the checks also catch values Sheets would turn into something else (a leading "+" or
"=" becomes a formula).
"""
from __future__ import annotations

import re
from datetime import datetime

EMAIL_RE = re.compile(r"^[\w.+-]+@[\w.-]+\.\w+$")  # a little wider than Frontly's form check (allows +)
EMAILISH = re.compile(r"(e-?mail|correo|mail)$", re.I)
INT_RE = re.compile(r"^-?\d+$")
FLOAT_RE = re.compile(r"^-?\d+(\.\d+)?$")
TRUE = {"true", "1", "yes", "sí", "si", "on", "verdadero"}
FALSE = {"false", "0", "no", "off", "falso", ""}
MOMENT_TO_PY = [("YYYY", "%Y"), ("MM", "%m"), ("DD", "%d"), ("HH", "%H"), ("mm", "%M"), ("ss", "%S")]
INPUT_DATE_FORMATS = ["%Y-%m-%d", "%Y/%m/%d", "%d-%m-%Y", "%d/%m/%Y", "%Y-%m-%dT%H:%M:%S", "%Y-%m-%d %H:%M",
                      "%Y-%m-%d %H:%M:%S"]


def moment_to_strftime(fmt: str) -> str:
    out = fmt
    for m, py in MOMENT_TO_PY:
        out = out.replace(m, py)
    return out


def _parse_date(v: str) -> datetime | None:
    for f in INPUT_DATE_FORMATS:
        try:
            return datetime.strptime(v.strip(), f)
        except ValueError:
            continue
    return None


def column_types(ds: dict) -> dict[str, dict]:
    cfg = ((ds.get("field_data") or {}).get("config") or {})
    return {h: cfg.get(h, {}) for h in (ds.get("headers") or []) if h not in ("frontly_id", "frontly_data")}


def check_values(ds: dict, values: dict, date_format: str = "YYYY/MM/DD") -> dict:
    cols = column_types(ds)
    out, errs, warns = {}, [], []
    for key, raw in values.items():
        if key in ("frontly_id", "frontly_data"):
            errs.append(f"{key}: set by Frontly, do not write it")
            continue
        if cols and key not in cols:
            errs.append(f"{key}: not a column of '{ds.get('title')}' (columns: {', '.join(list(cols)[:12])})")
            continue
        c = cols.get(key, {})
        t, comp = c.get("type", "text"), c.get("componentId", "Input")
        v = raw
        if v is None:
            out[key] = ""
            continue
        sv = str(v).strip()
        if comp in ("Switch", "Checkbox") or t == "boolean" or isinstance(v, bool):
            low = sv.lower()
            if isinstance(v, bool) or low in TRUE | FALSE:
                v = "TRUE" if (v is True or low in TRUE) else "FALSE"
            else:
                errs.append(f"{key}: {raw!r} is not a yes/no value")
                continue
        elif t == "integer":
            if sv and not INT_RE.match(sv):
                errs.append(f"{key}: {raw!r} is not a whole number")
                continue
        elif t == "float":
            if sv and not FLOAT_RE.match(sv):
                hint = " (use a dot for decimals)" if re.match(r"^-?\d+,\d+$", sv) else ""
                errs.append(f"{key}: {raw!r} is not a number{hint}")
                continue
        elif t == "date" or comp == "DateTimePicker":
            if sv:
                d = _parse_date(sv)
                if d is None:
                    errs.append(f"{key}: {raw!r} is not a date (use YYYY-MM-DD)")
                    continue
                v = d.strftime(moment_to_strftime(date_format.split(" ")[0]))
        if comp in ("Select",) and c.get("options") and sv:
            opts = {str(o.get("value")) for o in c["options"] if isinstance(o, dict)}
            if sv not in opts and not c.get("is_array"):
                errs.append(f"{key}: {raw!r} is not one of the options ({', '.join(sorted(opts)[:10])})")
                continue
        if isinstance(v, str) and v[:1] in "+=" and t not in ("integer", "float"):
            v = "'" + v  # stored as text instead of becoming a formula
            warns.append(f"{key}: starts with '{str(raw)[:1]}'; stored as text with a leading apostrophe")
        if EMAILISH.search(key) and sv and not EMAIL_RE.match(sv):
            warns.append(f"{key}: {raw!r} does not look like an e-mail address")
        out[key] = v
    return {"values": out, "errors": errs, "warnings": warns}
