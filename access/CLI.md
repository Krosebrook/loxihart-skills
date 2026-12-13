# Toolchest from a command line (CLI)

From the extracted builder or repository root, run `python3 scripts/personalize.py` on macOS/Linux or `py -3 scripts/personalize.py` on Windows. Add the listed skill ID as the last argument. Enter skips a question, q cancels, and y confirms saving.

## Local terminal

Confirm your operating system, shell, working directory and required tools first. Enter slash commands inside the named assistant. Enter shell commands in the matching terminal. Windows PowerShell and a Linux shell in WSL have separate paths and dependencies.

## IDE terminal, browser terminal or remote shell

A graphical window can contain a terminal. Check the active machine, workspace and storage lifetime before writing files. A remote command may create output on the remote machine. Transfer it only through an approved route.

## Automation or headless use

Avoid interactive setup in unattended runs. Supply approved settings in advance or stop with missing inputs. Do not interpret an unattended prompt as consent. A demo or self-test does not establish production readiness.

The builder runs on the machine with Python 3.10+. It writes a ZIP there only after confirmation. The destination assistant can be on another device. The portable edition includes no plugins, hooks or MCP servers in the exported ZIP.

No terminal access? Use the [GUI guide](GUI.md).
