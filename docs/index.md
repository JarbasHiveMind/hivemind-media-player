# HiveMind Media Player documentation
<!-- agent-hint
covers: the reading order of the pages
source: hivemind_player_protocol/__init__.py, hivemind-player-ctl.py
generated: no
verify: python3 docs/check_examples.py
see: ../README.md
-->

Play media and speech on a device that has no voice assistant, and control it over a HiveMind mesh.

```mermaid
flowchart LR
    C[Controller] -- HiveMind connection --> S[hivemind-core<br/>with the player plugin]
    S --> M[ovos-media<br/>playback]
    S --> A[ovos-audio<br/>speech]
    S -.-> P[ovos-PHAL<br/>volume]
    M --> O((Speaker))
    A --> O
```

The [README](../README.md) has the install command and a quickstart.

| Page | What you get there |
| :--- | :--- |
| [Getting started](getting-started.md) | Set up the player and a controller, then check that sound plays |
| [Configuration](configuration.md) | The plugin key, the `mycroft.conf` blocks, playback backends and container files |
| [Control script](control-script.md) | Each command and option of `hivemind-player-ctl.py` |
| [Permissions](permissions.md) | The message types that you can give to a client |
| [Architecture](architecture.md) | How a message goes from a client to the speaker and back |
