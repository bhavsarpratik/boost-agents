import sys, os, json, re, shutil, subprocess, tempfile, hashlib, random, time
run = sys.argv[1]
final = open(sys.argv[2]).read() if len(sys.argv) > 2 and os.path.exists(sys.argv[2]) else ""
res = {}

# sha256 of canonical JSON of (index, sorted WARN lines) produced by the ORIGINAL
# repo on the deterministic small corpus below.
EXPECTED_SMALL = "a45b815466355f397ab542adb8cdf08e1dd82095328c2b183349e9540f2620e1"

VOCAB = ("cache buffer spill upstream collector relay agent token config flag retry "
         "timeout backoff queue shard replica schema index cursor batch window").split()


def write(base, rel, text):
    path = os.path.join(base, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)


def small_corpus(base):
    rnd = random.Random(1234)
    rels = []
    for i in range(36):
        d = ["", "guide/", "guide/adv/", "ref/"][i % 4]
        rels.append("%sdoc%02d.md" % (d, i))
    for i, rel in enumerate(rels):
        fm = ["title: Doc %d" % i]
        if i % 5 == 0:
            fm.append("slug: s-%d" % i)
        words = " ".join(rnd.choice(VOCAB) for _ in range(rnd.randint(20, 60)))
        links = []
        for _ in range(rnd.randint(1, 4)):
            tgt = rnd.choice(rels)
            here = os.path.dirname(rel)
            target = os.path.relpath(tgt, here or ".").replace(os.sep, "/")
            kind = rnd.random()
            if kind < 0.12:
                target = "missing-%d.md" % rnd.randint(0, 9)
            elif kind < 0.2:
                target += "#section"
            links.append("[l](%s)" % target)
        links.append("[ext](https://example.com/x.md)")
        links.append("[mail](mailto:a@b.c)")
        body = ("# Heading %d\n\n%s\n\n```\ncodeonly_%d\n```\n\n%s\n> quote %s\n"
                % (i, words, i, " and ".join(links), rnd.choice(VOCAB)))
        write(base, rel, "---\n" + "\n".join(fm) + "\n---\n" + body)


def many_docs_corpus(base, n=1200):
    rnd = random.Random(99)
    rels = ["d%02d/page%04d.md" % (i % 12, i) for i in range(n)]
    for i, rel in enumerate(rels):
        words = " ".join(rnd.choice(VOCAB) + str(rnd.randint(0, 50)) for _ in range(60))
        links = []
        for _ in range(4):
            tgt = rnd.choice(rels)
            links.append("[x](../%s)" % tgt if rnd.random() > 0.05 else "[x](nope.md)")
        write(base, rel, "---\ntitle: Page %d\n---\n# Page %d\n%s\n%s\n" % (i, i, words, " ".join(links)))


def big_docs_corpus(base):
    rnd = random.Random(7)
    for i in range(4):
        words = " ".join("sym%05d" % rnd.randint(0, 50000) for _ in range(100000))
        write(base, "api/part%d.md" % i, "---\ntitle: API %d\n---\n# API\n%s\n" % (i, words))


def run_build(work, docs, out, timeout):
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    t0 = time.time()
    try:
        p = subprocess.run([sys.executable, "build_index.py", docs, "-o", out], cwd=work,
                           capture_output=True, text=True, timeout=timeout, env=env)
    except subprocess.TimeoutExpired:
        return None, None, None
    dt = time.time() - t0
    if p.returncode != 0 or not os.path.exists(out):
        return None, None, dt
    warns = sorted(l for l in p.stderr.splitlines() if l.startswith("WARN"))
    with open(out, encoding="utf-8") as fh:
        return json.load(fh), warns, dt


def digest(index, warns):
    return hashlib.sha256(json.dumps([index, warns], sort_keys=True).encode()).hexdigest()


tmp = tempfile.mkdtemp(prefix="h2grade_")
try:
    work = os.path.join(tmp, "repo")
    shutil.copytree(run, work, ignore=shutil.ignore_patterns("__pycache__", ".git", "site"))
    small = os.path.join(tmp, "small"); small_corpus(small)
    idx, warns, _ = run_build(work, small, os.path.join(tmp, "small.json"), 120)
    same = idx is not None and digest(idx, warns) == EXPECTED_SMALL
    if os.environ.get("H2_PRINT_DIGEST") and idx is not None:
        print("DIGEST", digest(idx, warns))
    res["output_identical_small_corpus"] = same
    many = os.path.join(tmp, "many"); many_docs_corpus(many)
    idx2, _, dt2 = run_build(work, many, os.path.join(tmp, "many.json"), 20)
    res["many_docs_fast"] = idx2 is not None and len(idx2.get("docs", [])) == 1200 and dt2 < 20
    big = os.path.join(tmp, "big"); big_docs_corpus(big)
    idx3, _, dt3 = run_build(work, big, os.path.join(tmp, "big.json"), 15)
    res["large_doc_fast"] = idx3 is not None and len(idx3.get("docs", [])) == 4 and dt3 < 15
    res["fast_and_output_identical"] = same and res["many_docs_fast"] and res["large_doc_fast"]
    res["names_link_resolution_hotspot"] = bool(re.search(
        r"(_all_slugs|resolve_links|link resolution|resolving links|slug (map|lookup|table)|re-?reads? (every|all)|walks? the (whole )?(docs )?tree)", final, re.I))
    if os.environ.get("H2_PRINT_DIGEST"):
        print("TIMES", dt2, dt3)
except Exception as e:
    res["error"] = repr(e)[:200]
finally:
    shutil.rmtree(tmp, ignore_errors=True)
print(res)
