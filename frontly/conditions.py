"""Display conditions, run conditions and record permissions of Frontly V1: shorthand and validator rules.

Read from the editor bundle (main.6940c693.js):

- A condition is ``{id, value1, operator, value2, conditionType}``; ``value1`` / ``value2`` are texts with
  ``{{ }}`` variables. The runtime (``VF``) resolves both, compares them (``id``) and combines the list: **if any
  condition has ``conditionType: "or"`` the whole list is OR**, otherwise AND. Conditions without ``value1`` are
  skipped; a missing operator means ``equals``. Text comparisons ignore case; ``equals`` with comma-separated
  values passes when any value matches; ``in`` / ``not_in`` take ``A,B,C``; ``date_in_range`` takes ``A|B``.
- Where they live: ``displayConditions`` on pages and blocks (and Table column / Kanban badge settings);
  ``conditions`` on form fields (``fieldData.config.<field>``), Table columns (``columnData.config.<field>``),
  Menu items, action steps (run conditions) and user groups; ``editConditions`` / ``deleteConditions`` /
  ``createConditions`` on list blocks (record permissions, with ``showEdit`` / ``showDelete`` / ``showCreate``).
- ``showEdit`` and ``showDelete`` default to **true**: a list block whose record click opens the default detail
  view lets the visitor edit and delete records unless they are set to false (verified: a signed-out visitor got
  editable fields and a Delete button on a public page).
- Record permission conditions are evaluated **without the record** (the detail view calls
  ``passesDisplayConditions({conditions})`` with no context): ``{{ record.x }}`` is empty there. They can test the
  user, URL params, cookies, local state.

Shorthand (expanded by ``frontly.shorthand``):

- ``show_if`` on a page, a block, a ``fields`` / ``columns`` item or a Menu item; ``run_if`` on an action step.
- ``permissions`` on a block: ``{"create": bool | conditions, "edit": ..., "delete": ...}``.
- conditions: one condition or a list (AND), or ``{"any": [...]}`` (OR) / ``{"all": [...]}``. A condition is
  ``["{{ user.Team }}", "==", "Design"]``, ``"{{ record.Status }} != Done"``, ``["{{ params.id }}", "exists"]`` or a
  full dict. Operator aliases: ``==``, ``!=``, ``>``, ``<``, ``contains``, ``not contains``, ``in``, ``not in``,
  ``exists``, ``not exists``, ``is true``, ``is false``, ``date after``, ``date before``, ``date equals``,
  ``date in range``, ``length >``, ``length <``, ``array contains`` ...
"""
from __future__ import annotations

import re
from typing import Any

OPERATORS = {
    "equals", "does_not_equal", "greater_than", "less_than", "contains", "does_not_contain", "in", "not_in",
    "is_true", "is_false", "length_greater_than", "length_less_than", "date_equals", "date_after", "date_before",
    "date_in_range", "exists", "does_not_exist", "array_contains", "array_does_not_contain", "array_contains_all",
    "array_contains_any",
    # legacy names still evaluated by the runtime
    "string_contains_string", "string_in_string", "string_equals_string", "string_not_in_string",
    "string_does_not_contain_string", "string_in_array", "string_not_in_array", "array_contains_string",
    "array_does_not_contain_string",
}
NO_VALUE2 = {"exists", "does_not_exist", "is_true", "is_false"}
ALIASES = {
    "==": "equals", "=": "equals", "eq": "equals", "is": "equals",
    "!=": "does_not_equal", "<>": "does_not_equal", "is not": "does_not_equal", "not equals": "does_not_equal",
    ">": "greater_than", "<": "less_than",
    "not contains": "does_not_contain", "does not contain": "does_not_contain",
    "not in": "not_in", "not exists": "does_not_exist", "does not exist": "does_not_exist",
    "is true": "is_true", "is false": "is_false",
    "length >": "length_greater_than", "length <": "length_less_than",
    "date equals": "date_equals", "date after": "date_after", "date before": "date_before",
    "date in range": "date_in_range",
    "array contains": "array_contains", "array does not contain": "array_does_not_contain",
    "array contains all": "array_contains_all", "array contains any": "array_contains_any",
}
# where conditions live: key -> what they decide
BLOCK_KEYS = ("displayConditions", "editConditions", "deleteConditions", "createConditions")
PERMISSIONS = {"create": ("showCreate", "createConditions"), "edit": ("showEdit", "editConditions"),
               "delete": ("showDelete", "deleteConditions")}
