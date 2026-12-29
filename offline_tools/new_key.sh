#!/bin/sh
# Makes the key that signs the areas, once:   sh new_key.sh OWNER/REPO
# The secret half goes straight into that repository's secrets, where GitHub's own jobs can use it and nobody can read it
# again. It is on no disk and on no screen. What this prints is the public half, for areaKeys in the app.
# A new key any time later: put its public half beside the old one, and take the old one out some versions on.
set -eu
key=$(openssl genpkey -algorithm ed25519)
printf '%s\n' "$key" | gh secret set AREA_KEY --repo "$1"
printf '%s\n' "$key" | openssl pkey -pubout -outform DER | tail -c 32 | base64
