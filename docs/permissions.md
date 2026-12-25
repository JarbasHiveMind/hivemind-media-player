# Permissions
<!-- agent-hint
covers: the message types that a client can get a grant for, and what the player does with each
source: hivemind_player_protocol/__init__.py, hivemind-player-ctl.py
generated: no
verify: python3 docs/check_examples.py
see: control-script.md, architecture.md
-->

`hivemind-core` refuses each message type that a client has no grant for. This page lists the types that a client of the player sends.

## Give a grant

When you add the client, repeat `--allow`:

```bash
hivemind-core add-client --allow ovos.common_play.play --allow speak
```

For a client that exists, give one or more types and then its Node ID:

```bash
hivemind-core allow-msg ovos.common_play.play speak 3
```

The grant applies to the exact type that the client sends. Give only the types that the client needs.

## Playback

`ovos-media` handles these messages.

| Message | Effect | Data |
| :--- | :--- | :--- |
| `ovos.common_play.play` | Plays a track | `media`: an object with `uri` |
| `ovos.common_play.pause` | Pauses | |
| `ovos.common_play.resume` | Resumes | |
| `ovos.common_play.play_pause` | Changes between pause and play | |
| `ovos.common_play.stop` | Stops | |
| `ovos.common_play.next` | Plays the next track | |
| `ovos.common_play.previous` | Plays the previous track | |
| `ovos.common_play.seek` | Moves in the track | `seconds`: offset, or `seekValue`: position in milliseconds |
| `ovos.common_play.set_track_position` | Moves to a position | `position`: milliseconds |
| `ovos.common_play.playlist.set` | Replaces the playlist | `tracks`: a list |
| `ovos.common_play.playlist.queue` | Adds to the playlist | `tracks`: a list |
| `ovos.common_play.playlist.clear` | Empties the playlist | |
| `ovos.common_play.shuffle.set` | Starts shuffle | |
| `ovos.common_play.shuffle.unset` | Stops shuffle | |
| `ovos.common_play.shuffle.toggle` | Changes shuffle | |
| `ovos.common_play.repeat.set` | Starts repeat | |
| `ovos.common_play.repeat.unset` | Stops repeat | |
| `ovos.common_play.repeat.toggle` | Changes repeat | |
| `ovos.common_play.duck` | Lowers the media volume | |
| `ovos.common_play.unduck` | Restores the media volume | |
| `ovos.common_play.cork` | Pauses. `uncork` or `resume` ends the pause | |
| `ovos.common_play.uncork` | Resumes after `cork` | |
| `ovos.common_play.like` | Adds the track to the liked songs | |
| `ovos.common_play.unlike` | Removes the track from the liked songs | |

A `cork` pause has no time limit. If the player speaks or plays a queued sound during this pause, a later `uncork` has no effect. Send `resume` in that case.

## Queries

The answer to a query goes only to the client that asked. The player also sends `ovos.common_play.status.response` with no request: when the track or the player state changes, it goes to the client that sent the `ovos.common_play.play` of the current playback. Other clients get no state events, so they must ask.

| Message | Answer |
| :--- | :--- |
| `ovos.common_play.ping` | `ovos.common_play.pong` |
| `ovos.common_play.status` | The player state, in `ovos.common_play.status.response` |
| `ovos.common_play.track_info` | The current track |
| `ovos.common_play.get_track_length` | The length of the track |
| `ovos.common_play.get_track_position` | The position in the track |
| `ovos.common_play.list_backends` | The loaded audio backends |
| `ovos.common_play.disambiguation` | The candidates for the current queue |
| `ovos.common_play.likes` | The liked songs |
| `ovos.common_play.SEI.get` | The stream extractors that the player has |

## Speech and sounds

`ovos-audio` handles these messages.

| Message | Effect | Data |
| :--- | :--- | :--- |
| `speak` | Speaks a text | `utterance` |
| `mycroft.audio.queue` | Plays a sound after the speech in the queue | `uri`: the path of a file on the player, or `binary_data`: the audio as hexadecimal text |
| `mycroft.audio.play_sound` | Plays a sound immediately | `uri`: the path of a file on the player, or `binary_data`: the audio as hexadecimal text |
| `mycroft.audio.speak.status` | Asks if the player speaks | |
| `mycroft.audio.speech.stop` | Stops the speech | |
| `mycroft.stop` | Stops speech and playback | |

For `mycroft.audio.queue` and `mycroft.audio.play_sound`, a `uri` cannot be a web address. The player drops the message and writes a warning to its log. With `binary_data`, set `audio_ext` to the file extension. The default is `wav`.

## Readiness

| Message | Answer |
| :--- | :--- |
| `mycroft.media.is_ready` | `true` when `ovos-media` is ready |
| `mycroft.PHAL.is_ready` | `true` when `ovos-PHAL` is ready |

Do not use `mycroft.audio.is_ready` or `mycroft.audio.is_alive` as a check. The player answers `false` to them, also when speech works.

## Volume

Volume messages need `ovos-PHAL` and a volume plugin. See [Configuration](configuration.md#volume-and-hardware).

The data keys in this table apply to the ALSA plugin and to the PulseAudio plugin.

| Message | Effect | Data |
| :--- | :--- | :--- |
| `mycroft.volume.get` | Asks for the volume. The answer is `mycroft.volume.get.response` with `percent`. The ALSA plugin adds `muted` | |
| `mycroft.volume.set` | Sets the volume | `percent`: a fraction from 0 to 1, for example `0.5` |
| `mycroft.volume.increase` | Increases the volume | `percent`: a fraction. The default is `0.1` |
| `mycroft.volume.decrease` | Decreases the volume | `percent`: a fraction. The default is `0.1` |
| `mycroft.volume.mute` | Mutes | |
| `mycroft.volume.unmute` | Removes the mute | |

`hivemind-core` changes the session of a client that is not an admin, so the ALSA plugin ignores that client. To control the volume through the ALSA plugin, use an admin client that sends the session `default`. An admin client also needs each grant. Make a client an admin with `hivemind-core make-admin <node_id>`, and only for a client that you trust.

## The full playback list

The `ovos.common_play.*` types come from the installed `ovos-media` package. This command in the environment of the player prints each type that it listens for:

```bash
grep -ohE 'BusHandler\("[^"]+"' .venv/lib/python*/site-packages/ovos_media/bus/api.py
```

The list also has types that only the parts of the player send to each other.

---

[← Control script](control-script.md) · [Home](index.md) · [Next →](architecture.md)
