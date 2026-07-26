# 3am
A CLI that turns your music into focus music through amplitude modulation. This is similar to brain.fm and focusfast, but as a layer that can apply to any song.

## Dependencies
 - uv
 - switchaudio-osx
 - blackhole (2-channel)

## Installation and Usage

### Install Deps:
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
brew install switchaudio-osx blackhole-2ch
```

### Download 3am:
```bash
git clone https://github.com/Heinrich-XIAO/3am
cd 3am && uv sync && uv tool install .
```

### Usage:
```bash
3am [--no-multi]
```