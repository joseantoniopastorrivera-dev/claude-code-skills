"""Document-type profiles: defaults shared by every type, one JSON per type, user overrides.

The configurator is this module: a profile is loaded, then a saved config file and --set
overrides are merged on top, so every build of the same document applies the same rules.
"""

import copy
import difflib
import json
from pathlib import Path

PROFILES_DIR = Path(__file__).resolve().parents[1] / "profiles"

# Rules shared by every document type. The clickable table of contents is not optional.
DEFAULTS = {
    "type": "",
    "formats": ["pdf"],                  # which files to deliver; the configurator asks
    "language": "es-ES",
    "page": {"size": "A4", "margins_cm": {"top": 2.5, "bottom": 2.0, "left": 2.5, "right": 2.0}},
    "fonts": {"body": "Calibri", "body_size": 11, "heading": "Calibri", "mono": "Consolas", "mono_size": 9},
    "cover": False,
    "toc": {"depth": 2, "page_numbers": True},
    "numbered_headings": False,
    "chapter_breaks": False,
    "notes": {"enabled": True, "back_links": True},
    "callouts": True,
    "compact_sections": False,
    "require_bibliography": False,
    "footer": {"enabled": True, "with_author": False},
    "emoji_as_images": True,
    "forbid_emojis": False,              # true: warn about every emoji outside code (formal reports)
    "meta": {"title": "", "subtitle": "", "subject": "", "author": "", "school": "", "course": "", "date": ""},
}

# Text the document itself prints, per language prefix.
STRINGS = {
    "es": {"toc": "Índice", "notes": "Notas", "back": "↑ volver", "page": "Página {page} de {pages}"},
    "en": {"toc": "Contents", "notes": "Notes", "back": "↑ back", "page": "Page {page} of {pages}"},
}

BIBLIOGRAPHY_TITLES = ("bibliografía", "bibliografia", "bibliography", "referencias", "references",
                       "fuentes", "sources", "webgrafía", "webgrafia")


def deep_merge(base: dict, extra: dict) -> dict:
    """Return base updated with extra; nested dicts merge key by key instead of being replaced."""
    out = copy.deepcopy(base)
    for key, value in extra.items():
        if isinstance(value, dict) and isinstance(out.get(key), dict):
            out[key] = deep_merge(out[key], value)
        else:
            out[key] = copy.deepcopy(value)
    return out


def list_types() -> dict:
    """Map each type name (the profile file name) to its labels."""
    return {p.stem: json.loads(p.read_text(encoding="utf-8")).get("label", {})
            for p in sorted(PROFILES_DIR.glob("*.json"))}


def parse_value(text: str):
    """Turn a --set value into JSON when it parses (true, 12, [..]); otherwise keep the string."""
    try:
        return json.loads(text)
    except ValueError:
        return text


def apply_set(config: dict, assignment: str) -> dict:
    """Apply one dotted override such as toc.depth=3 or meta.title=Tema 4."""
    if "=" not in assignment:
        raise ValueError(f"--set needs key=value, got {assignment!r}")
    dotted, raw = assignment.split("=", 1)
    keys = dotted.strip().split(".")
    patch = check_value(keys, raw)
    for key in reversed(keys):
        patch = {key: patch}
    return deep_merge(config, patch)


def check_value(keys: list, raw: str):
    """The value of a --set, or a ValueError when the rule does not exist or takes another kind."""
    name, default = ".".join(keys), DEFAULTS
    for key in keys:
        if keys[0] == "meta" and len(keys) == 2 and default is DEFAULTS["meta"]:
            default = ""                     # the user may add their own meta fields
        elif isinstance(default, dict) and key in default:
            default = default[key]
        else:
            near = difflib.get_close_matches(key, default if isinstance(default, dict) else [], n=1)
            raise ValueError(f"unknown rule {name!r}" + (f"; did you mean {near[0]!r}?" if near else ""))
    if isinstance(default, dict):
        raise ValueError(f"{name} is a group; set one of " + ", ".join(f"{name}.{k}" for k in default))
    return check_kind(name, default, parse_value(raw), raw)


