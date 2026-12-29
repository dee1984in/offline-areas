#!/bin/sh
# Signs a list of areas, so that the app takes it:   sh sign.sh REGION/FILE LIST > SIGNED
# AREA_KEY has the secret key, as new_key.sh made it. The app holds the public half: lib/offline/area_seal.dart, which
# also says what is signed. Needs openssl 3 and nothing else, as this is the one place that sees the key.
set -eu
umask 077
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
printf '%s\n' "$AREA_KEY" > "$tmp/key"
{ printf 'offline areas 1\n%s\n' "$1"; cat "$2"; } > "$tmp/all"
openssl pkeyutl -sign -rawin -inkey "$tmp/key" -in "$tmp/all" -out "$tmp/sum"
printf 'RCS1 %s\n' "$(base64 < "$tmp/sum" | tr -d '\n')"
cat "$2"
