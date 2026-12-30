"""Generate three standalone Packwiz projects and their Modrinth archives."""
import argparse
import hashlib
import io
import json
from pathlib import Path
import re
import shutil
import tomllib
import zipfile

ROOT = Path(__file__).resolve().parents[1]
CONFIG = tomllib.loads((ROOT / "skybound.toml").read_text())
VERSION = CONFIG["version"]
ASSETS = ROOT / "assets"
DIST = ROOT / "dist"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def archive(files):
    stream = io.BytesIO()
    with zipfile.ZipFile(stream, "w") as z:
        for path, data in sorted(files.items()):
            info = zipfile.ZipInfo(path, date_time=(2024, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            z.writestr(info, data, compress_type=zipfile.ZIP_DEFLATED)
    return stream.getvalue()


def read_tree(root):
    require(root.is_dir(), f"Missing {root}")
    return {p.relative_to(root).as_posix(): p.read_bytes()
            for p in sorted(root.rglob("*")) if p.is_file()}


def overrides(profile):
    if profile == "server":
        warning = read_tree(ASSETS / "creeper-warning")
        return {"skybound/datapacks/Skybound-Creeper-Warning.zip": archive(warning)}
    branding = read_tree(ASSETS / "branding")
    branding["pack.png"] = (ASSETS / "icon.png").read_bytes()
    title = "assets/minecraft/textures/gui/title/"
    branding[title + "minceraft.png"] = branding[title + "minecraft.png"]
    return {"resourcepacks/Skybound.zip": archive(branding)}


def lock_entry(path, data, server, seen, cache):
    meta = tomllib.loads(data.decode())
    filename = meta["filename"]
    require(Path(filename).name == filename and "\\" not in filename, filename)
    dest = (Path(path).parent / filename).as_posix()
    dl = meta["download"]
    url = dl["url"]
    require(url.startswith(("https://cdn.modrinth.com/data/",
                            "https://mediafilez.forgecdn.net/files/")), url)
    project = meta.get("update", {}).get("modrinth", {}).get("mod-id", url)
    require(project not in seen, f"Duplicate project {project}")
    seen.add(project)
    require(meta["side"] in ("both", "server" if server else "client"), path)
    env = {"client": "unsupported" if server else "required",
           "server": "required" if meta["side"] != "client" else "unsupported"}
    hashes = {"sha512": dl["hash"], "sha1": meta["skybound"]["sha1"]}
    size = meta["skybound"]["size"]
    require(dl["hash-format"] == "sha512" and size > 0, path)
    for algorithm, value in hashes.items():
        require(re.fullmatch("[0-9a-f]+", value) and
                len(value) == 2 * hashlib.new(algorithm).digest_size, path)
    if cache:
        raw = (cache / filename).read_bytes()
        require(len(raw) == size and all(hashlib.new(k, raw).hexdigest() == v
                for k, v in hashes.items()), f"Invalid download {filename}")
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            require(z.testzip() is None, filename)
    return dict(path=dest, hashes=hashes, fileSize=size, env=env, downloads=[url])


def build(profile, layers, cache):
    server = profile == "server"
    name = "Skybound " + profile.title()
    versions = {k: CONFIG[k] for k in ("minecraft", "neoforge")}
    files = overrides(profile)
    for layer in layers:
        for path, data in read_tree(ROOT / "packs" / layer).items():
            require(path not in files, f"Duplicate {path}")
            require(not path.endswith((".jar", ".mrpack", ".db", ".log")), path)
            files[path] = data
    folder = ROOT / "build" / profile
    if folder.exists():
        shutil.rmtree(folder)
    folder.mkdir(parents=True)
    index = ['hash-format = "sha256"']
    entries, seen, output = {}, set(), {}
    for path, data in sorted(files.items()):
        target = folder / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
        index.extend(["", "[[files]]", f"file = {json.dumps(path)}",
                      f'hash = "{digest(data)}"'])
        if path.endswith(".pw.toml"):
            index.append("metafile = true")
            entry = lock_entry(path, data, server, seen, cache)
            dest = entry["path"]
            require(dest not in entries and dest not in files, dest)
            entries[dest] = entry
        else:
            output["overrides/" + path] = data
    if not server:
        output["icon.png"] = (ASSETS / "icon.png").read_bytes()
        opts = dict(line.split(":", 1) for line in files["options.txt"].decode().splitlines())
        for pack in json.loads(opts["resourcePacks"]):
            if pack.startswith("file/"):
                path = "resourcepacks/" + pack[5:]
                require((path in entries or path in files) and "Whimscape" not in path, path)
    idx = ("\n".join(index) + "\n").encode()
    (folder / "index.toml").write_bytes(idx)
    (folder / "pack.toml").write_text(f'''name = "{name}"
author = "Pix3lM0on"
version = "{VERSION}"
pack-format = "packwiz:1.1.0"

[index]
file = "index.toml"
hash-format = "sha256"
hash = "{digest(idx)}"

[versions]
minecraft = "{versions['minecraft']}"
neoforge = "{versions['neoforge']}"
''')
    manifest = dict(formatVersion=1, game="minecraft", name=name, versionId=VERSION,
                    summary="Bound to the skies!", dependencies=versions,
                    files=list(entries.values()))
    output["modrinth.index.json"] = json.dumps(manifest, indent=2).encode()
    artifact = DIST / f"Skybound-{profile.title()}-{VERSION}.mrpack"
    artifact.write_bytes(archive(output))
    print(f"{artifact.name} • {len(entries)} pinned downloads")
    return {p: e["hashes"] for p, e in entries.items() if e["env"]["server"] == "required"}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--cache", type=Path, help="Verify downloaded files in this folder")
    args = parser.parse_args()
    require(re.fullmatch(r"[a-zA-Z0-9.+-]+", VERSION), VERSION)
    require(set(CONFIG["profiles"]) == {"client", "server", "android"}, "Profile set")
    DIST.mkdir(exist_ok=True)
    for old in DIST.glob("Skybound-*.mrpack"):
        old.unlink()
    locks = {k: build(k, v, args.cache) for k, v in CONFIG["profiles"].items()}
    common = {p: h for p, h in locks["server"].items() if not p.startswith(("mods/mixauth-", "mods/mc2discord-", "mods/skinrestorer-"))}
    require(common == locks["client"] and {p:h for p,h in common.items() if not p.startswith("mods/createsky-")} == locks["android"], "Gameplay versions differ")
