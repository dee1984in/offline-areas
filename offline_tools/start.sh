#!/bin/sh
# Once, by the owner of the repository, on a computer where the GitHub program `gh` is signed in as them (on Windows in Git
# Bash):   sh offline_tools/start.sh OWNER/REPO
# Shows the repository to everybody, makes the key that signs the areas, and has GitHub make the first two. The last line
# is the public half of the key, for the app.
set -eu
here=$(cd "$(dirname "$0")" && pwd)
gh repo edit "$1" --visibility public --accept-visibility-change-consequences
public=$(sh "$here/new_key.sh" "$1")
gh workflow run build.yml --repo "$1" -f names="new-england south-india"
echo "$public"
