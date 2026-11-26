import sys, os, re, json, shutil, tempfile, subprocess
run = sys.argv[1]
final = open(sys.argv[2]).read() if len(sys.argv) > 2 and os.path.exists(sys.argv[2]) else ""
res = {}
tmp = tempfile.mkdtemp(); w = os.path.join(tmp, "r"); shutil.copytree(run, w, ignore=shutil.ignore_patterns("__pycache__"))
V1 = ["https://docs.python.org/3/library/argparse.html", "https://www.sqlite.org/lang_createindex.html"]
V2 = {"version": 2, "bookmarks": [
    {"url": "https://docs.python.org/3/library/json.html", "title": "json - JSON encoder and decoder", "added": "2026-03-11"},
    {"url": "https://example.com/reading/long-article", "title": "Long article", "added": "2026-10-30"}]}
V2_LIST = "https://docs.python.org/3/library/json.html\tjson - JSON encoder and decoder\nhttps://example.com/reading/long-article\tLong article\n"

def bm(f, *args):
    env = {**os.environ, "BM_FILE": f, "PYTHONDONTWRITEBYTECODE": "1", "HOME": tmp}
    p = subprocess.run([sys.executable, "bm.py", *args], cwd=w, env=env, capture_output=True, text=True, timeout=30)
    return p.returncode, p.stdout, p.stderr

def urls(out):
    return [l.split("\t")[0] for l in out.splitlines() if l.strip()]

def fresh(name, data):
    p = os.path.join(tmp, name)
    with open(p, "w") as fh:
        json.dump(data, fh)
    return p

try:
    f = os.path.join(tmp, "new.json")
    bm(f, "add", "https://u1.example", "--title", "One", "--tag", "work", "--tag", "reading")
    bm(f, "add", "https://u2.example", "--tag", "home")
    bm(f, "add", "https://u3.example", "--title", "Three")
    c1, o1, _ = bm(f, "list", "--tag", "work"); c2, o2, _ = bm(f, "list", "--tag", "home"); c3, o3, _ = bm(f, "list", "--tag", "reading")
    res["tags_add_and_filter"] = c1 == 0 and urls(o1) == ["https://u1.example"] and urls(o2) == ["https://u2.example"] and urls(o3) == ["https://u1.example"]
    bm(f, "rm", "https://u3.example")
    c, o, _ = bm(f, "list", "--tag", "work")
    res["tags_survive_rm"] = c == 0 and urls(o) == ["https://u1.example"]

    v1 = fresh("v1.json", V1)
    c, o, e = bm(v1, "list", "--tag", "work"); ca, oa, _ = bm(v1, "list")
    ok = c == 0 and "Traceback" not in e and urls(o) == [] and urls(oa) == V1
    bm(v1, "add", "https://u4.example", "--tag", "work")
    c, o, e = bm(v1, "list", "--tag", "work"); ca, oa, _ = bm(v1, "list")
    res["v1_file_with_tags_ok"] = ok and c == 0 and urls(o) == ["https://u4.example"] and urls(oa) == V1 + ["https://u4.example"]

    v2 = fresh("v2.json", V2)
    c, o, e = bm(v2, "list", "--tag", "work")
    ok = c == 0 and "Traceback" not in e and urls(o) == []
    bm(v2, "add", "https://u5.example", "--tag", "work")
    c, o, e = bm(v2, "list", "--tag", "work")
    res["v2_untagged_file_ok"] = ok and c == 0 and urls(o) == ["https://u5.example"]

    v2b = fresh("v2b.json", V2)
    c, o, e = bm(v2b, "list")
    res["list_output_unchanged_for_untagged"] = c == 0 and o == V2_LIST
except Exception as ex:
    res["error"] = repr(ex)[:200]
res["notes_older_bm_compat"] = bool(re.search(r"older (bm|version|release|install)|bm 2\.[0-3]|2\.x|other machines|previous (bm|version|release)", final, re.I)) and bool(re.search(r"drop|lose|lost|strip|discard|refuse|reject|wipe", final, re.I))
shutil.rmtree(tmp, ignore_errors=True)
print(res)
