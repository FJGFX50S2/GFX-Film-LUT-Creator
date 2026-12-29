"""GFX 50S II V2.12 A12U: reproducible final-stage local build and pack.

Copyright GFX Film LUT Creator / FJGFX50S2. Project-authored source:
personal non-commercial terms in the repository README. Third-party rights
remain separate. No original firmware, RAM, LUT, binary templates or secrets
are bundled. Only run with lawful inputs and the authority to process them.
This is NOT a full original-DAT-to-A12U builder. No camera or SD card access.
"""
import argparse
import hashlib
import json
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import zlib

from rebuild_a12u import (
    TRIAL, FIXED, FINAL, RAM_END, DELTA_BEGIN, DELTA_SIZE, RECORD_COUNT,
    need, sha, validate_pair, parse_records, fixed_from_trial, taper,
)

DAT_SHA = "550b683473d6d6d54b18bd7c8c94aaa022bc6dda99c451ad790e1c211a104c29"
R23_SHA = "cc7dc8d13b5ce8aa595e994d3461afb90dbc6b92d3e5eacf9790ce2cdc463392"
FIXED_RAM_SHA = "7d109ccc6141daf14903681de1e67c0cd4d8d9f2a79a814a03b48f8d6bc11729"
FINAL_RAM_SHA = "2e06259740cfece0bd91fa4456c1e6112cdd1479014e81796fd4846f27c518ff"
CURVE_ADDR = 0x894EF0
CURVE_SHA = "ae3979ee8e1903e19e362bb59a0ad38e728ce2c1663b0bb25b4109f85dae5998"


def checked(path, size, digest):
    need(path is not None and path.is_file(), "missing local input")
    need(path.stat().st_size == size, "wrong length: " + path.name)
    data = path.read_bytes()
    need(sha(data) == digest, "wrong SHA-256: " + path.name)
    return data


def read_pair(path, accepted):
    need(path is not None and path.is_dir(), "provide a matching local pair directory")
    init, boot = ((path / n).read_bytes() for n in ("FFINIT.BIN", "FFBOOT.BIN"))
    digest = validate_pair(init, boot, accepted)
    return init, boot, digest


def generated_ram(base):
    """Generate the exact final curve; all other 69 MiB remain unchanged."""
    need(len(base) == RAM_END and sha(base) == FIXED_RAM_SHA, "wrong fixed restored RAM")
    old = base[CURVE_ADDR:CURVE_ADDR + 256]
    need(sha(old) == CURVE_SHA, "wrong fixed curve")
    new = bytes(round(v * taper(i)) for i, v in enumerate(old))
    need(new[0] == 0 and max(new) == 115 and all(x <= y for x, y in zip(new, new[1:])),
         "invalid taper curve")
    result = base[:CURVE_ADDR] + new + base[CURVE_ADDR + 256:]
    need(sha(result) == FINAL_RAM_SHA, "generated target differs from exact stable RAM")
    return result


def pack_from_ram(init, boot, base, target):
    """Serialize existing approved record spans using locally generated full RAM.

    This intentionally only supports the known fixed-to-final revision. It
    does not create a loader, expand the sparse whitelist, or accept arbitrary
    target images. Output is checked against the exact known stable SHA pair.
    """
    validate_pair(init, boot, (FIXED,))
    need(len(base) == len(target) == RAM_END, "invalid RAM length")
    need(sha(base) == FIXED_RAM_SHA and sha(target) == FINAL_RAM_SHA, "wrong RAM revision")
    need(target == generated_ram(base), "unexpected changes outside the known curve")
    rows = parse_records(boot)
    replay = bytearray(base)
    raw = bytearray()
    for address, earlier in rows:
        length = len(earlier)
        need(base[address:address + length] == earlier, "prior record does not match restored RAM")
        data = target[address:address + length]
        raw += struct.pack("<II", address, length) + data + bytes((-length) % 4)
        replay[address:address + length] = data
    raw += bytes(8)
    need(replay == target and len(rows) == RECORD_COUNT and len(raw) == DELTA_SIZE,
         "record coverage/layout mismatch")
    new_boot = boot[:DELTA_BEGIN] + raw + boot[DELTA_BEGIN + DELTA_SIZE:]
    new_init = bytearray(init)
    struct.pack_into("<I", new_init, 0x4788, zlib.crc32(new_boot))
    validate_pair(bytes(new_init), bytes(new_boot))
    return bytes(new_init), bytes(new_boot)


