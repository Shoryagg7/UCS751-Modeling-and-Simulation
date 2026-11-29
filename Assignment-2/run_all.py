import os, subprocess, sys, time

ROOT = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = ["q1_inventory/q1.py", "q2_rng_tests/q2.py", "q3_variates/q3.py", "q4_automata_nasch/q4.py", "q5_batch_av_vv/q5.py"]

ok = True
for s in SCRIPTS:
    t = time.time()
    path = os.path.join(ROOT, s)
    r = subprocess.run([sys.executable, path], capture_output=True, text=True,
                       env={**os.environ, "MPLBACKEND": "Agg"})
    with open(os.path.join(os.path.dirname(path), "outputs", "output.txt"), "w") as f:
        f.write(r.stdout)
    print(r.stdout)
    if r.returncode:
        ok = False
        print(r.stderr, file=sys.stderr)
    print(f"[{s}] {'OK' if r.returncode == 0 else 'FAILED'} in {time.time() - t:.1f}s\n{'=' * 70}\n")
sys.exit(0 if ok else 1)
