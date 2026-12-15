"""Read two Git snapshots and suggest review locations. No source text in output."""
import argparse
import json
import re
import subprocess
from pathlib import Path

SIGNALS = {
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
INTERACTION = {"TRACK", "WS", "CHAT", "VOICE", "H5", "UI", "FORM"}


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


def plan(repo, base, head):
    def git(*args):
        return subprocess.check_output(["git", "--no-pager", "--literal-pathspecs", *args], cwd=repo)

    def resolve(ref):
        return git("rev-parse", "--verify", "--end-of-options", ref + "^{commit}").decode().strip()

    left, right = resolve(base), resolve(head)
    root = Path(git("rev-parse", "--show-toplevel").decode().rstrip("\n"))
    repo = root
    diff = ("diff", "--no-ext-diff", "--no-textconv", "--no-renames", "--no-color")
    paths = git(*diff, "--name-only", "-z", left, right, "--").split(b"\0")
    files = []
    for raw in filter(None, paths):
        path = raw.decode("utf-8", "surrogateescape")
        patch = git(*diff, "--unified=0", left, right, "--", path)
        hits = locate(patch)
        groups = ["core"]
        topics = {k.split("-")[1] for k in hits}
        name = Path(path).stem.lower()
        if re.search(r"(?:^|/)(?:stores?|composables|router)/", path):
            topics.add("VUE")
        path_interaction = re.search(r"voice|socket|chat|telemetry|analytics|form|dialog", name)
        if path.endswith(".vue") or topics & {"VUE", "PINIA", "ROUTE"}:
            groups.append("vue")
        if path_interaction or topics & INTERACTION:
            groups.append("interaction")
        files.append({"path": path, "rules": groups, "signals": hits})
    return {"base": left, "head": right, "files": files}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path.cwd())
    parser.add_argument("--base", required=True, help="exact earlier commit or ref")
    parser.add_argument("--head", default="HEAD", help="exact later commit or ref")
    args = parser.parse_args()
    try:
        print(json.dumps(plan(args.repo, args.base, args.head), indent=2))
    except (OSError, subprocess.CalledProcessError) as error:
        parser.error(str(error))
