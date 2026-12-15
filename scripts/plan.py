"""Read two Git snapshots and suggest review locations. No source text in output."""
import argparse
import json
import re
import subprocess
from pathlib import Path

if __package__:
    from .policy import Policy, DEFAULT
else:
    from policy import Policy, DEFAULT

SIGNALS = {
    "FE-REACT": r"\b(?:React|useEffect|useCallback|useState|useReducer|useMemo)\b",
    "FE-PERF": r"\b(?:import\(|preload|Suspense|requestAnimationFrame|loading=.lazy)",
    "FE-CSS": r"<style\b|\.s?css\b",
    "FE-HTML": r"<[a-zA-Z][\w-]*(?:\s|/?>)",
    "FE-ENG": r"\b(?:vitest|jest|describe|test|it|expect|assert|playwright)\s*[(.]",
    "FE-TS": r"""<script[^>]*\blang=['"]tsx?['"]""",
    "FE-ASYNC": r"\b(?:async|await|Promise|fetch|axios|loading|pending|AbortController)\b|\.(?:then|catch|finally)\s*\(",
    "FE-VUE": r"\b(?:watch|watchEffect|defineProps|defineModel|defineEmits|onUnmounted|onMounted|vue)\b|v-model",
    "FE-PINIA": r"\b(?:pinia|defineStore|storeToRefs|use\w*Store)\b",
    "FE-ROUTE": r"\b(?:useRoute|onBeforeRouteUpdate|beforeEnter|route\.params|vue-router)\b",
    "FE-TRACK": r"\b(?:track\w*|analytics|telemetry|metric\w*|reportEvent)\b",
    "FE-WS": r"websocket|\.onmessage\b|\bsocket\b|\back\b",
    "FE-CHAT": r"sendMessage|conversation|messageId|chatId",
    "FE-VOICE": r"voice|mediarecorder|transcript|startrecord|getusermedia",
    "FE-H5": r"van-list|pageSize|loadMore|cursor",
    "FE-UI": r"dialog|modal|focus|tabindex",
    "FE-FORM": r"<form\b|submit|composition(?:start|end)|isComposing",
}
PATTERNS = {k: re.compile(v, re.I) for k, v in SIGNALS.items()}



def locate(diff):
    old = new = None
    hits = {}
    for line in diff.splitlines():
        hunk = re.match(rb"^@@ -(\d+)(?:,\d+)? \+(\d+)(?:,\d+)? @@", line)
        if hunk:
            old, new = map(int, hunk.groups())
        elif old is not None and line.startswith((b"-", b"+")):
            removed = line.startswith(b"-")
            label = "base" if removed else "head"
            value = line[1:].decode("utf-8", "replace")
            for key, pattern in PATTERNS.items():
                if pattern.search(value):
                    hits.setdefault(key, {}).setdefault(label, []).append(old if removed else new)
            old += int(removed)
            new += int(not removed)
        elif old is not None and line.startswith(b" "):
            old += 1
            new += 1
    return hits


def route(path, hits, deps, context=''):
    file = Path(path)
    name, ext = file.name.lower(), file.suffix.lower()
    groups = []
    topics = {k.split("-")[1] for k in hits}
    js = ext in (".vue", ".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs", ".mts", ".cts")
    if ext == ".vue" and PATTERNS["FE-TS"].search(context):
        topics.add("TS")
    for topic, source in (("REACT", "react"), ("VUE", "vue"), ("PINIA", "pinia"), ("ROUTE", "vue-router")):
        if re.search(r"""(?:from\s*|require\(\s*)['"]""" + source + r"""['"]""", context):
            topics.add(topic)
    vue = ext == ".vue" or bool(topics & {"VUE", "PINIA", "ROUTE"})
    if js:
        groups.append("core")
    if ext in (".ts", ".tsx", ".mts", ".cts") or "TS" in topics:
        groups.append("typescript")
    if vue:
        groups.append("vue")
    if "PINIA" in topics or ("pinia" in deps and re.search(r"(^|/)stores?/", path)):
        groups.append("pinia")
    if "ROUTE" in topics or ("vue-router" in deps and "router" in path):
        groups.append("router")
    if "REACT" in topics or (ext in (".jsx", ".tsx") and "react" in deps):
        groups.append("react")
    if ext in (".html", ".htm") or "HTML" in topics:
        groups.append("html")
    if ext in (".css", ".scss", ".sass", ".less") or "CSS" in topics:
        groups.append("css")
    for group, keys, hint in [
        ("async", {"ASYNC"}, r"api|fetch|request|https?"),
        ("tracking", {"TRACK"}, r"track|analytics|telemetry"),
        ("interaction", {"FORM", "UI"}, r"dialog|modal|form"),
        ("socket", {"WS"}, r"socket"),
        ("media", {"VOICE", "CHAT"}, r"voice|chat|record|message"),
        ("mobile", {"H5"}, r"mobile|touch"),
        ("performance", {"PERF"}, r"performance|bundle"),
        ("engineering", {"ENG"}, r"config|test|spec|package|\.lock|lock\.yaml"),
    ]:
        if topics & keys or re.search(hint, name):
            groups.append(group)
    return groups


