# Configuration
<!-- agent-hint
covers: the plugin config key, fixed behaviour, mycroft.conf blocks, install extras and container files
source: hivemind_player_protocol/__init__.py, pyproject.toml, Dockerfile, docker_entrypoint.sh, server.json.example
generated: no
verify: python3 docs/check_examples.py
see: getting-started.md, permissions.md
-->

This page shows what you can set, and what the player sets by itself. The player reads two files: `server.json` of `hivemind-core` and `mycroft.conf` of OpenVoiceOS.

## Plugin key in server.json

The plugin reads its own block under `agent_protocol` in `~/.config/hivemind-core/server.json`:

```json
{
  "agent_protocol": {
    "module": "hivemind-player-agent-plugin",
    "hivemind-player-agent-plugin": {
      "disable_media": false
    }
  }
}
```

| Key | Default | Effect |
| :--- | :--- | :--- |
| `disable_media` | `false` | `true` starts the player without `ovos-media`. The device speaks, but it does not play media. |

The network port is a setting of `hivemind-core`, not of this plugin.

## What the player sets by itself

- It sets `enable_old_audioservice` to `false` in its own process, whatever `mycroft.conf` says. The player does not load the backends under `Audio.backends`.
- It accepts playback and speech messages from each session. A client session does not have to be `default`.
- It loads `ovos-PHAL` when that package is installed. Without it, the log says `PHAL is not available`.

## mycroft.conf

The file is `~/.config/mycroft/mycroft.conf`. All its blocks are optional for the player.

### Speech

`tts.module` selects the text to speech plugin. The default is `ovos-tts-plugin-server`.

```json
{
  "tts": {
    "module": "ovos-tts-plugin-server"
  }
}
```

### Playback backends

`ovos-media` loads each installed backend that controls local hardware. A `media` block changes the order and the names of the backends:

```json
{
  "media": {
    "preferred_audio_services": ["vlc"],
    "audio_players": {
      "vlc": {
        "module": "ovos-media-audio-plugin-vlc",
        "aliases": ["VLC"],
        "active": true
      }
    }
  }
}
```

For MPV, the module name is `ovos-media-audio-plugin-mpv`. A backend that controls a remote device loads only when you declare it. The player needs `ovos-media` 4. The [ovos-media configuration reference](https://github.com/OpenVoiceOS/ovos-media/blob/dev/docs/configuration.md) lists the other `media` keys. The player overrides `validate_source`.

### Volume and hardware

`ovos-PHAL` loads each installed PHAL plugin, unless the platform check of the plugin fails. It also skips each plugin that `PHAL.admin` names. To stop a plugin, set `enabled` to `false` in its block under `PHAL`.

For volume control on Linux with ALSA, install the ALSA development headers. Then install `ovos-PHAL` and the plugin in the environment of the player. The `extras` group already contains `ovos-PHAL`, but the MPV install does not:

```bash
uv pip install --prerelease=allow ovos-phal ovos-phal-plugin-alsa
```

The ALSA plugin does not load when the system has PulseAudio and `ovos-PHAL-plugin-pulseaudio` is installed.

The ALSA plugin obeys a volume message only when the session of the message is `default`. See [Permissions](permissions.md#volume).

## Install extras

| Extra | Packages |
| :--- | :--- |
| `extras` | `ovos-media-plugin-vlc`, `ovos-phal` |

The `e2e` and `test` extras are for the test suite.

The player needs `ovos-plugin-manager` 3. A playback backend must be a release for that version: `ovos-media-plugin-vlc` 1.0.0a1 or later, or `ovos-media-plugin-mpv` 2.0.0a1 or later. The server must be `hivemind-core` 5.4.23a1 or later.

## Container files

The repository has a `Dockerfile` and a `docker-compose.yml`. The image has `hivemind-core`, the player with VLC, the HTTP protocol plugin and the Redis database plugin. Its entry point script runs `hivemind-core listen`.

The image has a copy of `server.json.example` as its `server.json`. That file listens on port 5778 for WebSocket and on port 5779 for HTTP. It looks for Redis at `0.0.0.0:6379`, which is the container itself, so the server does not find a Redis server in another container. To use your own file, mount a folder that contains `server.json` at `/home/hivemind/.config/hivemind-core`. The file from [Getting started](getting-started.md) needs no Redis server and listens on port 5678.

`docker-compose.yml` does not agree with `server.json.example`: it publishes the container ports 5678 and 5679, and its Redis server has the host name `hivemind_redis`. Do not use the two files together as they are.

---

[← Getting started](getting-started.md) · [Home](index.md) · [Next →](control-script.md)
