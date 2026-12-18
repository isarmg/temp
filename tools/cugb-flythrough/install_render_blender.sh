#!/usr/bin/env bash
set -euo pipefail
: "${RUNNER_TEMP:?}" "${GITHUB_PATH:?}" "${BLENDER_ARCHIVE_SHA256:?}"
file=blender-4.3.2-linux-x64.tar.xz
archive="$RUNNER_TEMP/$file"
check() { printf '%s  %s\n' "$BLENDER_ARCHIVE_SHA256" "$1" | sha256sum -c -; }
if [[ ! -s "$archive" ]] || ! check "$archive"; then
  valid=false
  trap 'rm -f "$archive.part"' EXIT
  for mirror in \
    https://mirror.blender.org/release \
    https://download.blender.org/release \
    https://ftp.halifax.rwth-aachen.de/blender/release \
    https://ftp.nluug.nl/graphics/blender/release; do
    if curl -fLsS --connect-timeout 10 --max-time 120 \
      "$mirror/Blender4.3/$file" -o "$archive.part" && check "$archive.part"; then
      mv "$archive.part" "$archive"
      valid=true
      break
    fi
  done
  [[ "$valid" == true ]]
fi
tar -xf "$archive" -C "$RUNNER_TEMP"
printf '%s\n' "$RUNNER_TEMP/blender-4.3.2-linux-x64" >> "$GITHUB_PATH"