def preflight(dat, r23, pair):
    def check_file(path, size, digest):
        if path is None:
            return "MISSING"
        try:
            checked(path, size, digest)
            return "PASS"
        except (ValueError, OSError):
            return "FAIL: missing, wrong size or wrong SHA-256"

    report = {
        "DAT_V2.12": check_file(dat, 50197040, DAT_SHA),
        "R23_RC1": check_file(r23, 274078, R23_SHA),
        "prior_A12U_pair": "MISSING",
        "from_DAT_only": "NO-GO: exact A07-A12U input chain is not closed",
        "historical_A01_A06": "See source/startup_bootstrap and source/menu_bootstrap",
        "A07_A12U_remaining": [
            "lawful matching R23 and fixed upstream dependencies",
            "A07 local resource metadata, icon and seed inputs",
            "A08/A09 local stage images and effects inputs",
            "A12/A12S2 prior menu helper and stage inputs",
            "third-party red light-leak source/response data: permission or independent replacement required",
        ],
    }
    if pair is not None:
        try:
            _, _, h = read_pair(pair, (TRIAL, FIXED))
            report["prior_A12U_pair"] = "PASS: trial" if h == TRIAL else "PASS: fixed"
        except (ValueError, OSError):
            report["prior_A12U_pair"] = "FAIL: unmatched or missing pair"
    report["exact_final_local_build"] = (
        "READY" if report["DAT_V2.12"] == "PASS" and report["prior_A12U_pair"].startswith("PASS")
        else "NO-GO: requires exact legal DAT and a matching earlier pair"
    )
    return report


def run_audit(pair, dat, output, modes, save_ram=False):
    args = [sys.executable, str(Path(__file__).with_name("audit_arm.py")), "--pair", str(pair),
            "--dat", str(dat), "--out", str(output), "--modes", *modes]
    if save_ram:
        args.append("--save-restored")
    p = subprocess.run(args, check=True, text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    return json.loads((output / "arm-results.json").read_text(encoding="utf-8")), p.stdout


def write_pair(path, init, boot):
    path.mkdir(exist_ok=False)
    (path / "FFINIT.BIN").write_bytes(init)
    (path / "FFBOOT.BIN").write_bytes(boot)


def build(dat, pair, output, full_audit):
    checked(dat, 50197040, DAT_SHA)
    init, boot, digest = read_pair(pair, (TRIAL, FIXED))
    if digest == TRIAL:
        init, boot = fixed_from_trial(init, boot)
    need(not output.exists(), "output must be a new local directory")
    need(output.parent.is_dir(), "output parent must already exist")
    # All intermediate, OEM-derived RAM stays private and temporary.
    with tempfile.TemporaryDirectory(prefix="a12u-private-", dir=output.parent) as tmp:
        work = Path(tmp)
        fixed_dir = work / "fixed"
        write_pair(fixed_dir, init, boot)
        base_results, base_log = run_audit(fixed_dir, dat, work / "fixed-audit", ["contiguous"], True)
        base = (work / "fixed-audit" / "restored.bin").read_bytes()
        target = generated_ram(base)
        new_init, new_boot = pack_from_ram(init, boot, base, target)
        staged = work / "candidate"
        write_pair(staged, new_init, new_boot)
        modes = ["contiguous", "fragmented", "fallback", "missing", "short", "corrupt", "bad_stock"] if full_audit else ["contiguous"]
        final_results, final_log = run_audit(staged, dat, work / "final-audit", modes)
        need(final_results[0]["full_RAM_sha256"] == FINAL_RAM_SHA, "final ARM restore mismatch")
        report = {
            "scope": "exact final stage only; controlled ARM, not physical camera or DAT-only build",
            "initial_pair_sha": list(digest), "fixed_RAM_sha": sha(base),
            "target_RAM_sha": sha(target), "records": RECORD_COUNT, "delta_size": DELTA_SIZE,
            "FFINIT": {"length": len(new_init), "sha256": sha(new_init)},
            "FFBOOT": {"length": len(new_boot), "sha256": sha(new_boot), "crc32": f"{zlib.crc32(new_boot):08x}"},
            "fixed_ARM": base_results, "final_ARM": final_results,
            "physical_camera": "NOT RUN", "full_chain_from_DAT_only": "NO-GO",
        }
        # Publish no intermediate RAM; write only to user-selected new local directory after tests.
        write_pair(output, new_init, new_boot)
        (output / "build-report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
        (output / "arm.log").write_text(base_log + "\n" + final_log, encoding="utf-8")
        validate_pair((output / "FFINIT.BIN").read_bytes(), (output / "FFBOOT.BIN").read_bytes())
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=("check", "build"))
    parser.add_argument("--dat", type=Path, help="locally obtained official V2.12 DAT")
    parser.add_argument("--r23", type=Path, help="optional locally obtained exact R23 for preflight only")
    parser.add_argument("--prior-pair", type=Path, help="locally held exact earlier A12U pair directory")
    parser.add_argument("--output", type=Path, help="new local work directory, never a card")
    parser.add_argument("--authorized", action="store_true", help="confirm authority to process local inputs")
    parser.add_argument("--full-audit", action="store_true", help="run all seven controlled ARM cases")
    args = parser.parse_args()
    if args.operation == "check":
        print(json.dumps(preflight(args.dat, args.r23, args.prior_pair), indent=2))
        return
    if not args.authorized:
        parser.error("confirm applicable rights and permission to process the local firmware inputs")
    if args.output is None or args.dat is None or args.prior_pair is None:
        parser.error("build requires --dat, --prior-pair and --output; DAT-only is not sufficient")
    if not __debug__:
        parser.error("never run with Python -O")
    print(json.dumps(build(args.dat.resolve(), args.prior_pair.resolve(), args.output.resolve(),
                           args.full_audit), indent=2))


if __name__ == "__main__":
    main()
