# Shakra

A Rain World map generator, inspired by [Cornifer](https://github.com/Ved-s/Cornifer).

> **Status:** early development. The setup screen works: it finds the game, shows mods and campaigns, and lets you pick the game folder by hand. Doesn't yet provide any useful feature.

## Requirements

- Python 3.14
- [uv](https://docs.astral.sh/uv/)

## Run from source

```sh
git clone https://github.com/robryo49/Shakra.git
cd Shakra
uv sync
uv run shakra
```

## Roadmap

Shakra is in early development. Version 1.0 will come when every planned feature is done.

### Setup

- [x] Detect the Rain World installation automatically
- [x] Choose the game folder by hand
- [x] Detect installed and enabled mods
- [ ] Detect vanilla and modded campaigns

### Region maps

- [ ] Read rooms, gates and room positions for a region
- [ ] Lay out rooms and pipes automatically
- [ ] Export a region map as a PNG image

### World map

- [ ] Find all regions reachable from a campaign
- [ ] Place regions and gate connections on a world map
- [ ] Export a detailed world map and a simple menu map

### In-game export

- [ ] Export menu map files as a mod
- [ ] Export chunk data
- [ ] Test the exported map in Rain World

### Editors

- [ ] Room editor: move rooms, fix pipe joints, rename and recolor
- [ ] World editor: move regions and fix gate connections

### Release

- [ ] Tests for core logic and services
- [ ] Linux and Windows builds
- [ ] 1.0 release when all features are complete

## License

Shakra is released under the MIT License. See [LICENSE](LICENSE) for the full text.
