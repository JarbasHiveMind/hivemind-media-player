# HiveMind Media Player
<!-- agent-hint
covers: what the player is, install, quickstart and the list of pages
source: hivemind_player_protocol/__init__.py, pyproject.toml, hivemind-player-ctl.py
generated: no
verify: python3 docs/check_examples.py
see: docs/index.md
-->

HiveMind Media Player makes a device into a media player that you control over a HiveMind mesh. The device needs no voice assistant. It plays the media that a client sends, and it speaks the text that a client sends.

The package is `hivemind-player-protocol`. It is an agent protocol plugin for `hivemind-core`. It runs [ovos-media](https://github.com/OpenVoiceOS/ovos-media) for playback and [ovos-audio](https://github.com/OpenVoiceOS/ovos-audio) for text to speech. It answers no questions.

## Install

Do these steps on the device that plays the sound. First install the VLC program with the package manager of your system. Speech also needs an audio program, for example `play` from SoX. Then install the server and the player:

```bash
uv venv
source .venv/bin/activate
uv pip install --prerelease=allow hivemind-core "hivemind-player-protocol[extras]"
```

`--prerelease=allow` is necessary because each release of `hivemind-player-protocol` is a prerelease, and it needs prereleases of other packages. The `extras` group adds a VLC playback backend and `ovos-PHAL`.

## Quickstart

On the player, put this block in `~/.config/hivemind-core/server.json`. It tells `hivemind-core` to load the player.

```json
{
  "agent_protocol": {
    "module": "hivemind-player-agent-plugin",
    "hivemind-player-agent-plugin": {}
  }
}
```

Add a client, give it the message types that it sends, and start the server:

```bash
hivemind-core add-client --allow ovos.common_play.play --allow ovos.common_play.pause --allow ovos.common_play.resume
hivemind-core listen
```

`add-client` prints an Access Key and a Password. The server listens on port 5678.

On the computer that controls the player, install the client library and get the control script from this repository:

```bash
uv venv
source .venv/bin/activate
uv pip install --prerelease=allow hivemind-bus-client
git clone https://github.com/JarbasHiveMind/hivemind-media-player
cd hivemind-media-player
```

Save the credentials once. Then play a file from a web address:

```bash
hivemind-client --app media-player set-identity --key <access_key> --password <password> --host <player_ip> --port 5678 --siteid player
python hivemind-player-ctl.py play "http://example.com/track.mp3"
```

The script prints:

```text
Sending 'play' command for http://example.com/track.mp3...
Command sent.
```

[Getting started](docs/getting-started.md) gives each step with its details.

## Home Assistant

[hivemind-homeassistant](https://github.com/JarbasHiveMind/hivemind-homeassistant) controls this player from Home Assistant. In its setup form, set **Device type** to **Media Player**.

## Documentation

| Page | What you get there |
| :--- | :--- |
| [Getting started](docs/getting-started.md) | Set up the player and a controller, then check that sound plays |
| [Configuration](docs/configuration.md) | The plugin key, the `mycroft.conf` blocks, playback backends and container files |
| [Control script](docs/control-script.md) | Each command and option of `hivemind-player-ctl.py` |
| [Permissions](docs/permissions.md) | The message types that you can give to a client |
| [Architecture](docs/architecture.md) | How a message goes from a client to the speaker and back |
| [HiveMind community docs: Media Player](https://jarbashivemind.github.io/HiveMind-community-docs/integrations/media-player/) | The player in the context of a HiveMind mesh |

## License

Apache 2.0.
