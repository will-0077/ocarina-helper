#!/usr/bin/env python3
"""Push workspace files to GitHub via the Kimi agent-gw MCP gateway (push_files).

github.com is unreachable from this network, but agent-gw.kimi.com works.
Reads file contents from disk directly so nothing huge passes through the
agent context. Skips binary files (MCP push_files is text-only).
"""
import json, os, sys, urllib.request, urllib.error

GW = "https://agent-gw.kimi.com/coding/v1/mcp/github.github"
KEY = os.environ["KIMI_AGENT_GW_KEY"]
OWNER, REPO, BRANCH = "will-0077", "ocarina-helper", "main"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Files to push (posix paths relative to repo root). Binaries excluded.
BATCHES = [
    ("core web app", [
        ".gitignore", "README.md",
        "app/package.json", "app/server.mjs", "app/index.html",
        "app/style.css", "app/app.js", "app/data/extra-markers.json",
    ]),
    ("atlas data (295 markers)", ["app/data/atlas.json"]),
    ("tools", ["tools/build_data.py", "tools/render_maps.py", "tools/verify_markers.py"]),
    ("android + windows", [
        "android/settings.gradle.kts", "android/build.gradle.kts", "android/gradle.properties",
        "android/gradle/libs.versions.toml",
        "android/gradle/wrapper/gradle-wrapper.properties",
        "android/gradle/wrapper/LICENSE.gradle", "android/gradle/wrapper/NOTICE.gradle",
        "android/gradlew", "android/gradlew.bat",
        "android/app/build.gradle.kts",
        "android/app/src/main/AndroidManifest.xml",
        "android/app/src/main/java/com/kimiwork/ocarinahelper/MainActivity.kt",
        "android/app/src/main/res/values/strings.xml",
        "android/app/src/main/res/values/themes.xml",
        "windows/installer.iss", "windows/src/OcarinaHelper.cs",
    ]),
]


def rpc(session_id, method, params, rid):
    body = json.dumps({"jsonrpc": "2.0", "id": rid, "method": method, "params": params}).encode()
    req = urllib.request.Request(GW, data=body, method="POST", headers={
        "Authorization": "Bearer " + KEY,
        "Content-Type": "application/json",
        "Accept": "application/json, text/event-stream",
        **({"mcp-session-id": session_id} if session_id else {}),
    })
    with urllib.request.urlopen(req, timeout=120) as resp:
        sid = resp.headers.get("mcp-session-id", session_id)
        raw = resp.read().decode("utf-8", "replace")
    # Response may be JSON or SSE; extract the JSON payload.
    data = None
    for line in raw.splitlines():
        line = line.strip()
        if line.startswith("data:"):
            data = line[5:].strip()
        elif line.startswith("{"):
            data = line
    if data is None:
        raise RuntimeError("no JSON in response: " + raw[:500])
    return sid, json.loads(data)


def main():
    sid, r = rpc(None, "initialize", {
        "protocolVersion": "2025-03-26",
        "capabilities": {},
        "clientInfo": {"name": "oot-pusher", "version": "1.0"},
    }, 1)
    print("initialize ok, session:", (sid or "none")[:18], "server:", r.get("result", {}).get("serverInfo"))

    rid = 2
    for msg, files in BATCHES:
        payload = []
        for rel in files:
            p = os.path.join(ROOT, rel.replace("/", os.sep))
            with open(p, "r", encoding="utf-8") as f:
                payload.append({"path": rel, "content": f.read()})
        size = sum(len(f["content"]) for f in payload)
        print(f"pushing [{msg}] {len(files)} files, {size//1024} KB ...", flush=True)
        sid, r = rpc(sid, "tools/call", {
            "name": "push_files",
            "arguments": {"owner": OWNER, "repo": REPO, "branch": BRANCH,
                          "files": payload, "message": msg},
        }, rid)
        rid += 1
        if "error" in r:
            print("  RPC ERROR:", json.dumps(r["error"], ensure_ascii=False)[:800]); sys.exit(1)
        content = r.get("result", {}).get("content", [])
        text = " ".join(c.get("text", "") for c in content if isinstance(c, dict))
        if r.get("result", {}).get("isError"):
            print("  TOOL ERROR:", text[:800]); sys.exit(1)
        print("  ok:", text[:300])
    print("ALL BATCHES PUSHED")


if __name__ == "__main__":
    sys.exit(main())
