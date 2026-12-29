"""Exercise the released bundle against two local APKMs without installing anything."""
from pathlib import Path
import os
import subprocess
import sys
import tempfile
import zipfile


def check(morphe, bundle, v13, v15):
    with tempfile.TemporaryDirectory(dir=Path(__file__).resolve().parents[1] / "work") as tmp:
        root = Path(tmp)
        subprocess.run(["javac", "--release", "11", "-cp", morphe, "-d", root,
                        Path(__file__).with_name("CheckDex.java")], check=True)
        live_patch = "Prime Video live commercial-break slate"
        for version, apkm in (("13", v13), ("15", v15)):
            full = ["-e", "Auto-skip", "-e", "Clone Prime Video", "-e", "Force highest quality"]
            if version == "15":
                full.extend(["-e", live_patch])
            for name, flags, switches in (
                ("defaults", [], "off"),
                ("all", full, "11"),
                ("intro", ["--exclusive", "-e", "Auto-skip", "-O", "skipRecaps=false"], "10"),
                ("recap", ["--exclusive", "-e", "Auto-skip", "-O", "skipIntros=false"], "01"),
            ):
                apk = root / f"{version}-{name}.apk"
                live = live_patch in flags
                command = ["java", "-Xmx4g", "-jar", morphe, "patch", "-p", bundle, *flags,
                           "--unsigned", "-o", apk, "-t", root / apk.stem, apkm]
                result = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
                log = result.stdout.decode("utf-8", errors="replace")
                count = {"defaults": 5, "all": 9 if version == "15" else 8}.get(name, 1)
                if result.returncode or log.count("INFO: Applied:") != count:
                    raise RuntimeError(log)
                with zipfile.ZipFile(apk) as output, zipfile.ZipFile(bundle) as source:
                    page = "assets/morphe/pv_slate.html"
                    if output.testzip() or (page in output.namelist()) != live:
                        raise RuntimeError(f"Invalid archive or slate selection: {apk}")
                    if live and output.read(page) != source.read("primevideo/slate/pv_slate.html"):
                        raise RuntimeError("Stadium asset mismatch")
                    for abi in ("arm64-v8a", "armeabi-v7a"):
                        if output.read(f"lib/{abi}/libpvhook.so") != source.read(f"native/{abi}/libpvhook.so"):
                            raise RuntimeError(f"Native library mismatch: {abi}")
                subprocess.run(["java", "-cp", os.pathsep.join([tmp, str(morphe)]), "CheckDex",
                                apk, switches, "live" if live else "vod",
                                "only" if "--exclusive" in flags else "ads"], check=True)


if __name__ == "__main__":
    (Path(__file__).resolve().parents[1] / "work").mkdir(exist_ok=True)
    check(*(Path(p).resolve() for p in sys.argv[1:]))
