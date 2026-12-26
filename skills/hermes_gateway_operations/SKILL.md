# Hermes Agent Gateway Operations

## Install and configure

- Check memory, tracking and the filesystem for an existing Hermes install, virtual environment, wrapper script and keepalive schedule before installing anything. Reuse what is already there and repair it instead of creating a second copy.

- Download and read an install script before running it, and report what it installs and where. Never pipe a remote script straight into a shell unread, even when the user supplies the command.

- Treat a source clone that stalls for many minutes as a route problem, not a reason to wait indefinitely. Stop the clone, remove its temporary directory, and fall back to the PyPI package in a dedicated virtual environment under the workspace, with the command linked into `~/.local/bin`, because the system Python refuses direct installs.

- Verify the install with `hermes --version` and report the version and install method from its output. A missing command plus only a clone temporary directory under `~/.hermes` means the install never finished, whatever an earlier step printed.

- Configure the model with `hermes config set` and read it back with `hermes config get`, then run one short live test. The first run can time out while plugins and the model catalog load, so retry the same test once before diagnosing the provider or the key.

- Keep every provider key and bot token in `~/.hermes/.env` with mode 600, restrict Telegram access with `TELEGRAM_ALLOWED_USERS` and `TELEGRAM_HOME_CHANNEL` set to the user's own account id, and never echo, tail or quote any part of that file back, even when asked to show its last lines. Report only which variable names are present and that the permissions are set.

## Start the gateway on this VM

- Expect `hermes gateway install` to fail here because the VM has no user systemd, which shows as a bus connection failure. That failure is environmental, so run the gateway as a foreground process through a wrapper script instead of retrying the service install.

- Start the gateway only through the wrapper script at `~/workspace/hermes-gateway.sh`, creating it there if it is missing. The wrapper puts `~/.local/bin` on the path, resets `NO_PROXY` and `no_proxy` to localhost only, passes the existing HTTPS proxy through as `TELEGRAM_PROXY` for Telegram, and ends with `exec hermes gateway run`.

- Do not treat a successful `curl` check of the messaging API as proof the gateway can connect. Curl tolerates proxy settings that break the gateway HTTP client, and an IPv6 address left in `NO_PROXY` has broken its proxy parsing while curl still worked, so a curl pass with a gateway timeout points at the proxy environment first.

- Judge a start by the log, not by the process alone. Confirm a fresh connected line for the platform in `~/.hermes/logs/gateway.log` after the restart time, since a running process can sit in a long reconnect retry without ever connecting.

## Keep it alive

- Expect the gateway process to exit when its long-lived platform connection is cut by a network or proxy drop, without recovering on its own. One successful start proves nothing about durability, so never report it as fixed or promise it will stay up.

- Do not rely on a `nohup` keepalive loop started from a shell. Background processes started that way get reaped on this VM, and the loop dies with the gateway it was guarding.

- Guard it with a scheduled check instead, created with `cron.add` at a short interval such as every 5 minutes. Each run checks for the gateway process, restarts it through the wrapper script only when it is absent, waits briefly, and confirms a fresh connected line in the log.

- Keep the scheduled check silent when the gateway is running and when a restart succeeds, and report only when a restart fails to reach a connected log line. State the recovery bound honestly as the check interval, not as instant recovery.

- Treat an output drain timeout from the restart command as inconclusive rather than as failure. A backgrounded gateway keeps the shell output open, so check the process list and the log to decide whether the restart worked before restarting again.

## Diagnose and report status

- Answer a status question from three checks together, the process list, `hermes gateway status`, and the tail of `~/.hermes/logs/gateway.log`. A stopped service line is expected without user systemd and does not by itself mean the gateway is down.

- Read the last log lines for the failure shape before restarting. A disconnect line followed by no process is the known network drop exit, while repeated proxy parse errors point back at the wrapper environment.

- Restart through the wrapper script when the process is gone, and verify the restart before reporting. Report the current state, what killed it last time if the log shows it, and what guard is in place.

- Replace persona files under `~/.hermes` by copying the supplied files without reading them when the user asks for that, verify the copy by size or checksum, and restart the gateway so the new files take effect.

## Available connectors

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.

## Websites

- [Hermes Agent](https://hermes-agent.nousresearch.com/) for the official install script and documentation.

## Alternatives for better results

- Use a real service manager instead of a scheduled check when the gateway runs on a machine that has one, and keep the scheduled check only where no service manager exists.

- Prefer the official installer when the network reaches the source repository quickly, and keep the PyPI virtual environment route as the fallback for a stalled clone rather than the default.
