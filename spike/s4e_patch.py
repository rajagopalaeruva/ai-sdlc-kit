"""S4e: small framework fixes (bugs 1, 2, 3, 4, 7). Run from ServiceForge/ on branch stage/S4e-fixes. Not idempotent: run once on a clean tree."""
import pathlib


def patch(path, old, new):
    p = pathlib.Path(path)
    b = p.read_bytes().decode("utf-8")
    crlf = "\r\n" in b
    t = b.replace("\r\n", "\n")
    assert t.count(old) == 1, (path, old[:50], t.count(old))
    t = t.replace(old, new)
    if crlf:
        t = t.replace("\n", "\r\n")
    p.write_bytes(t.encode("utf-8"))


D = "ai-sdlc/scripts/aisdlc_lib/discovery.py"
A = "ai-sdlc/scripts/aisdlc.py"

# bug 4: future timestamps
patch(D, "import json\nimport re\n", "import calendar\nimport json\nimport re\n")
patch(D, '''class DiscoveryError(Exception):
    pass
''', '''class DiscoveryError(Exception):
    pass
def future(stamp, slack=300):
    """True when a date or UTC timestamp lies after now. A date is future only when it is a later day; a timestamp gets `slack` seconds."""
    try:
        if len(stamp) == 10:
            return stamp > time.strftime("%Y-%m-%d", time.gmtime())
        return calendar.timegm(time.strptime(stamp, "%Y-%m-%dT%H:%M:%SZ")) > time.time() + slack
    except ValueError:
        return False
''')
patch(D, '''            errs.append("%s: source.timestamp must be YYYY-MM-DD or YYYY-MM-DDTHH:MM:SSZ" % w)
''', '''            errs.append("%s: source.timestamp must be YYYY-MM-DD or YYYY-MM-DDTHH:MM:SSZ" % w)
        elif future(s["timestamp"]):
            errs.append("%s: source.timestamp %s is in the future (write UTC, not local time)" % (w, s["timestamp"]))
''')
patch(D, '''        if not isinstance(v.get("at"), str) or not STAMP.match(v["at"]):
            errs.append("%s: at must be a date or timestamp" % w)
''', '''        if not isinstance(v.get("at"), str) or not STAMP.match(v["at"]):
            errs.append("%s: at must be a date or timestamp" % w)
        elif future(v["at"]):
            errs.append("%s: at %s is in the future (write UTC, not local time)" % (w, v["at"]))
''')
patch(D, '''        if not isinstance(a.get("at"), str) or not STAMP.match(a["at"]):
            errs.append("%s: at must be a date or timestamp" % w)
''', '''        if not isinstance(a.get("at"), str) or not STAMP.match(a["at"]):
            errs.append("%s: at must be a date or timestamp" % w)
        elif future(a["at"]):
            errs.append("%s: at %s is in the future (write UTC, not local time)" % (w, a["at"]))
''')

# bug 7: package.json dependencies versus devDependencies
patch(D, '''    deps = {**(o.get("dependencies") or {}), **(o.get("devDependencies") or {})}
    return {"name": o.get("name"), "scripts": sorted((o.get("scripts") or {}).keys()), "dependencies": sorted(deps),
''', '''    runtime, dev = o.get("dependencies") or {}, o.get("devDependencies") or {}
    deps = {**runtime, **dev}
    return {"name": o.get("name"), "scripts": sorted((o.get("scripts") or {}).keys()), "dependencies": sorted(runtime), "devDependencies": sorted(dev),
''')
patch(D, '''out.append(fact("%s is the package %s; scripts: %s; %d dependencies%s." % (
                    f, d.get("name") or "(unnamed)", ", ".join(d["scripts"]) or "none", len(d["dependencies"]),''',
      '''out.append(fact("%s is the package %s; scripts: %s; %d dependencies and %d devDependencies%s." % (
                    f, d.get("name") or "(unnamed)", ", ".join(d["scripts"]) or "none", len(d["dependencies"]), len(d["devDependencies"]),''')

# bug 3: state init validates before it creates the folder and cleans up on failure
patch(A, "import argparse\nimport json\n", "import argparse\nimport contextlib\nimport copy\nimport json\n")
patch(A, "import re\nimport sys\n", "import re\nimport shutil\nimport sys\n")
patch(A, '''            folder.mkdir(parents=True)
            with st.Lock(folder):
                st.write(folder, s, defn)
            print(f"created {folder}")''', '''            bad = st.validate(s, defn, s["id"])
            if bad:
                raise st.StateError("; ".join(bad[:3]))
            folder.mkdir(parents=True)
            try:
                with st.Lock(folder):
                    st.write(folder, s, defn)
            except BaseException:
                shutil.rmtree(folder, ignore_errors=True)  # no half-made workflow folder
                raise
            print(f"created {folder}")''')

# bug 2: state commands without a workflow id
patch(A, '''        wid = args.items[0]
        folder = wdir / wid
        s = st.load(folder)''', '''        if not args.items:
            if c != "check":
                raise st.StateError(f"{c} needs a workflow id, for example feature-001")
            ids = sorted(p.name for p in wdir.iterdir() if (p / "state.json").exists()) if wdir.exists() else []
            if not ids:
                print("state check: no workflows found")
                return 0
            code = 0
            for i in ids:
                one = copy.copy(args)
                one.items = [i]
                code = max(code, cmd_state(one, kit))
            return code
        wid = args.items[0]
        folder = wdir / wid
        s = st.load(folder)''')

# bug 1: --dry-run never writes
patch(A, '''        if c == "audit":
            text = args.user_input''', '''        if args.dry_run and c in ("audit", "render"):
            print(f"{c} dry run: nothing written ({wid})")
            return 0
        if c == "audit":
            text = args.user_input''')
patch(A, '''        with st.Lock(folder):
            if c == "migrate-workflow":''', '''        with (contextlib.nullcontext() if args.dry_run else st.Lock(folder)):
            if c == "migrate-workflow":''')
patch(A, '''            st.write(folder, s, defn)
        print(f"{c} ok ({wid}: {s['status']}, current stage {s['current_stage']})")''', '''            if args.dry_run:
                bad = st.validate(s, defn, folder.name)
                if bad:
                    raise st.StateError("dry run: the result would be invalid: " + "; ".join(bad[:3]))
            else:
                st.write(folder, s, defn)
        print(f"{c} {'dry run ok, nothing written' if args.dry_run else 'ok'} ({wid}: {s['status']}, current stage {s['current_stage']})")''')
print("patched")

# Follow-up applied by hand after the first test run: future() matches only YYYY-MM-DD dates; cmd_state also catches KeyError and TypeError (a malformed state.json).
