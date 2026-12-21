import os
import shutil
import subprocess
import tarfile
import zipfile
from pathlib import Path

REPO = Path(r"G:\Projects\yudx-klipper")
TMP = Path(r"C:\Users\rob15\AppData\Local\Temp\opencode")
TAG = "v0.1.14-test"
ARCHIVE = TMP / "yudx-klipper-0.1.14-test.tar"
EXTRACT = TMP / "yudx-0.1.14-build"
ZIP = TMP / "yudx-klipper-0.1.14-test.zip"

for p in (ARCHIVE, EXTRACT, ZIP):
    if p.is_dir():
        shutil.rmtree(p)
    elif p.exists():
        p.unlink()

with open(ARCHIVE, "wb") as f:
    subprocess.run(
        ["git", "-c", "core.autocrlf=false", "archive", "--format=tar", TAG],
        cwd=REPO, stdout=f, check=True,
    )

EXTRACT.mkdir(parents=True)
with tarfile.open(ARCHIVE) as t:
    t.extractall(EXTRACT, filter="data")

entries = []
for root, dirs, files in os.walk(EXTRACT):
    rootp = Path(root)
    for d in dirs:
        entries.append((rootp / d).relative_to(EXTRACT).as_posix() + "/")
    for fn in files:
        entries.append((rootp / fn).relative_to(EXTRACT).as_posix())
entries.sort()

with zipfile.ZipFile(ZIP, "w", zipfile.ZIP_DEFLATED) as z:
    for name in entries:
        z.write(EXTRACT / name.rstrip("/"), name)

print("zip:", ZIP)
print("entries:", len(entries), "files:", sum(not e.endswith("/") for e in entries),
      "dirs:", sum(e.endswith("/") for e in entries))
with zipfile.ZipFile(ZIP) as z:
    names = z.namelist()
    print("sorted:", names == sorted(names))
    print("bad:", z.testzip())
    for member, phrase in (
        ("CHANGELOG.md", "R237"),
        ("docs/ai-implementation.md", "AI Implementation Guide"),
        ("docs/troubleshooting.md", "Troubleshooting"),
        ("docs/getting-started.md", "v0.1.14-test"),
        ("docs/bring-your-own-config.md", "macro packages from other printers"),
        ("toolchanger/03_print.cfg", "START_PRINT: T"),
        ("maintainers/verify_release_zip.py", "entry for entry"),
        ("docs/offset-calibration.md", "new_z_offset = old_z_offset - Z_touch"),
    ):
        text = z.read(member).decode("utf-8")
        print(member, repr(phrase), "lines matching:", sum(phrase in line for line in text.splitlines()))
