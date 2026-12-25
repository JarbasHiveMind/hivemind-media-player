# Control script
<!-- agent-hint
covers: hivemind-player-ctl.py commands, options and credentials
source: hivemind-player-ctl.py
generated: no
verify: python3 docs/check_examples.py
see: permissions.md
-->

`hivemind-player-ctl.py` sends playback commands to the player from a terminal. The file is in the repository. The `hivemind-player-protocol` package does not install it.

## Run it

It needs `hivemind-bus-client`. [Getting started](getting-started.md#5-set-up-the-controller) gives the install steps.

```bash
python hivemind-player-ctl.py play "http://example.com/track.mp3"
python hivemind-player-ctl.py pause
python hivemind-player-ctl.py --host <player_ip> --key <access_key> --password <password> resume
```

Put the options before the command.

## Commands

| Command | Message that it sends |
| :--- | :--- |
| `play URI` | `ovos.common_play.play` |
| `pause` | `ovos.common_play.pause` |
| `resume` | `ovos.common_play.resume` |
| `next` | `ovos.common_play.next` |
| `prev` | `ovos.common_play.previous` |
| `shuffle.set` | `ovos.common_play.shuffle.set` |
| `shuffle.unset` | `ovos.common_play.shuffle.unset` |
| `repeat.set` | `ovos.common_play.repeat.set` |
| `repeat.unset` | `ovos.common_play.repeat.unset` |
| `interactive` | Opens a prompt that accepts the commands above, and `quit` |

`play` sends the address as one audio track. The title is `Playback of` and the file name. The player must be able to reach the address. A `file://` address names a file on the player.

The client needs a grant for each message that the script sends. See [Permissions](permissions.md).

## Options

| Option | Value when you omit it |
| :--- | :--- |
| `--key` | The access key in the identity file |
| `--password` | The password in the identity file |
| `--host` | The host in the identity file |
| `--port` | The port in the identity file, else 5678 |

The script reads the identity of the application `media-player`, in `~/.config/hivemind/media-player/_identity.json`. When that file does not exist, it reads the shared `~/.config/hivemind/_identity.json`. A host without `ws://` or `wss://` gets `ws://`.

## Limits

The script has no command for stop or status, and it prints no reply from the player. To send a stop, use the client library:

```bash
hivemind-client --app media-player send-mycroft --msg ovos.common_play.stop --payload '{}'
```

---

[← Configuration](configuration.md) · [Home](index.md) · [Next →](permissions.md)