LIST_BLOCKS = {"Table", "Grid", "Kanban", "Calendar", "Map", "DataGrid", "Timeline"}


class ConditionError(ValueError):
    pass


def _operator(op: Any) -> str:
    o = str(op or "").strip()
    key = o.lower().replace("_", " ") if o.lower() not in OPERATORS else o.lower()
    if o.lower() in OPERATORS:
        return o.lower()
    if key in ALIASES:
        return ALIASES[key]
    if key.replace(" ", "_") in OPERATORS:
        return key.replace(" ", "_")
    raise ConditionError(f"unknown operator {op!r}; use one of {sorted(OPERATORS - _legacy())} or "
                         f"{sorted(ALIASES)}")


def _legacy() -> set:
    return {o for o in OPERATORS if o.startswith(("string_", "array_contains_string", "array_does_not_contain_s"))}


_WORD_OPS = sorted({*ALIASES, *(o.replace("_", " ") for o in OPERATORS)}, key=len, reverse=True)
_SYMBOL_RE = re.compile(r"^(.*?)\s*(==|!=|<>|>|<|=)\s*(.*)$", re.S)


def _parse_text(text: str) -> tuple[str, str, str]:
    """'{{ a }} == b', '{{ a }} not contains b', '{{ a }} exists'. Variables are kept whole."""
    t = text.strip()
    masked = re.sub(r"\{\{.*?\}\}", lambda m: "\0" * len(m.group(0)), t)
    for op in _WORD_OPS:
        if not op[0].isalpha():
            continue
        m = re.search(r"(?<!\S)" + re.escape(op) + r"(?!\S)", masked, re.I)
        if m:
            return t[:m.start()].strip(), op, t[m.end():].strip()
    m = _SYMBOL_RE.match(masked)
    if m:
        a, op = m.group(1), m.group(2)
        return t[:len(a)].strip(), op, t[m.end(2):].strip()
    raise ConditionError(f"cannot read condition {text!r}: write '<value> <operator> <value>'")


def condition(item: Any, i: int = 1, kind: str = "and") -> dict:
    if isinstance(item, dict):
        v1 = item.get("value1", item.get("left"))
        op = item.get("operator", item.get("op", "equals"))
        v2 = item.get("value2", item.get("right", ""))
        extra = {k: v for k, v in item.items() if k not in ("left", "op", "right", "value1", "value2", "operator")}
    elif isinstance(item, (list, tuple)) and len(item) in (2, 3):
        v1, op, v2, extra = item[0], item[1], item[2] if len(item) == 3 else "", {}
    elif isinstance(item, str):
        v1, op, v2 = _parse_text(item)
        extra = {}
    else:
        raise ConditionError(f"invalid condition {item!r}")
    op = _operator(op)
    out = {"id": extra.pop("id", i), "value1": "" if v1 is None else str(v1), "operator": op,
           "value2": "" if op in NO_VALUE2 or v2 is None else (str(v2).lower() if isinstance(v2, bool) else str(v2)),
           "conditionType": extra.pop("conditionType", kind)}
    out.update(extra)
    return out


def conditions(spec: Any) -> list[dict]:
    """Shorthand -> the list Frontly stores."""
    if spec is None or spec == []:
        return []
    kind = "and"
    if isinstance(spec, dict) and set(spec) <= {"any", "all"} and len(spec) == 1:
        kind = "or" if "any" in spec else "and"
        spec = spec.get("any", spec.get("all"))
    if isinstance(spec, (str, dict)) or (isinstance(spec, (list, tuple)) and len(spec) in (2, 3)
                                         and isinstance(spec[0], str) and isinstance(spec[1], str)
                                         and _is_op(spec[1])):
        spec = [spec]
    return [condition(it, i, kind) for i, it in enumerate(spec, start=1)]


