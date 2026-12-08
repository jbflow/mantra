#!/bin/sh
cd "$(dirname "$0")"
python3 install_remote_script.py
status=$?
printf "\n"
read -r -p "Press Return to close this window..." _
exit "$status"
