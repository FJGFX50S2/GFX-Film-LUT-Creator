"""Reproduce the verified A03–A06 menu chain using a locally reconstructed A02 RAM image."""
import argparse
import hashlib
import pathlib
import shutil
import subprocess
import sys
import tempfile
ROOT = pathlib.Path(__file__).resolve().parent
HASHES = {
    "A02": "d0dd50c36262bda1da5dba5fe10f61191d8fb2b95e77bb1dc696fc890f9d34bd",
    "A03": "90f60554315cfe77dd4d7cc5365b2d3e6f1c0e56472ad5587b402bae67fd3d9c",
    "A04": "022dbc991c3d4757f27c02809c1a63c3a51407cd9929a92bec4314f354da9d59",
    "A05": "e343223dc5f64e7948c0d8b641fde90d3496a1071722f78754792d6d8c272130",
    "A06": "603bf6590bdd8ab2fa899e16f7f96046731f0f437e536d6042693fc2372bc3bb",
}
def verify(path, stage):
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    if digest != HASHES[stage]:
        raise ValueError(f"{stage} SHA-256 mismatch: {digest}")
    print(stage, digest, flush=True)
def run(folder, script):
    subprocess.run([sys.executable, script], cwd=folder, check=True)
def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--a02-ram", type=pathlib.Path, required=True)
    p.add_argument("--out", type=pathlib.Path, required=True)
    args = p.parse_args()
    verify(args.a02_ram, "A02")
    if args.out.exists():
        raise FileExistsError(args.out)
    with tempfile.TemporaryDirectory(prefix="gfx-a06-") as tmp:
        r = pathlib.Path(tmp)
        for st in ("a03", "a04", "a05", "a06"):
            shutil.copytree(ROOT / st, r / st)
        shutil.copyfile(args.a02_ram, r / "restored-ra.bin")
        run(r / "a03", "build_menu_a03.py")
        run(r / "a03", "build_native_ids.py")
        a03 = r / "a03/A03-native-ids.bin"
        verify(a03, "A03")
        shutil.copyfile(args.a02_ram, r / "a04/A02-ram.bin")
        shutil.copyfile(a03, r / "a04/A03-ram.bin")
        (r / "a04/a03source").mkdir()
        for name in ("native-ids.json", "manifest-menu.json"):
            shutil.copyfile(r / "a03" / name, r / "a04/a03source" / name)
        run(r / "a04", "build_a04.py")
        a04 = r / "a04/A04-ram.bin"
        verify(a04, "A04")
        shutil.copyfile(a04, r / "a05/expected-a04.bin")
        run(r / "a05", "build_a05.py")
        a05 = r / "a05/A05-ram.bin"
        verify(a05, "A05")
        shutil.copyfile(a05, r / "a06/A05-ram.bin")
        run(r / "a06", "build_a06.py")
        a06 = r / "a06/A06-ram.bin"
        verify(a06, "A06")
        with args.out.open("xb") as out, a06.open("rb") as src:
            shutil.copyfileobj(src, out)
if __name__ == "__main__":
    main()
