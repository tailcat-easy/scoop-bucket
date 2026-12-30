"""Build package metadata from verified public Easy Tailcat release archives."""
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
from urllib.request import urlopen

repo = "tailcat-easy/tailcat-easy"
base = "https://github.com/" + repo
generator = "560c82313b092ee18c19cd1f25c549297d094338"
generator_hash = "2d9df50922cd54c4e09506ffacc1c49636e61f2271ad45c3cd01dcfacaabb208"


def get(url, digest=None):
    with urlopen(url, timeout=90) as response:
        data = response.read()
    if digest and hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f"SHA-256 mismatch for {url}")
    return data


def sync(target):
    release = json.loads(get(f"https://api.github.com/repos/{repo}/releases/latest"))
    tag = release["tag_name"]
    if release["draft"] or release["prerelease"] or not re.fullmatch(r"v[0-9]+\.[0-9]+\.[0-9]+", tag):
        raise ValueError("Expected a stable release")
    print(tag)
    if Path("VERSION").exists():
        current = Path("VERSION").read_text().strip()
        if current == tag and "--verify" not in sys.argv:
            return
        if tuple(map(int, current[1:].split("."))) > tuple(map(int, tag[1:].split("."))):
            raise ValueError("Refusing to downgrade")
    assets = {a["name"]: a["digest"] for a in release["assets"]}
    url = f"{base}/releases/download/{tag}/"
    sums = {name: h for h, name in (line.split() for line in get(url+"SHA256SUMS.txt").decode().splitlines())}
    with tempfile.TemporaryDirectory() as tmp:
        d = Path(tmp)
        for platform in ("macos", "windows", "linux"):
            ext = "zip" if platform == "windows" else "tar.gz"
            for arch in ("amd64", "arm64"):
                name = f"tailcat-easy-{tag}-{platform}-{arch}.{ext}"
                if assets[name] != "sha256:" + sums[name]:
                    raise ValueError(f"Inconsistent release digest for {name}")
                (d / name).write_bytes(get(url+name, sums[name]))
        script = d / "package_manifests.py"
        script.write_bytes(get(f"https://raw.githubusercontent.com/{repo}/{generator}/scripts/package_manifests.py", generator_hash))
        subprocess.run([sys.executable, str(script), tmp, base, tag], check=True)
        dest = Path({"homebrew-tap": "Formula/tailcat-easy.rb", "scoop-bucket": "bucket/tailcat-easy.json"}[target])
        dest.parent.mkdir(exist_ok=True)
        dest.write_bytes((d / dest.name).read_bytes())
    Path("VERSION").write_text(tag + "\n")


if __name__ == "__main__":
    sync(sys.argv[1])
