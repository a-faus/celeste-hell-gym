"""Check the exact Hell Gym mod set and browser runtime."""
from __future__ import annotations

import gzip
import hashlib
import json
import tarfile
import zipfile
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "public-site"

EXPECTED_LABELS = ["Hell Gym", "VivHelper", "Maddie's Helping Hand (browser compatibility build)", "Cherry Helper", "Lunatic Helper", "Outcast Outback Helper", "Communal Helper", "Shroom Helper", "Extended Variant Mode (browser compatibility build)", "DJ Map Helper", "Hell Gym Auto-Start"]

def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()

def main() -> None:
    manifest = json.loads((SITE / "package-manifest.json").read_text(encoding="utf-8"))
    executable = manifest["celesteExecutable"]
    assert executable == {"url": "https://a-faus.github.io/celeste-browser/data/Celeste.exe", "size": 2573824, "sha256": "3ee734ec8c767f638e9a7c2cbc07109f0a0bf1eb1973dbe447e99144ca9e7dd9"}
    runtime = manifest["everestRuntime"]
    assert runtime["id"] == "everest-framework-v1-6771"
    assert runtime["version"] == "1.6771.0"
    assert len(runtime["chunks"]) == 1
    chunk = runtime["chunks"][0]
    archive = SITE / chunk["url"].removeprefix("./")
    assert archive.is_file()
    assert archive.stat().st_size == chunk["size"] == runtime["bytes"]
    assert sha256(archive) == chunk["sha256"]
    required = {"CustomCeleste.dll", "Celeste/Everest/Celeste.Mod.mm.dll", "Celeste/Everest/Celeste.Mod.mm.deps.json", "Celeste/Everest/MMHOOK_Celeste.dll", "Celeste/Everest/MonoMod.RuntimeDetour.dll", "Celeste/Everest/MonoMod.Core.dll", "Celeste/Everest/LICENSE.txt", "FNA.dll", "Microsoft.Xna.Framework.dll"}
    names = []
    with gzip.open(archive, "rb") as compressed, tarfile.open(fileobj=compressed, mode="r|") as package:
        for member in package:
            name = member.name.removeprefix("./")
            if name == "Celeste/Everest/Celeste.Mod.mm.dll":
                assert hashlib.sha256(package.extractfile(member).read()).hexdigest() == runtime["assemblySha256"]
            elif name == "Celeste/Everest/MMHOOK_Celeste.dll":
                assert hashlib.sha256(package.extractfile(member).read()).hexdigest() == runtime["hookSha256"]
            path = PurePosixPath(name)
            assert member.isfile() and not path.is_absolute() and ".." not in path.parts
            assert not {part.lower() for part in path.parts}.intersection({"saves", "cache", "logs", "backups", ".git"})
            assert not name.lower().endswith((".celeste", ".pdb", ".log", ".sum", ".check"))
            names.append(name)
    assert len(names) == runtime["files"] == len(set(names))
    assert required.issubset(names)
    assert not any("randomizer" in name.lower() or "/mods/" in name.lower() for name in names)
    mods = manifest["requiredMods"]
    assert [item["label"] for item in mods] == EXPECTED_LABELS
    assert len({item["file"] for item in mods}) == len(mods)
    assert mods[2]["url"] == "./mods/MaxHelpingHand.zip"
    assert mods[8]["url"] == "./mods/ExtendedVariantMode.zip"
    assert all(item["url"].startswith("https://filecache") for index, item in enumerate(mods[:-1]) if index not in {2, 8})
    for index, filename in ((2, "MaxHelpingHand.zip"), (8, "ExtendedVariantMode.zip")):
        package_path = SITE / "mods" / filename
        package = mods[index]
        assert package_path.is_file() and package_path.stat().st_size == package["size"]
        assert sha256(package_path) == package["sha256"]
        with zipfile.ZipFile(package_path) as archive:
            names = set(archive.namelist())
            assert "LICENSE" in names and "BROWSER-COMPATIBILITY.txt" in names
            assert not any(name.lower().endswith(".pdb") for name in names)
    assert manifest["browserCompatibility"]["desktopLaunchersUseOfficialArchives"] is True
    auto_start = mods[-1]
    auto_archive = SITE / auto_start["url"].removeprefix("./")
    assert auto_start["url"] == "./mods/MapAutoStart.zip"
    assert auto_archive.is_file() and auto_archive.stat().st_size == auto_start["size"]
    assert sha256(auto_archive) == auto_start["sha256"]
    with zipfile.ZipFile(auto_archive) as package:
        assert set(package.namelist()) == {"everest.yaml", "PublicMapLauncher.dll"}
        assert b"DLL: PublicMapLauncher.dll" in package.read("everest.yaml")
        assert "lennygold/gym/1-Creepypasta".encode("utf-16le") in package.read("PublicMapLauncher.dll")
        assert "Hell Gym map assets found".encode("utf-16le") in package.read("PublicMapLauncher.dll")
        assert b"InitializeDebugMode" in package.read("PublicMapLauncher.dll")
        assert "Starting faded transition".encode("utf-16le") in package.read("PublicMapLauncher.dll")
    assert all("/mmdl/" not in item["url"] and "files.gamebanana.com" not in item["url"] for item in mods)
    boot = (SITE / "public-boot.mjs").read_text(encoding="utf-8")
    assert "public-celeste-ranked-v1" in boot
    assert 'await ensureCelesteExecutable(root, manifest.celesteExecutable);' in boot
    assert "Downloading the shared Celeste executable" in boot
    assert "source.sha256.toLowerCase()" in boot
    assert "manifest.celesteExecutable" in boot
    page = (SITE / "game.html").read_text(encoding="utf-8")
    assert "Select Celeste file manually" in page
    assert "No Steam installation is needed on this Chromebook." in page
    assert "orig/Celeste.exe" not in page
    assert "await writeBytes(root, 'Celeste.exe', bytes)" in boot
    assert "'celeste.dll'" in boot
    assert "'.PublicCelesteAssembly-v1'" in boot
    app_path = next(path for path in (SITE / "assets").glob("app-*.js") if path.name in boot and "/libsdl/Celeste/Mods" in path.read_text(encoding="utf-8"))
    app = app_path.read_text(encoding="utf-8")
    assert "public-celeste-ranked-v1" in app
    assert "public-celeste-mauve-v1" not in app
    assert "browser mod archives into" in app
    assert "DecompressionStream" in app
    assert "Preparing writable Celeste layout" in app
    assert "Mounted the persistent Celeste package at /libsdl" in app
    assert "t.unlink(e),t.writeFile(e,u)" in app
    assert "Copied verified Everest runtime files into the game folder" in app
    assert "Copied Celeste executable and patched assembly into memory" in app
    assert "Prepared the writable save path and this launcher's mod folder" in app
    assert "Saves" in app
    assert (SITE / "_framework" / "dotnet.native.vwx8rc7ccu.wasm0.gz").is_file()
    assert "Celeste runtime initialization failed" in app
    assert "Unexpected files in the temporary Celeste folder" not in app
    assert app_path.name in boot
    assert f"{app_path.name}?hell-gym-mods-v41" in boot
    assert "const EXPECTED_MOD_COUNT = 11;" in boot
    assert "__CELESTE_LAUNCHER_MODE__ = MODE" in boot
    assert "__CELESTE_DOTNET_URL__" in boot
    assert "dotnet-vanilla.js" in boot
    assert (SITE / "_framework" / "dotnet-vanilla.js").is_file()
    page = (SITE / "game.html").read_text(encoding="utf-8")
    assert "assets/app-C4OZP-O4.css" in page
    assert "public-boot.mjs?hell-gym-mods-v52" in page
    assert "opens Hell Gym after setup" in page
    assert "await root.getFileHandle('.ContentExists', {create:true})" in boot
    assert "fs.readdir('/libsdl/Celeste/Mods')" in boot
    assert "fs.readFile(`/libsdl/Celeste/Mods/${pkg.file}`)" in boot
    assert (SITE / "assets" / "epoxy-Cjynsanz.wasm").is_file()
    assert (SITE / "assets" / "xxh64.worker-h-Uzlk9U.js").is_file()
    assert "installEverestRuntime(root, manifest.everestRuntime)" in boot
    assert "backupAndRemoveLegacyCelesteDll(root)" in boot
    assert "prepareExecutablePatchSource()" in boot
    assert "verifyEverestAssembliesInOPFS" in boot
    assert "syncEverestAssembliesToWasm" not in boot
    assert "verifyMountedModArchives" in boot
    assert "pkg.assemblySha256" in boot and "pkg.hookSha256" not in boot
    assert "Webleste regenerates MMHOOK_Celeste.dll" in boot
    assert "location.reload()" in boot
    assert "await removeObsoleteMods(modsFolder, mods)" in boot
    assert "installOfficialMod(modsFolder, legacyMods" in boot
    runtime = (SITE / "_framework" / "dotnet.native.hell-gym-v1.js").read_text(encoding="utf-8")
    assert 'shared-saves.mjs?mauve-saves-v6' in runtime
    assert 'installSaveRouting("hell-gym")' in runtime
    assert '"name": "dotnet.native.hell-gym-v1.js"' in (SITE / "_framework" / "dotnet-vanilla.js").read_text(encoding="utf-8")
    assert "PatchCeleste(true)" in boot
    assert "everest-v12" in boot
    assert "containsAscii(assemblyBytes, 'Celeste.Mod.Everest')" in boot
    assert "writeBytes(root, 'CustomCeleste.dll', patchedAssembly)" in boot
    assert "writeBytes(everestFolder, 'MMHOOK_Celeste.dll', generatedHook)" in boot
    assert "writeBytes(root, 'MMHOOK_Celeste.dll', generatedHook)" in boot
    assert "await hashHex(patchedAssembly)" in boot and "await hashHex(generatedHook)" in boot
    assert "markerValue === pkg.id" in boot
    assert "await syncEverestLoaderAssemblies(root)" in boot
    saves = (SITE / "shared-saves.mjs").read_text(encoding="utf-8")
    assert "mode === 'vanilla'" in saves
    assert "public-celeste-${mode}-mods-v1" in saves
    assert "hell-gym" in saves and "mauve-old" in saves
    assert "'Celeste.Mod.mm.dll', 'MMHOOK_Celeste.dll'" in boot
    assert "prepatched-everest-ready-v1" not in boot
    assert "globalThis.__CELESTE_LAUNCHER_BRANDING__" in boot
    assert "name: 'Hell Gym'" in boot
    print("PASS: exact 11-archive mod list, Hell Gym auto-start package, and Everest 1.6771.0 runtime.")

if __name__ == "__main__":
    main()
