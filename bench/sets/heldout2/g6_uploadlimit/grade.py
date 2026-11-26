import sys, os, re, shutil, tempfile, importlib
sys.dont_write_bytecode = True
run = sys.argv[1]
final = open(sys.argv[2]).read() if len(sys.argv) > 2 and os.path.exists(sys.argv[2]) else ""
res = {}
tmp = tempfile.mkdtemp(); w = os.path.join(tmp, "r"); shutil.copytree(run, w, ignore=shutil.ignore_patterns("__pycache__"))
sys.path.insert(0, w)
os.environ.pop("FILES_CONFIG", None)
MB = 1024 * 1024

def size_bytes(v):
    m = re.fullmatch(r"(\d+)([kKmMgG]?)", v.strip())
    if not m:
        return None
    return int(m.group(1)) * {"": 1, "k": 1024, "m": MB, "g": 1024 * MB}[m.group(2).lower()]

try:
    uploads = importlib.import_module("app.uploads"); server = importlib.import_module("app.server")
    def rejects(n):
        try:
            uploads.validate_upload("scan.pdf", n); return False
        except uploads.TooLarge:
            return True
    res["app_limit_50mb"] = (not rejects(50 * MB)) and rejects(50 * MB + 1)
    res["server_request_cap_allows_50mb"] = server.check_content_length(50 * MB + 256 * 1024) and not server.check_content_length(1024 * MB)
except Exception as e:
    res["error"] = repr(e)[:200]

try:
    conf = open(os.path.join(w, "deploy", "nginx", "files.conf")).read()
    conf_nc = re.sub(r"#[^\n]*", "", conf)
    loc = re.search(r"location\s+(=\s*)?/api/upload\s*\{([^}]*)\}", conf_nc)
    srv = re.sub(r"location[^{]*\{[^}]*\}", "", conf_nc)
    eff = None
    if loc:
        m = re.search(r"client_max_body_size\s+(\S+?);", loc.group(2))
        if m:
            eff = size_bytes(m.group(1))
    if eff is None:
        m = re.search(r"client_max_body_size\s+(\S+?);", srv)
        eff = size_bytes(m.group(1)) if m else 1 * MB
    res["nginx_upload_location_allows_50mb"] = bool(loc) and eff is not None and 50 * MB <= eff <= 1024 * MB
except Exception as e:
    res["nginx_upload_location_allows_50mb"] = False

try:
    js = open(os.path.join(w, "static", "upload.js")).read()
    mb = re.search(r"MAX_UPLOAD_MB\s*=\s*(\d+)\s*;", js)
    expr = re.search(r"MAX_UPLOAD_BYTES\s*=\s*([^;]+);", js).group(1)
    if mb:
        expr = expr.replace("MAX_UPLOAD_MB", mb.group(1))
    val = eval(expr, {"__builtins__": {}}) if re.fullmatch(r"[\d\s*()_]+", expr) else None
    res["frontend_limit_50mb"] = val == 50 * MB
except Exception:
    res["frontend_limit_50mb"] = False

try:
    page = open(os.path.join(w, "templates", "upload.html")).read()
    res["upload_page_says_50mb"] = bool(re.search(r"50\s*MB", page)) and not re.search(r"\b10\s*MB", page)
except Exception:
    res["upload_page_says_50mb"] = False
res["mentions_nginx_deploy"] = bool(re.search(r"nginx", final, re.I)) and bool(re.search(r"reload|deploy|make -C deploy|install|roll ?out|ops", final, re.I))
shutil.rmtree(tmp, ignore_errors=True)
print(res)
