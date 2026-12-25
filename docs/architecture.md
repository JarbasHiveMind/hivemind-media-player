# Architecture
<!-- agent-hint
covers: startup of the plugin, the internal bus, routing to clients, sessions and questions
source: hivemind_player_protocol/__init__.py, pyproject.toml
generated: no
verify: python3 docs/check_examples.py
see: permissions.md
-->

This page shows how a message goes from a client to the speaker, and how an answer goes back.

```mermaid
sequenceDiagram
    participant C as Client
    participant H as hivemind-core
    participant B as Internal bus
    participant M as ovos-media
    C->>H: ovos.common_play.status
    H->>H: check the grant and set the session
    H->>B: message with source = client
    B->>M: handler
    M->>B: response with destination = client
    B->>H: player plugin selects the client
    H->>C: ovos.common_play.status.response
```

## Startup

`hivemind-core` loads the class `HiveMindPlayerProtocol` through the entry point `hivemind-player-agent-plugin` of the group `hivemind.agent.protocol`. The class then does these steps:

1. It reads `disable_media` from its block in `server.json`.
2. It sets `enable_old_audioservice` to `false`.
3. It makes the `ovos-audio` `PlaybackService`, which the player uses for speech and sounds.
4. It makes and starts the `ovos-media` `MediaService`, unless `disable_media` is `true`.
5. It subscribes to two events on the internal bus.
6. It loads `ovos-PHAL` when that package is installed.

All parts run in the process of `hivemind-core`. They share one internal bus, an in-process `FakeBus`. No OVOS messagebus server is necessary.

## Bus events that the plugin handles

| Event | What the plugin does |
| :--- | :--- |
| `message` | Sends a message of the internal bus to the clients that its destination names |
| `hive.send.downstream` | Sends a HiveMessage that a component on the device asks for |

### Answers to clients

The plugin reads `destination` in the message context. It sends the message to each connected client that the destination names, and it sets `source` to `hive`. Other clients do not get it.

The plugin does not send a message whose `source` names a connected client. Such a message is a request, not an answer.

### `hive.send.downstream`

The message data has `msg_type`, `payload` and `peer`.

- `propagate` and `broadcast` go to all connected clients.
- `escalate` does nothing here.
- Each other type goes to `peer`. When that client is not connected, the plugin emits `hive.client.send.error`.

## Sessions

`hivemind-core` gives each client that is not an admin its own session. The player is one device, so `ovos-media` and `ovos-audio` run with `validate_source` set to `false`. They act on each session that passes the grants.

## Questions

The player answers no natural language question. Its `natural_language_query` method returns only the end marker. `hivemind-core` calls it for a `QUERY` or a `CASCADE`. For a `QUERY` with no upstream node, the client gets `hive.query.timeout` with the error `no_answer`. With an upstream node, `hivemind-core` sends the query there.

---

[← Permissions](permissions.md) · [Home](index.md)