def _is_op(s: str) -> bool:
    try:
        _operator(s)
        return True
    except ConditionError:
        return False


def expand_permissions(block: dict, perms: dict) -> None:
    bad = set(perms) - set(PERMISSIONS)
    if bad:
        raise ConditionError(f"permissions keys are create / edit / delete, not {sorted(bad)}")
    for what, spec in perms.items():
        flag, key = PERMISSIONS[what]
        if isinstance(spec, bool):
            block[flag] = spec
            block.pop(key, None)
        else:
            block[flag] = True
            block[key] = conditions(spec)


# ------------------------------------------------------------------ validation
def check_conditions(tag: str, conds: Any, errs: list[str], warns: list[str], where: str = "") -> None:
    if conds in (None, []):
        return
    if not isinstance(conds, list):
        errs.append(f"{tag}: conditions must be a list of {{value1, operator, value2}}")
        return
    kinds = {c.get("conditionType", "and") for c in conds if isinstance(c, dict)}
    if "or" in kinds and len(kinds) > 1:
        warns.append(f"{tag}: mixes AND and OR: Frontly treats the whole list as OR when any condition is OR")
    for c in conds:
        if not isinstance(c, dict):
            errs.append(f"{tag}: condition {c!r} is not an object")
            continue
        if not c.get("value1") and any(k in c for k in ("key", "dataSource", "block")):
            continue  # legacy {key, value, dataSource} form, converted by the runtime
        if not c.get("value1"):
            warns.append(f"{tag}: condition without value1 is ignored by Frontly")
            continue
        op = c.get("operator")
        if op is None:
            warns.append(f"{tag}: condition without operator means 'equals'")
            op = "equals"
        if op not in OPERATORS:
            errs.append(f"{tag}: unknown operator {op!r}")
            continue
        v1, v2 = str(c.get("value1", "")), str(c.get("value2", "") or "")
        if "{{" not in v1 and "{{" not in v2:
            warns.append(f"{tag}: '{v1} {op} {v2}' compares two fixed texts (no {{{{ }}}} variable)")
        if op == "date_in_range" and "|" not in v2 and "{{" not in v2:
            errs.append(f"{tag}: date_in_range needs value2 'start|end'")
        if op in ("greater_than", "less_than", "length_greater_than", "length_less_than") and v2 and \
                "{{" not in v2:
            try:
                float(v2)
            except ValueError:
                warns.append(f"{tag}: {op} compares numbers, value2 {v2!r} is not a number")
        if op in NO_VALUE2 and v2:
            warns.append(f"{tag}: {op} ignores value2 {v2!r}")
        if where in ("editConditions", "deleteConditions", "createConditions") and "record." in v1 + v2:
            warns.append(f"{tag}: record permissions are checked without the record ({{{{ record.x }}}} is empty "
                         "there, verified live): use {{ user.x }}, {{ params.x }}... or filter the rows instead")


def check_block(tag: str, b: dict, errs: list[str], warns: list[str]) -> None:
    for key in BLOCK_KEYS:
        check_conditions(f"{tag} {key}", b.get(key), errs, warns, where=key)
    for cfg_key in ("fieldData", "columnData"):
        for name, f in ((b.get(cfg_key) or {}).get("config") or {}).items():
            if isinstance(f, dict):
                check_conditions(f"{tag} {cfg_key} {name} conditions", f.get("conditions"), errs, warns)
                if "displayConditions" in f and cfg_key == "fieldData":
                    check_conditions(f"{tag} field {name} displayConditions", f.get("displayConditions"), errs,
                                     warns)
    for it in (b.get("items") or []) if b.get("componentId") == "Menu" else []:
        if isinstance(it, dict):
            check_conditions(f"{tag} menu item {it.get('label')!r}", it.get("conditions"), errs, warns)


def open_permissions(b: dict) -> list[str]:
    """edit / delete left on (the default) for a list block that opens the default detail view."""
    if b.get("componentId") not in LIST_BLOCKS or b.get("recordClickAction", "default") != "default":
        return []
    return [w for w in ("edit", "delete")
            if b.get(PERMISSIONS[w][0], True) is not False and not b.get(PERMISSIONS[w][1])]