def plan(repo, base, head, config=DEFAULT, details=False):
    policy = Policy(config)
    def git(*args):
        return subprocess.check_output(["git", "--no-pager", "--literal-pathspecs", *args], cwd=repo)

    def resolve(ref):
        return git("rev-parse", "--verify", "--end-of-options", ref + "^{commit}").decode().strip()

    left, right = resolve(base), resolve(head)
    root = Path(git("rev-parse", "--show-toplevel").decode().rstrip("\n"))
    repo = root
    diff = ("diff", "--no-ext-diff", "--no-textconv", "--no-renames", "--no-color")
    paths = git(*diff, "--name-only", "-z", left, right, "--").split(b"\0")
    files, skipped, warnings = [], [], []
    manifests, snapshots = {}, {}
    for rev in (left, right):
        snapshots[rev] = set(git("ls-tree", "-r", "-z", "--name-only", rev).split(b"\0"))
        for name in snapshots[rev]:
            if name.split(b"/")[-1] == b"package.json":
                manifests[rev, Path(name.decode("utf-8", "surrogateescape"))] = None

    def dependencies(path):
        result = set()
        for rev in (right, left):
            for parent in Path(path).parents:
                key = rev, parent / "package.json"
                if key not in manifests:
                    continue
                if manifests[key] is None:
                    try:
                        obj = json.loads(git("show", f"{rev}:{key[1].as_posix()}"))
                        manifests[key] = {k for field in ("dependencies", "devDependencies", "peerDependencies")
                                          for k in obj.get(field, {}).keys()}
                    except (AttributeError, ValueError, UnicodeError):
                        warnings.append(f"Invalid manifest: {rev}:{key[1]}")
                        manifests[key] = set()
                result.update(manifests[key])
                break
        return result
    for raw in filter(None, paths):
        path = raw.decode("utf-8", "surrogateescape")
        if policy.omitted(path):
            skipped.append(path)
            continue
        patch = git(*diff, "--unified=0", left, right, "--", path)
        hits = locate(patch)
        context = ""
        if path.endswith((".vue", ".js", ".jsx", ".ts", ".tsx")):
            for rev in (left, right):
                if raw in snapshots[rev]:
                    context += git("show", rev + ":" + path).decode("utf-8", "replace") + "\n"
        groups = route(path, hits, dependencies(path), context)
        keys = policy.select(path, groups)
        files.append({"path": path, "rules": groups, "signals": hits, "ids": keys})
    selected = sorted({k for item in files for k in item["ids"]})
    return {"base": left, "head": right, "files": files, "excluded": skipped,
            "warnings": warnings, "overrides": policy.levels, "disabled": policy.disabled,
            "catalog": {k: policy.describe(k) for k in selected if details or k.startswith("TEAM-")}}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path.cwd())
    parser.add_argument("--base", required=True, help="exact earlier commit or ref")
    parser.add_argument("--head", default="HEAD", help="exact later commit or ref")
    parser.add_argument("--config", type=Path, default=DEFAULT)
    parser.add_argument("--details", action="store_true", help="Include selected rule text once")
    args = parser.parse_args()
    try:
        print(json.dumps(plan(args.repo, args.base, args.head, args.config, args.details), indent=2))
    except (ValueError, OSError, subprocess.CalledProcessError) as error:
        parser.error(str(error))