def check_kind(name: str, default, value, raw: str):
    """value when it is of the kind of default; a ValueError when it is not."""
    if isinstance(default, str):
        return value if isinstance(value, str) else raw      # meta.date=2026 is text
    if isinstance(default, bool) and not isinstance(value, bool):
        raise ValueError(f"{name} takes true or false, got {raw!r}")
    if isinstance(default, (int, float)) and not isinstance(default, bool) \
            and (isinstance(value, bool) or not isinstance(value, (int, float))):
        raise ValueError(f"{name} takes a number, got {raw!r}")
    return value


def check_saved(saved, base: dict = DEFAULTS, prefix: str = "") -> dict:
    """The rules of a saved file, or a ValueError when one takes another kind. A rule that does
    not exist is let through: 0.1.0 saved the misspelt ones, and they change nothing."""
    if not isinstance(saved, dict):
        raise ValueError(f"{prefix.rstrip('.') or 'the saved config'} is a group of rules, got {saved!r}")
    out = {}
    for key, value in saved.items():
        default = base.get(key, "" if base is DEFAULTS["meta"] else None)
        if isinstance(default, dict):
            value = check_saved(value, default, f"{prefix}{key}.")
        elif default is not None:
            value = check_kind(prefix + key, default, value, "" if value is None else str(value))
        out[key] = value
    return out


def changes_from(base: dict, config: dict) -> dict:
    """The part of config that differs from base, key by key."""
    out = {}
    for key, value in config.items():
        if isinstance(value, dict) and isinstance(base.get(key), dict):
            value = changes_from(base[key], value)
            if value:
                out[key] = value
        elif key not in base or base[key] != value:
            out[key] = value
    return out


def profile_config(doc_type: str) -> dict:
    """Defaults plus the rules of one document type."""
    path = PROFILES_DIR / f"{doc_type}.json"
    if not path.exists():
        raise ValueError(f"unknown type {doc_type!r}; known: " + ", ".join(list_types()))
    profile = json.loads(path.read_text(encoding="utf-8"))
    profile.pop("label", None)
    return deep_merge(DEFAULTS, profile)


def load_config(doc_type=None, config_file=None, sets=(), front_matter=None) -> dict:
    """Build the final config: defaults < type profile < saved config < front matter < --set."""
    saved = {}
    if config_file and Path(config_file).exists():
        saved = check_saved(json.loads(Path(config_file).read_text(encoding="utf-8")))
    doc_type = doc_type or saved.get("type")
    if not doc_type:
        raise ValueError("choose a document type: " + ", ".join(list_types()))
    config = profile_config(doc_type)
    old_type = saved.get("type")
    if old_type and old_type != doc_type and old_type in list_types():
        # The saved file holds every rule of its type; keep only what the user changed in it.
        saved = changes_from(profile_config(old_type), saved)
    config = deep_merge(config, saved)
    config["type"] = doc_type
    if front_matter:
        config = deep_merge(config, {"meta": front_matter})
    for assignment in sets:
        config = apply_set(config, assignment)
    depth = config["toc"]["depth"] if isinstance(config["toc"], dict) else None
    if depth not in range(1, 7) or isinstance(depth, bool):
        raise ValueError("toc.depth goes from 1 to 6: the table of contents is always on")
    return config


FORMATS = ("pdf", "docx", "odt")


def parse_formats(value) -> list:
    """'pdf,docx' or ["pdf"] -> ["pdf", "docx"], in a fixed order; unknown names are an error."""
    items = value.split(",") if isinstance(value, str) else value if isinstance(value, list) else []
    chosen = {str(f).strip().lower() for f in items if str(f).strip()}
    unknown = chosen - set(FORMATS)
    if unknown or not chosen:
        raise ValueError(f"formats must be one or more of {', '.join(FORMATS)}; got {value!r}")
    return [f for f in FORMATS if f in chosen]


def strings_for(config: dict) -> dict:
    return STRINGS.get(config.get("language", "es")[:2].lower(), STRINGS["en"])
