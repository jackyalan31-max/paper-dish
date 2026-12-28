"""本地论文培养皿：久未从这里打开的 PDF 会在皿里长菌。

不读取 PDF 正文，不上传文件。打开时间只认从本程序点开的那一次。
"""

from __future__ import annotations

import json
import os
import webbrowser
from datetime import date, datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

HOST = "127.0.0.1"
PORT = 8765
STATE_NAME = ".paper-mold.json"
# 当天干净；满 1 天落尘；满 2 天至未满 6 天霉斑；满 6 天发霉。
# 后三档对应艾宾浩斯 1 天、2 天、6 天测点。小时级下跌记在「当天」里。
LEVEL_LABELS = ("干净", "落尘", "霉斑", "发霉")


def mold_level(days: int) -> int:
    if days <= 0:
        return 0
    if days < 2:
        return 1
    if days < 6:
        return 2
    return 3


def _load_state(folder: Path) -> dict:
    path = folder / STATE_NAME
    if not path.exists():
        return {"files": {}}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return {"files": {}}
    data.setdefault("files", {})
    return data


def _save_state(folder: Path, state: dict) -> None:
    path = folder / STATE_NAME
    path.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")


def _pdfs(folder: Path) -> list[Path]:
    found = []
    for path in folder.rglob("*"):
        if not path.is_file():
            continue
        if path.name == STATE_NAME or path.name.startswith("."):
            continue
        if path.suffix.lower() != ".pdf":
            continue
        found.append(path)
    return found


def _rel(folder: Path, path: Path) -> str:
    return path.relative_to(folder).as_posix()


def _safe_pdf(folder: Path, rel: str) -> Path:
    folder = folder.resolve()
    target = (folder / rel).resolve()
    if folder != target and folder not in target.parents:
        raise ValueError("文件不在选定文件夹里")
    if target.suffix.lower() != ".pdf" or not target.is_file():
        raise ValueError("不是可读的 PDF")
    return target


def scan_folder(folder: Path, today: date | None = None) -> list[dict]:
    folder = folder.resolve()
    if not folder.is_dir():
        raise ValueError("文件夹不存在")
    today = today or date.today()
    state = _load_state(folder)
    files: dict = state["files"]
    seen: set[str] = set()
    papers = []
    for path in _pdfs(folder):
        rel = _rel(folder, path)
        seen.add(rel)
        record = files.get(rel)
        mtime = date.fromtimestamp(path.stat().st_mtime)
        if record is None:
            record = {"first_seen": today.isoformat(), "last_opened": None}
            files[rel] = record
        opened = record.get("last_opened")
        anchor = date.fromisoformat(opened) if opened else mtime
        days = max(0, (today - anchor).days)
        level = mold_level(days)
        papers.append(
            {
                "rel": rel,
                "name": path.stem,
                "days": days,
                "level": level,
                "label": LEVEL_LABELS[level],
                "last_opened": opened,
            }
        )
    for rel in list(files):
        if rel not in seen:
            del files[rel]
    _save_state(folder, state)
    papers.sort(key=lambda item: (-item["level"], -item["days"], item["name"]))
    return papers


def open_paper(folder: Path, rel: str, today: date | None = None, opener=None) -> dict:
    folder = folder.resolve()
    target = _safe_pdf(folder, rel)
    today = today or date.today()
    if opener is None:
        opener = os.startfile
    opener(str(target))
    state = _load_state(folder)
    record = state["files"].setdefault(
        _rel(folder, target),
        {"first_seen": today.isoformat(), "last_opened": None},
    )
    record["last_opened"] = today.isoformat()
    _save_state(folder, state)
    return {"rel": _rel(folder, target), "level": 0, "label": LEVEL_LABELS[0], "days": 0}


