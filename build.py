"""Build the Prime Video bundle from the pinned upstream sources."""

import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import urllib.request
import zipfile


ROOT = Path(__file__).resolve().parent
VERSION = "1.62.0"
UPSTREAM_COMMIT = "8e4fb723f15cad6f7ae79f13b3be66f4289051bb"
ABIS = {"armeabi-v7a": (1, 40), "arm64-v8a": (2, 183)}
PACKAGE = "com.amazon.amazonvideo.livingroom"
EXISTING_VERSION = "6.24.13+v16.0.1.93-allAbis"
NEW_VERSION = "6.24.15+v16.0.1.422-allAbis"
LIVE_PATCH = "Prime Video live commercial-break slate"
PATCHES = {
    "Bundle native ad-strip hook": True,
    "Clone Prime Video": False,
    "Disable auto-updates": True,
    "Force highest quality": False,
    "Load native ad-strip hook": True,
    "Prime Video extension": True,
    LIVE_PATCH: False,
    "Skip ads": True,
}

CENTRAL = "https://repo.maven.apache.org/maven2"
GOOGLE = "https://dl.google.com/dl/android/maven2"


def run(*command, cwd=None):
    subprocess.run(command, check=True, cwd=cwd)


def classpath(*paths):
    return os.pathsep.join(str(path) for path in paths)


def fetch(url, directory):
    path = directory / url.rsplit("/", 1)[1]
    with urllib.request.urlopen(url, timeout=60) as response, path.open("wb") as output:
        shutil.copyfileobj(response, output)
    if path.suffix == ".jar":
        return path
    with zipfile.ZipFile(path) as archive:
        classes = path.with_suffix(".jar")
        classes.write_bytes(archive.read("classes.jar"))
        return classes


def verify_inputs(args):
    commit = subprocess.check_output(
        ("git", "-C", args.upstream, "rev-parse", "HEAD"), text=True
    ).strip()
    if commit != UPSTREAM_COMMIT:
        raise SystemExit(f"Use o commit upstream {UPSTREAM_COMMIT} (tag v1.65.0).")
    run("git", "-C", args.upstream, "diff", "--quiet", "HEAD", "--")
    with zipfile.ZipFile(args.morphe) as archive:
        if archive.read("app/morphe/patcher/version.properties").strip() != b"version=2.3.0":
            raise SystemExit("Use o morphe-desktop-2.1.1-all.jar com Morphe Patcher 2.3.0.")


def compile_native(args, scratch):
    source = scratch / "native"
    shutil.copytree(args.upstream / "experimental/primevideo-libignite-native/jni", source)
    shutil.copyfile(ROOT / "src/ignite_inline_patch.cpp", source / "ignite_inline_patch.cpp")
    toolchain = args.sdk / "ndk/27.2.12479018/build/cmake/android.toolchain.cmake"
    cmake_bin = args.sdk / "cmake/3.22.1/bin"
    suffix = ".exe" if os.name == "nt" else ""
    cmake = cmake_bin / f"cmake{suffix}"
    libraries = {}
    for abi, (elf_class, machine) in ABIS.items():
        build_dir = scratch / abi
        run(cmake, "-S", source, "-B", build_dir, "-G", "Ninja",
            f"-DCMAKE_MAKE_PROGRAM={cmake_bin / ('ninja' + suffix)}",
            f"-DCMAKE_TOOLCHAIN_FILE={toolchain}", f"-DANDROID_ABI={abi}",
            "-DANDROID_PLATFORM=android-23", "-DCMAKE_BUILD_TYPE=Release",
            "-DCMAKE_CXX_FLAGS=-g0")
        run(cmake, "--build", build_dir)
        binary = (build_dir / "libpvhook.so").read_bytes()
        if binary[:6] != b"\x7fELF" + bytes((elf_class, 1)) or int.from_bytes(binary[18:20], "little") != machine:
            raise SystemExit(f"Biblioteca nativa inválida para {abi}.")
        libraries[abi] = binary
    return libraries


