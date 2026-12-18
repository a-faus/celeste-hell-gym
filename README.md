# Celeste Hell Gym browser launcher

**Play online:** [Hell Gym browser launcher](https://a-faus.github.io/celeste-hell-gym/)

This GitHub Pages project launches Hell Gym through the Webleste browser port. It prepares the shared Celeste base data, installs the official Everest 1.6771.0 stable runtime, installs Hell Gym with its required helpers and a small map-start module, then enters Hell Gym automatically.

## Mod archives

The launcher installs only the following map and helper archives, plus the map-start module. The browser verifies each archive's size and SHA-256 before installing it.

- Hell Gym 1.1.0
- VivHelper 1.14.10
- Maddie's Helping Hand 1.40.10
- Cherry Helper 1.8.2
- Lunatic Helper 1.1.1
- Outcast Outback Helper 1.7.3
- Communal Helper 1.25.10
- Shroom Helper 1.2.10
- Extended Variant Mode 0.51.3
- DJ Map Helper 1.13.4
- Hell Gym map-start module

The official Hell Gym archive lists nine required helpers. The selected helper packages meet those minimum versions and use Everest or EverestCore, which is supplied by the pinned runtime. Everest is runtime support, not an extra mod archive.

## Browser storage

The browser reuses the Celeste base game and Everest runtime already stored by the a-faus Ranked launcher, avoiding another 868 MB copy. Hell Gym has its own browser mod folder and installs only the 11 archives listed above. Mauve Old and Ranked keep their own mod folders. Saves stay local in this browser profile and are not uploaded.

## Development and verification

Run `python tools/test_launcher_packages.py` to check the manifest and Everest runtime archive. Run `node --check public-site/public-boot.mjs` to check the startup script.

GitHub Pages publishes `public-site` through the workflow in `.github/workflows/pages.yml`. The base game is fetched from the separate Celeste browser package. Map and helper archives are requested from their sources listed in `public-site/package-manifest.json`.
