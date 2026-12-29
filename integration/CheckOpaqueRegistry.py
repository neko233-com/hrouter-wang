#!/usr/bin/env python3
"""Check the external module boundary, not naming convention or runtime sandboxing."""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

repo = Path(__file__).resolve().parents[1]
compiler = os.environ.get("WANG_GATE_COMPILER", "wang")
with tempfile.TemporaryDirectory(prefix="hrouter-opaque-") as tmp:
    root = Path(tmp)
    shutil.copyfile(repo / "src/lib.wang", root / "Router.wang")
    main = root / "Main.wang"
    cases = (
        ("field-read", 'const r=hr.New(); Io.Println(ToString(r.items.Len()));'),
        ("field-mutation", 'const r=hr.New(); r.exact.Clear();'),
        ("group-field", 'const r=hr.Group(hr.New(),"/v1"); r.dynamic.Clear();'),
        ("hidden-type", 'var r: hr.routerState;'),
        ("hidden-construction", 'const raw=new hr.routerState {};'),
        ("hidden-cast", 'const raw=hr.New() as hr.routerState;'),
    )
    for label, statements in cases:
        main.write_text('import "Router.wang" as hr;\nfn main() { '+statements+' }\n')
        result = subprocess.run([compiler,"check",str(main)],capture_output=True,text=True,timeout=10)
        assert result.returncode != 0, (label,result.stdout,result.stderr)
        diagnostic = result.stdout+result.stderr
        assert any(word in diagnostic.lower() for word in ("field", "private", "interface", "not found", "unknown type")), (label,diagnostic)
        print(label,"rejected")
    main.write_text('import "Router.wang" as hr;\nfn main() { const r:hr.Router=hr.New(); Assert(hr.GET(r,"/health","ok")); AssertEq(hr.Lookup(r,"GET","/health").Handler,"ok"); }\n')
    subprocess.run([compiler,"check","--ownership",str(main)],check=True,timeout=10)
    subprocess.run([compiler,"run",str(main)],check=True,timeout=10)
print("Opaque registry external boundary: 6 rejected + 1 valid consumer")