def dex(d8, android, source, output, min_api, dependencies=()):
    output.mkdir()
    dependency_flags = [flag for path in dependencies for flag in ("--classpath", path)]
    run("java", "-cp", d8, "com.android.tools.r8.D8", "--release",
        "--min-api", str(min_api), "--lib", android, *dependency_flags,
        "--output", output, *sorted(source.rglob("*.class")))
    return (output / "classes.dex").read_bytes()


def compile_extension(args, scratch, d8, android):
    dependencies = [
        fetch(f"{CENTRAL}/com/google/guava/guava/33.5.0-jre/guava-33.5.0-jre.jar", scratch),
        fetch(f"{GOOGLE}/com/android/volley/volley/1.2.1/volley-1.2.1.aar", scratch),
        fetch(f"{GOOGLE}/androidx/media3/media3-common/1.4.1/media3-common-1.4.1.aar", scratch),
        fetch(f"{GOOGLE}/com/google/android/exoplayer/exoplayer-common/2.19.1/exoplayer-common-2.19.1.aar", scratch),
    ]
    sources = args.upstream / "extensions/extension/src/main/java/ajstrick81/morphe/extension/primevideo"
    classes = scratch / "extension-classes"
    run("javac", "--release", "11", "-encoding", "UTF-8", "-d", classes,
        "-classpath", classpath(android, *dependencies), *sorted(sources.rglob("*.java")))
    return dex(d8, android, classes, scratch / "extension-dex", 21, dependencies)


def compile_live_extension(args, scratch, r8, android):
    source = (args.upstream / "extensions/extension/src/main/java/ajstrick81/morphe/extension"
              / "primevideo/live/PrimeVideoLiveSlateHelper.kt")
    stdlib = args.kotlin_lib / "kotlin-stdlib-2.3.20.jar"
    classes = scratch / "live-classes"
    kotlin(args, classes, [source], [android, stdlib])
    output = scratch / "live-dex"
    output.mkdir()
    run("java", "-cp", r8, "com.android.tools.r8.R8", "--release", "--min-api", "21",
        "--lib", android, "--lib", args.kotlin_lib / "annotations-24.0.1.jar",
        "--pg-conf", ROOT / "src/live-extension.pro", "--output", output,
        *sorted(classes.rglob("*.class")), stdlib)
    return (output / "classes.dex").read_bytes()


def kotlin(args, output, sources, dependencies=()):
    run("java", "-cp", args.kotlin_lib / "*", "org.jetbrains.kotlin.cli.jvm.K2JVMCompiler",
        "-no-stdlib", "-no-reflect", "-jvm-target", "11", "-Xcontext-parameters",
        "-classpath", classpath(args.morphe, *dependencies), "-d", output, *sources)


def compile_patches(args, scratch):
    source = args.upstream / "patches/src/main/kotlin/ajstrick81/morphe/patches"
    patches = sorted(
        path for path in (source / "primevideo").rglob("*.kt")
        if path.name not in {"Constants.kt", "CertificatePinningPatch.kt", "LiveSlatePatch.kt"}
    )
    patches.extend((source / "shared/arch/RequireNativeLib.kt", ROOT / "src/Constants.kt",
                    ROOT / "src/ForceHighestQualityPatch.kt", ROOT / "src/LiveSlatePatch.kt"))
    classes = scratch / "patch-classes"
    kotlin(args, classes, patches)
    return classes


