"""Validate the three exports, including Packwiz index integrity. Run after build.py."""
import io
import json
import tomllib
import zipfile
from build import CONFIG, DIST, ROOT, VERSION, digest, require

artifacts = sorted(DIST.glob("Skybound-*.mrpack"))
require(len(artifacts) == 3, "Expected exactly three packs")
resource_packs = {}
for profile in CONFIG["profiles"]:
    base = ROOT / "build" / profile
    pack = tomllib.loads((base / "pack.toml").read_text())
    index = (base / pack["index"]["file"]).read_bytes()
    require(digest(index) == pack["index"]["hash"], "Index checksum")
    files = tomllib.loads(index.decode())["files"]
    with zipfile.ZipFile(DIST / f"Skybound-{profile.title()}-{VERSION}.mrpack") as z:
        require(z.testzip() is None, "Damaged pack")
        manifest = json.loads(z.read("modrinth.index.json"))
        require(manifest["dependencies"] == pack["versions"], "Loader versions differ")
        require(manifest["versionId"] == pack["version"] == VERSION, "Version mismatch")
        downloads = {f["path"]: f for f in manifest["files"]}
        require(len(downloads) == sum(bool(f.get("metafile")) for f in files), profile)
        for f in files:
            path = base / f["file"]
            data = path.read_bytes()
            require(digest(data) == f["hash"], str(path))
            if f.get("metafile"):
                meta = tomllib.loads(data.decode())
                name = (path.parent / meta["filename"]).relative_to(base).as_posix()
                require(meta["download"]["hash"] == downloads[name]["hashes"]["sha512"], name)
                require(downloads[name]["env"]["server" if profile == "server" else "client"]
                        == "required", name)
            else:
                require(z.read("overrides/" + f["file"]) == data, str(path))
                if path.suffix == ".zip":
                    with zipfile.ZipFile(io.BytesIO(data)) as inner:
                        require(inner.testzip() is None, str(path))
                        if profile == "server":
                            for event in ("tick", "load"):
                                tag = json.loads(inner.read(f"data/minecraft/tags/function/{event}.json"))
                                for ref in tag["values"]:
                                    ns, func = ref.split(":")
                                    inner.read(f"data/{ns}/function/{func}.mcfunction")
                        else:
                            inner.read("assets/minecraft/textures/gui/title/minecraft.png")
        if profile == "server":
            props = z.read("overrides/server.properties").decode().splitlines()
            for prop in ("level-name=skybound", "allow-flight=true", "white-list=true",
                         "online-mode=true", "enable-rcon=false"):
                require(prop in props, prop)
            z.read("overrides/skybound/datapacks/Skybound-Creeper-Warning.zip")
        if profile in ("client", "android"):
            resource_packs[profile] = {
                name: entry["hashes"]["sha512"] for name, entry in downloads.items()
                if name.startswith("resourcepacks/")
            }
            resource_packs[profile]["Skybound.zip"] = digest(z.read("overrides/resourcepacks/Skybound.zip"))
        if profile == "android":
            require(any("sable-android-patch" in p for p in downloads), "Android Sable patch")
        if profile == "client":
            require("mods/sodium-neoforge-0.8.12+mc1.21.1.jar" in downloads, "Sodium pin")
        require(("mods/createsky-0.1.2.jar" in downloads) == (profile != "android"), "Sky profile")
        if profile == "server":
            storms = tomllib.loads(z.read("overrides/config/createsky-server.toml").decode())["storms"]
            require(storms["enabled"] and storms["cloudTop"] == 192, "Storm settings")
        if profile == "client":
            clouds = tomllib.loads(z.read("overrides/config/createsky-client.toml").decode())["clouds"]
            require(clouds["cloudHeight"] + clouds["cloudThickness"] == 192, "Cloud ceiling")
        print(profile, "passed")

require(resource_packs["client"] == resource_packs["android"], "Resource packs differ")
