"""Trusted, explicitly supplied policy for review selection."""
from functools import lru_cache
from pathlib import Path
import re
import tomllib

ROOT = Path(__file__).resolve().parents[1]
DEFAULT = ROOT / "config/review.toml"


def catalog():
    result = {}
    for file in sorted((ROOT / "rules").glob("*.md")):
        for line in file.read_text(encoding="utf-8").splitlines():
            if line.startswith("| FE-"):
                key, level, check, verify, source = map(str.strip, line[1:-1].split("|"))
                if key in result:
                    raise ValueError(f"Duplicate rule {key}")
                grade, severity = level.split()
                result[key] = dict(group=file.stem, grade=grade, severity=severity,
                                   source=source, check=check, verify=verify)
    return result


def matches(path, pattern):
    parts, glob = path.split("/"), pattern.split("/")

    @lru_cache(None)
    def visit(i, j):
        if j == len(glob):
            return i == len(parts)
        if glob[j] == "**":
            return visit(i, j + 1) or (i < len(parts) and visit(i + 1, j))
        expr = re.escape(glob[j]).replace(r"\*", ".*")
        return i < len(parts) and bool(re.fullmatch(expr, parts[i], re.S)) and visit(i + 1, j + 1)

    return visit(0, 0)


def strings(values):
    return isinstance(values, list) and all(isinstance(v, str) and v.strip() for v in values)


class Policy:
    def __init__(self, path=DEFAULT):
        self.rules = catalog()
        cfg = tomllib.loads(Path(path).read_text(encoding="utf-8"))
        unknown = cfg.keys() - {"rule", "disabled", "exclude", "severity"}
        if unknown:
            raise ValueError(f"Unknown settings: {sorted(unknown)}")
        self.disabled = cfg.get("disabled", [])
        self.exclude = cfg.get("exclude", [])
        self.levels = cfg.get("severity", {})
        custom = cfg.get("rule", [])
        if not (strings(self.disabled) and strings(self.exclude)
                and isinstance(self.levels, dict) and isinstance(custom, list)):
            raise ValueError("Invalid disabled, exclude, severity or rule type")
        fields = {"id", "paths", "grade", "severity", "source", "check", "verify"}
        for rule in custom:
            if (not isinstance(rule, dict) or set(rule) != fields
                    or not strings([rule[k] for k in fields - {"paths"}])
                    or not strings(rule["paths"]) or not rule["paths"]
                    or rule["grade"] not in ("强制", "推荐")
                    or rule["severity"] not in ("P0", "P1", "P2", "P3")
                    or not re.fullmatch(r"TEAM-[A-Z0-9]+-\d{3}", rule["id"])
                    or rule["id"] in self.rules):
                raise ValueError("Invalid or duplicate TEAM rule")
            self.rules[rule["id"]] = dict(rule, group="team")
        invalid = (set(self.disabled) | set(self.levels)) - self.rules.keys()
        if invalid or any(v not in ("P0", "P1", "P2", "P3") for v in self.levels.values()):
            raise ValueError(f"Unknown rule or invalid severity: {sorted(invalid)}")

    def omitted(self, path):
        return any(matches(path, p) for p in self.exclude)

    def select(self, path, groups):
        if self.omitted(path):
            return []
        return [k for k, v in self.rules.items() if k not in self.disabled and
                (v["group"] in groups or any(matches(path, p) for p in v.get("paths", [])))]

    def describe(self, key):
        item = self.rules[key]
        return dict(item, severity=self.levels.get(key, item["severity"]))
