# Building Skybound

Python 3.11+ with the standard library is enough. From the repository root run

```sh
python3 scripts/build.py
python3 scripts/test.py
```

This creates three standalone Packwiz projects in `build/` and three Modrinth archives in `dist/`. The builder reads pinned Packwiz metafiles directly. It does not need network access. To verify the JARs and resource packs too, pass `--cache /path/to/flat-download-folder` to the build command.

## Editing the pack

- [skybound.toml](skybound.toml) sets the version, loader and layers for each profile.
- [shared](packs/shared) contains the same gameplay downloads for all three packs.
- [visuals](packs/visuals) provides both player packs with tools, resource packs and the island preset.
- [weather](packs/weather) adds Create: Sky to desktop and server.
- [client](packs/client), [android](packs/android) and [server](packs/server) hold platform-specific settings and downloads.
- [assets](assets) contains the title artwork, splashes and Creeper Warning source.

Keep changes in the source layers. Generated directories are replaced on rebuild. Each `.pw.toml` pins a download URL and SHA-512. Update the extra `[skybound]` SHA-1 and byte size from the same file when changing versions. Keep mod metadata in exactly one layer. The builder checks duplicate projects, sides and shared hashes. Test mod compatibility in game before tagging.

Pushes to main and pull requests build and validate the archives. A pushed tag matching the version in skybound.toml, such as `v1.0.0` for `1.0.0`, publishes all three together. Hyphenated versions become prereleases.

Third-party mods and resource packs belong to their respective authors. Most downloads come from Modrinth. If your launcher blocks CurseForge downloads, install the matching files manually in the instance's `mods` folder.

- [Create: Sky 0.1.2](https://www.curseforge.com/minecraft/mc-mods/create-sky/files/9772735) for desktop and server
- [Create: Geothermal 0.1.0](https://www.curseforge.com/minecraft/mc-mods/create-geothermal/files/10609975) for all three editions. The mod appears as Create: Hot Rock in game.
