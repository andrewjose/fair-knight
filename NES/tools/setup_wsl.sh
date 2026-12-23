#!/usr/bin/env bash
# One-time setup for building/testing Fair Knight NES in WSL Ubuntu (no cloud workspace needed).
set -e
sudo apt-get update
sudo apt-get install -y cc65 python3 python3-venv python3-pip
python3 -m venv "$HOME/fkenv"
"$HOME/fkenv/bin/pip" install cynes numpy pillow py65
echo "Done. In every shell: source \$HOME/fkenv/bin/activate"
echo "Check: ca65 --version && python -c 'import cynes, py65, numpy, PIL; print(1)'"