def archive_bundle(path, classes, patch_dex, extension, live_extension, libraries):
    manifest = (
        "Manifest-Version: 1.0\r\n"
        "Name: L1 Patches\r\n"
        "Description: Patches for Prime Video on Android TV\r\n"
        f"Version: {VERSION}\r\n"
        "Source: https://github.com/HeliumMarcos/L1-Patches\r\n"
        "Author: HeliumMarcos\r\n"
        "License: GPLv3\r\n"
        "Patcher-Version: 2.3.0\r\n\r\n"
    )
    path.parent.mkdir(parents=True)
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as bundle:
        def add(name, content):
            entry = zipfile.ZipInfo(name)
            bundle.writestr(entry, content, compress_type=zipfile.ZIP_DEFLATED)

        add("META-INF/MANIFEST.MF", manifest)
        add("classes.dex", patch_dex)
        add("extensions/extension.mpe", extension)
        add("extensions/primevideo-live.mpe", live_extension)
        add("META-INF/LICENSE", (ROOT / "LICENSE").read_bytes())
        for abi, binary in libraries.items():
            add(f"native/{abi}/libpvhook.so", binary)
        for file in sorted(classes.rglob("*")):
            if file.is_file():
                add(file.relative_to(classes).as_posix(), file.read_bytes())


def generate_patch_list(args, scratch, patch_project):
    source = args.upstream / "patches/src/main/kotlin/ajstrick81/morphe/util/PatchListGenerator.kt"
    gson = fetch(f"{CENTRAL}/com/google/code/gson/gson/2.13.2/gson-2.13.2.jar", scratch)
    classes = scratch / "metadata-classes"
    kotlin(args, classes, [source], [gson])
    run("java", "-cp", classpath(classes, args.morphe, gson),
        "ajstrick81.morphe.util.PatchListGeneratorKt", cwd=patch_project)

    output = scratch / "patches-list.json"
    metadata = json.loads(output.read_text(encoding="utf-8"))
    patches = metadata["patches"]
    defaults = {patch["name"]: patch["use"] for patch in patches}
    if metadata["version"] != f"v{VERSION}" or len(patches) != len(PATCHES) or defaults != PATCHES:
        raise SystemExit("A lista de patches compilados diverge do esperado.")
    for patch in patches:
        versions = {NEW_VERSION} if patch["name"] == LIVE_PATCH else {EXISTING_VERSION, NEW_VERSION}
        if set(patch["compatiblePackages"]) != {PACKAGE} or set(patch["compatiblePackages"][PACKAGE]) != versions:
            raise SystemExit(f"Compatibilidade inesperada no patch {patch['name']}.")
        targets = patch["compatibility"][0]["targets"]
        if {t["version"]: t["experimental"] for t in targets} != {v: v == NEW_VERSION for v in versions}:
            raise SystemExit(f"Marca experimental incorreta no patch {patch['name']}.")
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("upstream", "morphe", "kotlin-lib", "sdk", "output"):
        parser.add_argument(f"--{name}", required=True, type=lambda path: Path(path).resolve())
    args = parser.parse_args()
    verify_inputs(args)
    workspace = ROOT / "work"
    workspace.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="bundle-", dir=workspace) as temporary:
        scratch = Path(temporary)
        android = args.sdk / "platforms/android-34/android.jar"
        d8 = fetch(f"{GOOGLE}/com/android/tools/r8/8.13.19/r8-8.13.19.jar", scratch)
        libraries = compile_native(args, scratch)
        extension = compile_extension(args, scratch, d8, android)
        live_extension = compile_live_extension(args, scratch, d8, android)
        classes = compile_patches(args, scratch)
        patch_dex = dex(d8, android, classes, scratch / "patch-dex", 26, [args.morphe])
        patch_project = scratch / "patches"
        bundle = patch_project / "build/libs" / f"L1-Patches-v{VERSION}.mpp"
        archive_bundle(bundle, classes, patch_dex, extension, live_extension, libraries)
        metadata = generate_patch_list(args, scratch, patch_project)
        args.output.mkdir(parents=True, exist_ok=True)
        shutil.copy2(bundle, args.output / bundle.name)
        shutil.copy2(metadata, args.output / metadata.name)


if __name__ == "__main__":
    main()
