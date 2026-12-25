# Getting started
<!-- agent-hint
covers: full setup of the player and of one controller, with a check that sound plays
source: hivemind_player_protocol/__init__.py, pyproject.toml, hivemind-player-ctl.py
generated: no
verify: python3 docs/check_examples.py
see: configuration.md, permissions.md
-->

This page sets up one player and one controller. At the end, a command from the controller plays sound on the player.

## What you need

- **The player.** A computer with a speaker, for example a Raspberry Pi or an old laptop.
- **The controller.** A computer that sends the commands. It can be the same computer.
- **A network** between the two.

The player runs `hivemind-core` with this plugin. A `hivemind-core` loads one agent protocol, so a server that loads the player does not run skills. If a computer already runs a `hivemind-core` for other work, use a second computer for the player.

## 1. Install the player

Choose a playback backend. Without a backend the player speaks, but it cannot play media.

Speech also needs an audio program of the system, for example `play` from SoX or `pw-play` from PipeWire. Install one with the package manager of your system.

For VLC, install the VLC program with the package manager of your system. Then install the server and the player with the `extras` group:

```bash
uv venv
source .venv/bin/activate
uv pip install --prerelease=allow hivemind-core "hivemind-player-protocol[extras]"
```

`--prerelease=allow` is necessary because each release of `hivemind-player-protocol` is a prerelease, and it needs prereleases of other packages.

For MPV in place of VLC, install the `mpv` program. Then run these commands in place of the VLC commands:

```bash
uv venv
source .venv/bin/activate
uv pip install --prerelease=allow hivemind-core hivemind-player-protocol "ovos-media-plugin-mpv>=1.0.3a1,<2.0.0"
```

The player needs `ovos-plugin-manager` below version 3, and `ovos-media-plugin-mpv` 2.x needs version 3. The version range selects a 1.x release, which accepts a version below 3.

## 2. Load the player in the server

Put this block in `~/.config/hivemind-core/server.json`. The server uses its defaults for the keys that the file does not have.

```json
{
  "agent_protocol": {
    "module": "hivemind-player-agent-plugin",
    "hivemind-player-agent-plugin": {}
  }
}
```

You do not need a `mycroft.conf` file. The default TTS engine is `ovos-tts-plugin-server`, which sends the text to a public server. Each installed playback backend that controls local hardware loads with no configuration. [Configuration](configuration.md) shows how to change both.

## 3. Add a client

A client can send no message type until you give it one. Give each type that the controller sends:

```bash
hivemind-core add-client --allow ovos.common_play.play --allow ovos.common_play.pause --allow ovos.common_play.resume --allow ovos.common_play.stop --allow ovos.common_play.status --allow speak
```

The command prints the Node ID, the Access Key and the Password. Keep the Password secret.

To give more types to a client later, use its Node ID. This example uses Node ID 3:

```bash
hivemind-core allow-msg ovos.common_play.next ovos.common_play.previous 3
```

[Permissions](permissions.md) has the full list.

## 4. Start the server

```bash
hivemind-core listen
```

The server listens for WebSocket connections on port 5678.

## 5. Set up the controller

On the controller, install the client library and get this repository:

```bash
uv venv
source .venv/bin/activate
uv pip install --prerelease=allow hivemind-bus-client
git clone https://github.com/JarbasHiveMind/hivemind-media-player
cd hivemind-media-player
```

Save the credentials. The control script reads the identity of the application `media-player`, so give that name with `--app`:

```bash
hivemind-client --app media-player set-identity --key <access_key> --password <password> --host <player_ip> --port 5678 --siteid player
```

## 6. Check that sound plays

```bash
python hivemind-player-ctl.py play "http://example.com/track.mp3"
```

The script prints:

```text
Sending 'play' command for http://example.com/track.mp3...
Command sent.
```

The player then plays the file. Use the address of a real audio file. Then try the other commands:

```bash
python hivemind-player-ctl.py pause
python hivemind-player-ctl.py resume
```

To check speech, send a `speak` message with the client library:

```bash
hivemind-client --app media-player send-mycroft --msg speak --payload '{"utterance": "hello"}'
```

## If there is no sound

- **The client has no grant.** `hivemind-core` refuses the message and sends `hive.policy.denied` to the client. The control script does not show it. Give the type with `hivemind-core allow-msg`.
- **No playback backend.** The log of the player says that no audio backends loaded. Install a backend as in step 1.
- **No program for speech.** The log of the player says `No playback functionality available`. Install SoX or PipeWire with the package manager of your system.
- **No audio device.** The computer must have a working audio output. A server with no sound card needs a virtual output, for example the PulseAudio `module-null-sink`.

---

[Home](index.md) · [Next →](configuration.md)
