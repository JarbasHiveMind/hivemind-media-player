# AGENTS.md

`hivemind-player-protocol` is a `hivemind.agent.protocol` plugin for `hivemind-core`. It makes a device into a media player that HiveMind clients control. The repository name is `hivemind-media-player`.

## Map

| Path | Contents |
| :--- | :--- |
| `hivemind_player_protocol/__init__.py` | `HiveMindPlayerProtocol`: startup and message routing |
| `hivemind_player_protocol/version.py` | The version, which the release workflow writes |
| `hivemind-player-ctl.py` | The control script. The wheel does not contain it |
| `pyproject.toml` | Dependencies, extras and the entry point |
| `tests/e2e/` | End-to-end tests with `hivescope` and `hivemind-core` in one process |
| `tests/test_*.py` | Routing and identity tests |
| `Dockerfile`, `docker-compose.yml`, `docker_entrypoint.sh` | Container files |
| `*.example`, `.env.example` | Example configuration files |
| `docs/` | User documentation. Start at `docs/index.md` |

## Test and lint

`.github/workflows/build_tests.yml` installs the extras `test` and `e2e` and runs `tests/`. To do the same here:

```bash
uv venv
uv pip install --python .venv/bin/python --prerelease=allow -e ".[test,e2e]"
.venv/bin/python -m pytest tests/
```

`.github/workflows/coverage.yml` measures the coverage of `hivemind_player_protocol`.

`.github/workflows/lint.yml` runs ruff. A ruff finding does not fail the job.

```bash
ruff check . --exclude _gh_automations
```

After a change to a docs page, the config key, the control script, the extras or the entry point, run:

```bash
python3 docs/check_examples.py
```

## Rules that a test or a workflow enforces

- The player does not send a message to a client when its `source` names a connected client (`tests/test_a_request_is_not_a_response.py`).
- The control script asks for the identity of the application `media-player` and gives it to the client (`tests/test_identity_app_name.py`).
- The embedded `ovos-media` acts on a client session that is not `default` (`tests/e2e/test_embedded_media.py`).
- A client gets `hive.policy.denied` for a message type with no grant, and one client does not get the answers for another (`tests/e2e/test_media_player.py`).
- OPM must find a plugin in the package (`.github/workflows/opm-check.yml`).
- A merge into `dev` publishes an alpha release (`.github/workflows/release_workflow.yml`). Do not edit `version.py` by hand.
