#!/usr/bin/env python3
"""Is anything defined twice in the tables that the build reads?  Python keeps the last of two equal keys and says nothing, and git
merges two branches that each added the same part without a conflict (the LM74700, 2026-12-30: two symbols, one of which spoilt
the other board's sheet).

    python3 scripts/check_tables.py
"""
import ast, glob, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def twice(path):
    source = open(path, encoding="utf-8").read(); out = []
    for n in ast.walk(ast.parse(source)):
        if isinstance(n, ast.Dict):
            seen = {}
            for k in n.keys:
                if isinstance(k, ast.Constant):
                    if k.value in seen:
                        out.append((k.lineno, "%r is also at line %d" % (k.value, seen[k.value])))
                    seen[k.value] = k.lineno
        elif isinstance(n, (ast.Module, ast.ClassDef)):
            seen = {}
            for d in n.body:
                if isinstance(d, (ast.FunctionDef, ast.ClassDef)):
                    if d.name in seen:
                        out.append((d.lineno, "%s() is also at line %d" % (d.name, seen[d.name])))
                    seen[d.name] = d.lineno
    return out


def main():
    paths = sorted(glob.glob(os.path.join(ROOT, "scripts", "*.py")) + glob.glob(os.path.join(ROOT, "boards", "*.py")) + glob.glob(os.path.join(ROOT, "bringup", "*.py")))
    bad = ["  FAIL %s:%d: %s" % (os.path.relpath(p, ROOT), line, what) for p in paths for line, what in twice(p)]
    print("\n".join(bad + ["  tables: %d files, %s" % (len(paths), "%d defined twice" % len(bad) if bad else "nothing defined twice")]))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
