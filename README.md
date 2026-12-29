<p align="center"><img src="assets/icon.png" width="104" alt="SB"></p>
<h1 align="center">Skybound</h1>
<p align="center"><strong>Bound to the skies!</strong><br>Minecraft Java 1.21.1 · NeoForge 21.1.269 · Java 21</p>

Build an airship, chart the floating islands and give your friends a lift. Skybound pairs Sky Archipelago terrain with Create Aeronautics, Sable physics, ComputerCraft and radio communication.

## Play

This is the 1.0 development branch. Download the **Skybound** artifact from a successful [Actions run](../../actions/workflows/build.yml) or pick an individual pack from [Releases](../../releases) once tagged. Unzip the Actions download once to get the three `.mrpack` files.

| Pack | Use | Defaults |
| --- | --- | --- |
| Client | Import into a new desktop instance | Create: Sky clouds, Fresh Animations, LambDynamicLights, 6 chunks, 50% minimum scale |
| Android | Import into a separate Amethyst instance | Sable Android patch, vanilla clouds, Flywheel backend off, 4 chunks, 40% minimum scale |
| Server | Install with a NeoForge-compatible server-side mrpack installer | Sky Islands, Creeper Warning, SB icon, whitelist, flight permitted |

Both player packs use vanilla textures by default. Whimscape and its matching patches are available in Resource Packs. Keep the Skybound title pack enabled. For singleplayer, create a **new world**, choose **Sky Islands** and check the **Skybound** preset. Back up existing saves first.

For a slower desktop, try disabling clouds in `config/createsky-client.toml` under `[clouds]`. Keep the Sodium pin with the current Sable and Veil versions. The Android profile omits the desktop rendering stack. Test Android voice and microphone support on your device.

## Host

1. Install the Server pack in an empty directory. Review the Minecraft EULA yourself. Use the NeoForge startup script with Java 21.
2. Before generating terrain, check that `server.properties`, `config/sky_archipelago-common.toml` and `skybound/datapacks/` are in place. If you change the world folder, move the datapack with it.
3. Add each player using `whitelist add <name>` in the server console. The template keeps online authentication on, so MixAuth stays inactive. Back up player data before any identity changes.
4. Minecraft uses TCP 25565 and Simple Voice Chat defaults to UDP 24454. Restrict connectivity to your intended players. The packs contain no host addresses or management credentials.

Creepers glow within ten blocks of any player. The warning fades after the last nearby player moves away. Verify with `datapack list enabled`.

## Build locally

Python 3.11+ with the standard library is enough. From the repository root run

```sh
python3 scripts/build.py
python3 scripts/test.py
```

This creates three standalone Packwiz projects in `build/` and three Modrinth archives in `dist/`. The builder reads pinned Packwiz metafiles directly. It does not need network access. To verify the JARs and resource packs too, pass `--cache /path/to/flat-download-folder` to the build command.

### Editing the pack

- [skybound.toml](skybound.toml) sets the version, loader and layers for each profile.
- [shared](packs/shared) contains the same gameplay downloads for all three packs.
- [visuals](packs/visuals) provides both player packs with tools, resource packs and the island preset.
- [client](packs/client), [android](packs/android) and [server](packs/server) hold platform-specific settings and downloads.
- [assets](assets) contains the title artwork, splashes and Creeper Warning source.

Keep changes in the source layers. Generated directories are replaced on rebuild. Each `.pw.toml` pins a download URL and SHA-512. Update the extra `[skybound]` SHA-1 and byte size from the same file when changing versions. Keep mod metadata in exactly one layer. The builder checks duplicate projects, sides and shared hashes. Test mod compatibility in game before tagging.

Pushes to main and pull requests build and validate the archives. A pushed tag matching the version in skybound.toml, such as `v1.0.0` for `1.0.0`, publishes all three together. Hyphenated versions become prereleases.

Third-party mods and resource packs belong to their respective authors. Their binaries are downloaded from Modrinth or, for [Create: Sky](https://www.curseforge.com/minecraft/mc-mods/create-sky/files/9772735), CurseForge. Some launchers restrict third-party downloads. If the cloud download is blocked, install the linked 0.1.2 file in the desktop instance.
