#!/usr/bin/env python3
"""Build everything for one board or all three: footprints and models, the project files, the
schematic, ERC and the netlist, the circuit checks, the board, DRC, the fab package and the
documents.  Stops at the first gate that fails.

    ./make.py                         all boards, every stage
    ./make.py --board amod_p          one board
    ./make.py --stage sch --board amod_p
    ./make.py --jobs 4                the boards side by side, four at a time: every stage and every gate still runs for
                                      every board; the shared library is made once first and the documents (which share the
                                      README) last, one board after the other.  Logs: build/log_<board>.txt
    ./make.py --clean                 delete everything the build generates
"""
import argparse, os, shutil, subprocess, sys

ROOT = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.join(ROOT, "scripts")
HW = os.path.join(ROOT, "hardware")
OUT = os.path.join(ROOT, "out")
sys.path.insert(0, SCRIPTS)
import kienv, parts                                    # noqa: E402

GENERATED = ["hardware/lib/amod.pretty/", "hardware/lib/amod.3dshapes/", "hardware/sym-lib-table", "hardware/fp-lib-table",
             "docs/images/", "docs/MANUFACTURING.md", "out/", "build/"]
for _stem in parts.BOARDS:
    GENERATED += ["hardware/%s.kicad_sch" % _stem, "hardware/%s.kicad_pcb" % _stem, "hardware/%s.kicad_pro" % _stem]
ALSO_TRANSIENT = ["hardware/%s.kicad_prl" % s for s in parts.BOARDS] + ["hardware/fp-info-cache"]


class Fail(Exception):
    pass


def banner(txt):
    print("\n=== %s %s" % (txt, "=" * max(0, 64 - len(txt))), flush=True)


def sys_py(script, *args):
    r = subprocess.run([sys.executable, os.path.join(SCRIPTS, script), *args], capture_output=True, text=True, cwd=ROOT)
    sys.stdout.write(r.stdout)
    if r.returncode:
        sys.stdout.write(r.stderr)
        raise Fail("%s failed" % script)
    return r.stdout


def kicad_py(script, *args):
    run = kienv.runner()
    cmd = ([run, "python3.11", os.path.join(SCRIPTS, script), *args] if run else [sys.executable, os.path.join(SCRIPTS, script), *args])
    r = subprocess.run(cmd, capture_output=True, text=True, cwd=ROOT)
    sys.stdout.write(r.stdout)
    if r.returncode:
        sys.stdout.write(r.stderr)
        raise Fail("%s failed" % script)
    return r.stdout


def count_violations(path):
    return sum(1 for line in open(path) if line.startswith("["))


def stage_libs(stem):
    banner("footprints, models and project files")
    sys_py("check_tables.py")
    sys_py("gen_models.py")
    sys_py("gen_footprints.py")
    sys_py("gen_symbols.py")
    kienv.cli("fp", "upgrade", os.path.join(HW, "lib", "amod.pretty"), "--force")
    sys_py("gen_project.py", stem)


def stage_sch(stem):
    banner("schematic: " + stem)
    sys_py("gen_sch.py", stem)
    sch = os.path.join(HW, stem + ".kicad_sch")
    kienv.cli("sch", "upgrade", sch)
    os.makedirs(OUT, exist_ok=True)
    rpt = os.path.join(OUT, "erc_%s.rpt" % stem)
    kienv.cli("sch", "erc", "--format", "report", "--severity-all", "-o", rpt, sch, check=False)
    n = count_violations(rpt)
    print("  ERC: %d violation(s)" % n)
    if n:
        raise Fail("ERC reported %d violations -- see %s" % (n, os.path.relpath(rpt, ROOT)))
    net = os.path.join(OUT, stem + ".net")
    kienv.cli("sch", "export", "netlist", "--format", "kicadsexpr", "-o", net, sch)
    out = sys_py("check_circuit.py", stem, net)
    if "all circuit checks passed" not in out:
        raise Fail("the schematic does not implement the tiles' netlist")
    out = sys_py("check_schematic.py", sch)
    if "no text overlaps" not in out:
        raise Fail("the schematic sheet has overlapping or stray text")


def stage_pcb(stem):
    banner("PCB: " + stem)
    pcb = os.path.join(HW, stem + ".kicad_pcb")
    net = os.path.join(OUT, stem + ".net")
    kicad_py("gen_pcb.py", stem, net, pcb)
    sys_py("gen_project.py", stem)
    rpt = os.path.join(OUT, "drc_%s.rpt" % stem)
    kienv.cli("pcb", "drc", "--format", "report", "--severity-all", "--schematic-parity", "-o", rpt, pcb, check=False)
    n = count_violations(rpt)
    print("  DRC: %d violation(s)" % n)
    if n:
        raise Fail("DRC reported %d violations -- see %s" % (n, os.path.relpath(rpt, ROOT)))
    out = kicad_py("check_layout.py", stem, pcb)
    if "layout checks: passed" not in out:
        raise Fail("the layout checks failed (scripts/check_layout.py)")


