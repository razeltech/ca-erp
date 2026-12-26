"""Run every test at the same time:  python tests/run.py
Needs Python, Chrome and Playwright (pip install playwright). Uses sample data only, never your own."""
import os, pathlib, re, subprocess, sys, tempfile
here = pathlib.Path(__file__).resolve().parent; repo = here.parent
env = {**os.environ, 'PYTHONIOENCODING': 'utf-8'}; bad = 0
with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
    jobs = []
    for t in sorted(here.glob('*_test.py')):
        out = pathlib.Path(tmp) / t.stem; out.mkdir()
        target = repo if t.stem == 'pwa_test' else repo / 'app.html'
        log = open(out / 'log.txt', 'w+', encoding='utf-8')
        jobs.append((t.stem, log, subprocess.Popen([sys.executable, str(t), str(target), str(out)], stdout=log, stderr=subprocess.STDOUT, env=env)))
    for name, log, p in jobs:
        p.wait(); log.seek(0); s = log.read(); log.close()
        done = re.search(r'^fail(?:s|ures):? 0\s*$', s, re.I | re.M); fails = re.findall(r'^FAIL .*', s, re.M)
        ok = done and not fails and p.returncode == 0; bad += not ok
        print(f"{'ok  ' if ok else 'FAIL'} {name}: {len(re.findall(r'^PASS ', s, re.M))} passed, {len(fails)} failed")
        if not ok: print('\n'.join(fails)[:3000] or s[-1500:])
sys.exit(bool(bad))