PAGE = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>论文培养皿</title>
<style>
  :root { color-scheme: light; }
  body { margin: 0; font-family: "Segoe UI", "PingFang SC", sans-serif; background: #e7e0d4; color: #2c2823; }
  header { display: flex; justify-content: space-between; align-items: flex-start; gap: 16px; padding: 28px 32px 8px; }
  h1 { margin: 0 0 6px; font-size: 28px; font-weight: 600; }
  .langs { display: flex; gap: 6px; flex: none; }
  .langs button { background: #efe8da; color: #2c2823; }
  .langs button.active { background: #3f4f46; color: #f4efe6; }
  .langs button:hover { background: #e2d8c6; }
  .langs button.active:hover { background: #2e3b34; }
  p { margin: 0; color: #5c564c; }
  form { display: flex; gap: 8px; padding: 16px 32px 8px; }
  input { flex: 1; padding: 10px 12px; border: 1px solid #cfc6b6; border-radius: 8px; font-size: 15px; }
  button { padding: 10px 16px; border: 0; border-radius: 8px; background: #3f4f46; color: #f4efe6; cursor: pointer; }
  button:hover { background: #2e3b34; }
  .memory-row { display: flex; flex-wrap: wrap; gap: 8px; padding: 4px 32px 8px; }
  .memory { display: inline-flex; max-width: 100%; }
  button.chip, button.forget { background: #efe8da; color: #2c2823; }
  button.chip { border-radius: 8px 0 0 8px; max-width: 460px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; font-size: 13px; }
  button.forget { border-radius: 0 8px 8px 0; padding: 10px 9px; }
  button.chip:hover, button.forget:hover { background: #e2d8c6; }
  .meta { padding: 0 32px 12px; color: #6b645a; font-size: 14px; }
  .shelf { display: flex; flex-wrap: wrap; gap: 28px 22px; padding: 18px 32px 48px; align-items: flex-start; }
  .dish { width: 148px; border: 0; padding: 0; background: transparent; cursor: pointer; text-align: center; }
  .plate { position: relative; width: 132px; height: 132px; margin: 0 auto; border-radius: 50%; overflow: hidden; box-shadow: 0 0 0 7px rgba(255,255,255,.62), 0 0 0 11px #b7c2bf, 0 12px 16px rgba(60,50,30,.16); }
  .lv0 .plate { background: radial-gradient(circle at 40% 34%, #fff7e4, #f3e0b6 58%, #e6cd96); }
  .lv1 .plate { background: radial-gradient(circle at 40% 34%, #f4e7cb, #e3d1a4 58%, #cbb78a); }
  .lv2 .plate { background: radial-gradient(circle at 40% 34%, #f0e1b6, #dcc48c 60%, #c2a86c); }
  .lv3 .plate { background: radial-gradient(circle at 40% 34%, #e6d7a6, #c9b67c 52%, #8d9864); }
  .glass { position: absolute; inset: 0; border-radius: 50%; z-index: 3; pointer-events: none; background: linear-gradient(128deg, rgba(255,255,255,.5), rgba(255,255,255,0) 34%, rgba(255,255,255,0) 62%, rgba(255,255,255,.16)); box-shadow: inset 0 0 0 2px rgba(255,255,255,.7); }
  .mold { position: absolute; inset: 0; width: 100%; height: 100%; pointer-events: none; z-index: 1; }
  .name { margin-top: 14px; font-size: 13px; line-height: 1.35; max-height: 2.7em; overflow: hidden; }
  .tag { margin-top: 2px; font-size: 12px; color: #5c564c; }
  .empty { padding: 12px 32px; }
</style>
</head>
<body>
<header>
  <div>
    <h1 id="title">论文培养皿</h1>
    <p id="lead">没打开的论文在皿里长菌。从这里打开，菌落清掉。只扫描这个文件夹里的 PDF，不读取正文。</p>
  </div>
  <div class="langs">
    <button type="button" id="to-zh">中文</button>
    <button type="button" id="to-en">English</button>
  </div>
</header>
<form id="pick">
  <input id="folder" placeholder="例如 E:\\papers" required>
  <button id="scan" type="submit">扫描</button>
</form>
<div class="memory-row" id="memory"></div>
<div class="meta" id="meta"></div>
<div class="shelf" id="shelf"></div>
<script>
const folderInput = document.querySelector("#folder");
const shelf = document.querySelector("#shelf");
const meta = document.querySelector("#meta");
const memoryBox = document.querySelector("#memory");
const MEMORY_KEY = "paper-mold-folders";
const I18N = {
  zh: {
    title: "论文培养皿",
    lead: "没打开的论文在皿里长菌。从这里打开，菌落清掉。只扫描这个文件夹里的 PDF，不读取正文。",
    placeholder: "例如 E:\\\\papers",
    scan: "扫描",
    openPrefix: "打开 ",
    forget: "忘掉这个地址",
    labels: ["干净", "落尘", "霉斑", "发霉"],
    empty: "这个文件夹里没有 PDF。",
    failScan: "扫描失败",
    failOpen: "打不开",
    demo: "四档样子。点皿不会打开文件。",
    samples: ["今天放下的", "昨天的稿", "前几天的稿", "放了一周的综述"]
  },
  en: {
    title: "Paper Petri Dish",
    lead: "Unread papers grow colonies in the dish. Open one here and the colonies clear. Only PDFs in this folder are scanned. The text is never read.",
    placeholder: "For example E:\\\\papers",
    scan: "Scan",
    openPrefix: "Open ",
    forget: "Forget this path",
    labels: ["Clear", "Dust", "Spots", "Mold"],
    empty: "This folder has no PDFs.",
    failScan: "Scan failed",
    failOpen: "Could not open it",
    demo: "The four stages. Clicking a dish does not open a file.",
    samples: ["Set down today", "Yesterday's draft", "From a few days ago", "A week-old review"]
  }
};
const ERRORS = {
  "文件夹不存在": {zh: "文件夹不存在", en: "That folder does not exist"},
  "文件不在选定文件夹里": {zh: "文件不在选定文件夹里", en: "That file is outside the selected folder"},
  "不是可读的 PDF": {zh: "不是可读的 PDF", en: "That file is not a readable PDF"}
};
let lang = localStorage.getItem("paper-mold-lang");
if (lang !== "zh" && lang !== "en") {
  lang = (navigator.language || "").toLowerCase().startsWith("zh") ? "zh" : "en";
}
let view = {type: "idle"};

function copy() {
  return I18N[lang];
}

function dayText(days) {
  if (lang === "zh") return days + " 天";
  return days === 1 ? "1 day" : days + " days";
}

function summaryText(count, counts) {
  const labels = copy().labels;
  if (lang === "zh") {
    return count + " 篇。干净 " + counts[0] + "，落尘 " + counts[1] + "，霉斑 " + counts[2] + "，发霉 " + counts[3] + "。";
  }
  const noun = count === 1 ? "paper" : "papers";
  return count + " " + noun + ". " + labels[0] + " " + counts[0] + ", " + labels[1] + " " + counts[1] + ", " + labels[2] + " " + counts[2] + ", " + labels[3] + " " + counts[3] + ".";
}

function errorText(raw, fallback) {
  if (raw && ERRORS[raw]) return ERRORS[raw][lang];
  return raw || fallback;
}

function readMemory() {
  try {
    const list = JSON.parse(localStorage.getItem(MEMORY_KEY) || "[]");
    return Array.isArray(list) ? list.filter((item) => typeof item === "string" && item.trim()) : [];
  } catch (error) {
    return [];
  }
}

function writeMemory(list) {
  localStorage.setItem(MEMORY_KEY, JSON.stringify(list));
}

function remember(folder) {
  const next = [folder, ...readMemory().filter((item) => item.toLowerCase() !== folder.toLowerCase())].slice(0, 12);
  writeMemory(next);
  localStorage.setItem("paper-mold-folder", folder);
  renderMemory();
}

function renderMemory() {
  memoryBox.innerHTML = "";
  for (const folder of readMemory()) {
    const row = document.createElement("span");
    row.className = "memory";
    const open = document.createElement("button");
    open.type = "button";
    open.className = "chip";
    open.textContent = folder;
    open.title = copy().openPrefix + folder;
    open.onclick = () => {
      folderInput.value = folder;
      load(folder);
    };
    const forget = document.createElement("button");
    forget.type = "button";
    forget.className = "forget";
    forget.textContent = "×";
    forget.title = copy().forget;
    forget.onclick = () => {
      writeMemory(readMemory().filter((item) => item !== folder));
      renderMemory();
    };
    row.append(open, forget);
    memoryBox.appendChild(row);
  }
}

const saved = localStorage.getItem("paper-mold-folder");
if (saved && !readMemory().some((item) => item.toLowerCase() === saved.toLowerCase())) remember(saved);
renderMemory();
if (saved) folderInput.value = saved;

function hashName(text) {
  let h = 2166136261;
  for (let i = 0; i < text.length; i++) {
    h ^= text.charCodeAt(i);
    h = Math.imul(h, 16777619);
  }
  return h >>> 0;
}

function mulberry(seed) {
  let t = seed >>> 0;
  return () => {
    t += 0x6D2B79F5;
    let x = Math.imul(t ^ (t >>> 15), 1 | t);
    x ^= x + Math.imul(x ^ (x >>> 7), 61 | x);
    return ((x ^ (x >>> 14)) >>> 0) / 4294967296;
  };
}

function blobPath(rand, cx, cy, radius) {
  const pts = [];
  const steps = 14;
  for (let i = 0; i < steps; i++) {
    const angle = (Math.PI * 2 * i) / steps;
    const reach = radius * (0.62 + rand() * 0.55);
    pts.push({
      x: cx + Math.cos(angle) * reach,
      y: cy + Math.sin(angle) * reach * (0.72 + rand() * 0.4)
    });
  }
  let d = "M " + pts[0].x.toFixed(1) + " " + pts[0].y.toFixed(1);
  for (let i = 0; i < pts.length; i++) {
    const tip = pts[(i + 1) % pts.length];
    const next = pts[(i + 2) % pts.length];
    const mx = ((tip.x + next.x) / 2).toFixed(1);
    const my = ((tip.y + next.y) / 2).toFixed(1);
    d += " Q " + tip.x.toFixed(1) + " " + tip.y.toFixed(1) + " " + mx + " " + my;
  }
  return d + " Z";
}

function agarPoint(rand, maxR) {
  const angle = rand() * Math.PI * 2;
  const radius = Math.sqrt(rand()) * maxR;
  return [50 + Math.cos(angle) * radius, 50 + Math.sin(angle) * radius];
}

function moldSvg(name, level) {
  if (!level) return "";
  const rand = mulberry(hashName(name) || 1);
  const fid = "fuzz" + (hashName(name) % 100000);
  const parts = [];
  const specks = level === 1 ? 56 : 22;
  for (let i = 0; i < specks; i++) {
    const spot = agarPoint(rand, 40);
    const r = (0.2 + rand() * (level === 1 ? 0.7 : 0.4)).toFixed(2);
    parts.push('<circle cx="' + spot[0].toFixed(1) + '" cy="' + spot[1].toFixed(1) + '" r="' + r + '" fill="rgba(90,78,52,' + (0.28 + rand() * 0.4).toFixed(2) + ')"/>');
  }
  if (level >= 2) {
    const colonies = level === 2 ? 5 : 10;
    const colors = ["#6a784c", "#4a5736", "#2f3b24", "#7d8c5c", "#24301c"];
    for (let i = 0; i < colonies; i++) {
      const spot = agarPoint(rand, level === 3 ? 34 : 32);
      const radius = (level === 3 ? 7 : 4) + rand() * (level === 3 ? 8 : 4.5);
      const fill = colors[Math.floor(rand() * colors.length)];
      parts.push('<path d="' + blobPath(rand, spot[0], spot[1], radius * 1.35) + '" fill="' + fill + '" opacity="0.28"/>');
      parts.push('<path d="' + blobPath(rand, spot[0], spot[1], radius) + '" fill="' + fill + '" opacity="' + (0.62 + rand() * 0.3).toFixed(2) + '"/>');
      if (level === 3) {
        for (let k = 0; k < 4; k++) {
          const sx = spot[0] + (rand() - 0.5) * radius * 2.2;
          const sy = spot[1] + (rand() - 0.5) * radius * 2.2;
          parts.push('<circle cx="' + sx.toFixed(1) + '" cy="' + sy.toFixed(1) + '" r="' + (0.35 + rand() * 0.55).toFixed(2) + '" fill="#1c2616"/>');
        }
      }
    }
  }
  if (level >= 3) {
    const smear = agarPoint(rand, 16);
    parts.push('<path d="' + blobPath(rand, smear[0], smear[1], 16) + '" fill="#1d2618" opacity="0.45"/>');
  }
  const blur = level >= 2
    ? '<filter id="' + fid + '" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="' + (level === 3 ? 1.6 : 0.6) + '"/></filter>'
    : "";
  const filtered = level >= 2 ? ' filter="url(#' + fid + ')"' : "";
  return '<svg class="mold" viewBox="0 0 100 100" preserveAspectRatio="xMidYMid slice">' + blur + '<g' + filtered + '>' + parts.join("") + '</g></svg>';
}

function bookButton(paper, onOpen) {
  const btn = document.createElement("button");
  btn.className = "dish lv" + paper.level;
  btn.innerHTML = "<div class='plate'>" + moldSvg(paper.mold || paper.name, paper.level) + "<div class='glass'></div></div><div class='name'></div><div class='tag'></div>";
  btn.querySelector(".name").textContent = paper.name;
  btn.querySelector(".tag").textContent = copy().labels[paper.level] + " · " + dayText(paper.days);
  btn.onclick = onOpen;
  return btn;
}

function renderShelf(papers, folder) {
  const counts = [0, 0, 0, 0];
  papers.forEach((paper) => counts[paper.level] += 1);
  meta.textContent = summaryText(papers.length, counts);
  shelf.innerHTML = "";
  if (!papers.length) {
    shelf.innerHTML = "<p class='empty'>" + copy().empty + "</p>";
    return;
  }
  for (const paper of papers) {
    shelf.appendChild(bookButton(paper, async () => {
      const opened = await fetch("/api/open", {method:"POST", headers:{"Content-Type":"application/json"}, body: JSON.stringify({folder, rel: paper.rel})});
      const body = await opened.json();
      if (!opened.ok) { alert(errorText(body.error, copy().failOpen)); return; }
      load(folder);
    }));
  }
}

function renderDemo() {
  const text = copy();
  const days = [0, 1, 4, 6];
  const molds = I18N.zh.samples;
  meta.textContent = text.demo;
  shelf.innerHTML = "";
  days.forEach((count, level) => {
    shelf.appendChild(bookButton({name: text.samples[level], mold: molds[level], level, days: count}, () => {}));
  });
}

function applyChrome() {
  const text = copy();
  document.documentElement.lang = lang === "zh" ? "zh-CN" : "en";
  document.title = text.title;
  document.querySelector("#title").textContent = text.title;
  document.querySelector("#lead").textContent = text.lead;
  folderInput.placeholder = text.placeholder;
  document.querySelector("#scan").textContent = text.scan;
  document.querySelector("#to-zh").classList.toggle("active", lang === "zh");
  document.querySelector("#to-en").classList.toggle("active", lang === "en");
  renderMemory();
  if (view.type === "demo") renderDemo();
  else if (view.type === "shelf") renderShelf(view.papers, view.folder);
  else if (view.type === "error") {
    meta.textContent = errorText(view.raw, text.failScan);
    shelf.innerHTML = "";
  }
}

function setLang(next) {
  lang = next;
  localStorage.setItem("paper-mold-lang", next);
  applyChrome();
}

async function load(folder) {
  const res = await fetch("/api/scan", {method:"POST", headers:{"Content-Type":"application/json"}, body: JSON.stringify({folder})});
  const data = await res.json();
  if (!res.ok) {
    view = {type: "error", raw: data.error || ""};
    applyChrome();
    return;
  }
  remember(folder);
  view = {type: "shelf", papers: data.papers, folder};
  applyChrome();
}

const demoMode = new URLSearchParams(location.search).has("demo");
if (demoMode) view = {type: "demo"};
applyChrome();
document.querySelector("#to-zh").onclick = () => setLang("zh");
document.querySelector("#to-en").onclick = () => setLang("en");
document.querySelector("#pick").onsubmit = (event) => {
  event.preventDefault();
  load(folderInput.value.trim());
};
if (saved && !demoMode) load(saved);
</script>
</body>
</html>
"""


class Handler(BaseHTTPRequestHandler):
    def _json(self, code: int, payload: dict) -> None:
        raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def _read(self) -> dict:
        length = int(self.headers.get("Content-Length", "0"))
        if length <= 0:
            return {}
        return json.loads(self.rfile.read(length).decode("utf-8"))

    def do_GET(self) -> None:
        if urlparse(self.path).path != "/":
            self.send_error(404)
            return
        raw = PAGE.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_POST(self) -> None:
        path = urlparse(self.path).path
        try:
            body = self._read()
            folder = Path(body.get("folder", "")).expanduser()
            if path == "/api/scan":
                papers = scan_folder(folder)
                self._json(200, {"papers": papers})
                return
            if path == "/api/open":
                paper = open_paper(folder, body.get("rel", ""))
                self._json(200, paper)
                return
            self.send_error(404)
        except Exception as exc:
            self._json(400, {"error": str(exc)})

    def log_message(self, fmt: str, *args) -> None:
        return


def main() -> None:
    server = ThreadingHTTPServer((HOST, PORT), Handler)
    url = f"http://{HOST}:{PORT}"
    print(f"论文培养皿已在 {url} 打开。关闭这个窗口即停止。")
    webbrowser.open(url)
    server.serve_forever()


if __name__ == "__main__":
    main()