def stage_out(stem):
    banner("manufacturing outputs: " + stem)
    if "PINS PASSED" not in sys_py("check_pins.py", stem):      # supplies, references and grounds against the data sheets; inputs left floating
        raise Fail("a pin is outside its data sheet's range, or an amplifier's input floats (scripts/check_pins.py)")
    sys_py("gen_outputs.py", stem)
    out = sys_py("check_outputs.py", stem)
    if "ALL FAB CHECKS PASSED" not in out:
        raise Fail("the fab package did not pass its checks")
    out = sys_py("check_overlay.py", stem)              # JLCPCB's drawing of every part on our pads: a wrong package fails
    if " 0 do not land on our pads" not in out:
        raise Fail("a part's JLCPCB drawing does not land on its footprint (scripts/check_overlay.py)")


def stage_docs(stem):
    banner("documentation: " + stem)
    sys_py("gen_docs.py", stem)
    r = subprocess.run([sys.executable, os.path.join(SCRIPTS, "render_boards.py"), "--check", stem], capture_output=True, text=True, cwd=ROOT)
    if r.returncode:
        print("  the pictures of %s are older than the board: python3 scripts/render_boards.py %s" % (stem, stem))


def clean():
    banner("clean")
    locked = any(n.startswith("~") and n.endswith(".lck") for n in os.listdir(HW)) if os.path.isdir(HW) else False
    for rel in GENERATED + ([] if locked else ALSO_TRANSIENT):
        path = os.path.join(ROOT, rel.rstrip("/"))
        if rel.endswith("/"):
            if os.path.isdir(path):
                shutil.rmtree(path); print("  removed " + rel)
        elif os.path.exists(path):
            os.remove(path); print("  removed " + rel)


STAGES = [("libs", stage_libs), ("sch", stage_sch), ("pcb", stage_pcb), ("out", stage_out), ("docs", stage_docs)]


def parallel(boards, stages, jobs):
    """The boards side by side.  What they share is not raced: the footprints, symbols and models are made once before,
    the README, MANUFACTURING.md and DESIGN_NOTES.md after, one board at a time.  Returns the boards that failed."""
    from concurrent.futures import ThreadPoolExecutor
    if "libs" in stages:
        stage_libs(boards[0])
        for stem in boards[1:]:
            sys_py("gen_project.py", stem)
    middle = [s for s in stages if s in ("sch", "pcb", "out")]
    os.makedirs(os.path.join(ROOT, "build"), exist_ok=True)
    failed = []

    def one(stem):
        log = os.path.join(ROOT, "build", "log_%s.txt" % stem)
        cmd = [sys.executable, os.path.join(ROOT, "make.py"), "--board", stem]
        for s in middle:
            cmd += ["--stage", s]
        with open(log, "w") as fh:
            rc = subprocess.run(cmd, stdout=fh, stderr=subprocess.STDOUT, cwd=ROOT).returncode
        return stem, rc, log

    if middle:
        banner("%s: %d boards, %d at a time" % (", ".join(middle), len(boards), jobs))
        with ThreadPoolExecutor(jobs) as pool:
            for stem, rc, log in pool.map(one, boards):
                text = open(log).read()
                print("  %-7s %s" % (stem, "ok" if rc == 0 else "FAILED, " + os.path.relpath(log, ROOT)), flush=True)
                if rc:
                    failed.append(stem)
                    print("".join("          " + ln + "\n" for ln in text.splitlines()
                                  if "FAIL" in ln or "Error" in ln or "violation" in ln or "PROBLEM" in ln), end="", flush=True)
    if "docs" in stages:
        for stem in boards:
            if stem not in failed:
                stage_docs(stem)
    return failed


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--jobs", type=int, default=1)
    ap.add_argument("--clean", action="store_true")
    ap.add_argument("--stage", action="append")
    ap.add_argument("--board", action="append")
    a = ap.parse_args()
    if a.clean:
        clean(); return 0
    print(kienv.describe())
    boards = a.board or list(parts.BOARDS)
    if a.jobs > 1 and len(boards) > 1:
        try:
            failed = parallel(boards, [n for n, _ in STAGES if not a.stage or n in a.stage], a.jobs)
        except Fail as e:
            failed = [str(e)]
        print("\nBUILD FAILED: %s" % ", ".join(failed) if failed else "\nBUILD OK")
        return 1 if failed else 0
    try:
        for stem in boards:
            for name, fn in STAGES:
                if a.stage and name not in a.stage:
                    continue
                fn(stem)
    except Fail as e:
        print("\nBUILD FAILED: %s" % e)
        return 1
    print("\nBUILD OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
