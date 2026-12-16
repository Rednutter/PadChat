"""Fetch pinned inputs into a dedicated folder adjacent to this lab. No game access."""

from pathlib import Path
import hashlib, json, subprocess, os, sys

root = Path(__file__).resolve().parent
os.chdir(root.parent)
assets = json.loads((root / "assets.json").read_text())


def digest(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


if sys.argv[1:] == ["--arena"]:
    assets = [a for a in assets if a["file"].startswith("whisper-distil-small-en/")]
    assets.extend(json.loads((root / "arena-assets.json").read_text()))
elif sys.argv[1:]:
    raise SystemExit("Usage: python fetch.py [--arena]")
for a in assets:
    p = Path(a["file"])
    if not p.exists():
        p.parent.mkdir(exist_ok=True)
        tmp = p.with_suffix(p.suffix + ".part")
        subprocess.run(
            ["curl.exe", "-fsSL", "--retry", "2", "-o", str(tmp), a["url"]], check=True
        )
        if digest(tmp) != a["sha256"]:
            raise ValueError("Checksum mismatch " + str(p))
        tmp.rename(p)
    if digest(p) != a["sha256"]:
        raise ValueError("Unexpected existing file " + str(p))
    print("Verified", p)
for name, owner, sha in [
    ("revised", "Rednutter", "521ac3bf51ad93cc38e1076a3768f16c8056204d"),
    ("base", "JEMPAS-FORGE", "a7629fdff688871eaa23756f2535390b202f47b6"),
    ("forge", "Rednutter", "70e9f94d05b3eb66573f7024c9812f4413b5f58f"),
]:
    if not Path(name).exists():
        subprocess.run(
            [
                "git",
                "clone",
                "--no-checkout",
                "https://github.com/" + owner + "/PadChat.git",
                name,
            ],
            check=True,
        )
        subprocess.run(["git", "-C", name, "checkout", "--detach", sha], check=True)
    if (
        subprocess.check_output(
            ["git", "-C", name, "rev-parse", "HEAD"], text=True
        ).strip()
        != sha
    ):
        raise ValueError("Unexpected checkout in " + name)
    subprocess.run(
        ["git", "-C", name, "diff", "--exit-code", "HEAD", "--", "Helper", "Tests"],
        check=True,
    )
