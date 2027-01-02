#!/usr/bin/env bash
# Puts the files that `build-trains` made on the release, for the workflow "Publish".
#
#     GH_REPO=owner/name RELEASE=trains .github/publish.sh OUT
#
# GitHub sometimes answers with an error, and sometimes has done what it was asked for all the same. So every step first looks at
# what is there, does only what is missing, and is repeated until it is done. The index is changed last, by renaming, because
# without it no game finds a vehicle: it is gone for a moment only, and the one before comes back if the new one cannot be put there.
set -euo pipefail
export LC_ALL=C # one order for sort and comm

out=$1
: "${GH_REPO:?}" "${RELEASE:?}"
tries=${TRIES:-7}
pause=${PAUSE:-3} # seconds after the first error, twice as many after each further one

work=$(mktemp -d)
index=index.json next=index.next.json old=index.before.json

# Inside of this `set -e` has no effect, so the steps below chain their commands with && or return by themselves.
retry() {
  local wait=$pause try
  for ((try = 1; try <= tries; try++)); do
    if "$@"; then return 0; fi
    echo "Attempt $try of $tries failed: $*" >&2
    if ((try < tries)); then sleep "$wait"; wait=$((wait * 2)); fi
  done
  return 1
}

# ---- What is on the release: lines of id, state, size and name

look() { gh api --paginate "repos/$GH_REPO/releases/$release/assets?per_page=100" --jq '.[] | "\(.id) \(.state) \(.size) \(.name)"' > "$work/there.new" && mv "$work/there.new" "$work/there"; }
id_of() { awk -v name="$1" '$4 == name { print $1 }' "$work/there"; }
is_there() { [ -n "$(id_of "$1")" ]; }
complete() { awk '$2 == "uploaded" && $3 > 0 { print $4 }' "$work/there" | sort; }
rename() { gh api -X PATCH "repos/$GH_REPO/releases/assets/$(id_of "$1")" -f name="$2" > /dev/null && look; }
delete() { if is_there "$1"; then gh api -X DELETE "repos/$GH_REPO/releases/assets/$(id_of "$1")" > /dev/null && look; fi; }

# ---- Steps

find_release() {
  release=$(gh release view "$RELEASE" --json databaseId --jq .databaseId 2> "$work/error") && [ -n "$release" ] && return 0
  cat "$work/error" >&2
  # Only when it really is not there. After any other error a second release would be wrong.
  if grep -q "release not found" "$work/error"; then
    gh release create "$RELEASE" --title "Vehicles" \
      --notes "The vehicles of this repository for the game, which downloads them by itself. Made automatically after every change."
  fi
  return 1
}

# Without an index, for example because a run was stopped in the middle, the one before is put back.
restore_index() {
  look || return 1
  if ! is_there $index && is_there $old; then rename $old $index; fi
}

read_index() {
  if is_there $index; then gh release download "$RELEASE" --pattern $index --dir "$work/before" --clobber
  else mkdir -p "$work/before" && echo '{"vehicles":[]}' > "$work/before/$index"; fi
}

upload_files() {
  look || return 1
  local file failed=0
  while read -r file; do
    # The rest of an upload that broke off is in the way of the next one.
    delete "$file" && gh release upload "$RELEASE" "$out/$file" < /dev/null || failed=1
  done < <(comm -13 <(complete) "$work/wanted")
  look && [ -z "$(comm -13 <(complete) "$work/wanted")" ] && return $failed
}

upload_index() {
  look && delete $next && gh release upload "$RELEASE" "$work/$next" < /dev/null && look &&
    complete | grep -x $next > /dev/null && awk -v size="$(wc -c < "$work/$next")" -v name=$next '$4 == name && $3 != size { exit 1 }' "$work/there"
}

swap_index() {
  look || return 1
  is_there $next || return 0 # was renamed, only the answer was an error
  if is_there $index; then delete $old && rename $index $old || return 1; fi
  rename $next $index
}

# What the index before names stays until the next change: somebody may just be downloading it.
tidy() {
  look || return 1
  local file failed=0
  while read -r file; do delete "$file" || failed=1; done < <(comm -23 <(awk '{ print $4 }' "$work/there" | sort) "$work/keep")
  return $failed
}

files_in() { jq -r '.vehicles[] | .file, (.sounds // empty | .file), (.liveries[] | .file, .picture // empty)' "$1" | sort -u; }

# ----

# A game that reads an empty index removes all vehicles.
jq -e '.vehicles | length > 0' "$out/$index" > /dev/null || { echo "There is no vehicle in $out/$index." >&2; exit 1; }
files_in "$out/$index" > "$work/wanted"
cp "$out/$index" "$work/$next"

retry find_release
trap 'retry restore_index; rm -rf "$work"' EXIT
retry restore_index
retry read_index
files_in "$work/before/$index" | cat - "$work/wanted" <(echo $index) | sort -u > "$work/keep"

retry upload_files
if cmp -s "$out/$index" "$work/before/$index"; then
  echo "The index stays as it is."
else
  retry upload_index
  retry swap_index
fi
# Files that are left over do no harm, and the next run tries again.
retry tidy || echo "::warning::Some old files could not be removed."
echo "Published $(wc -l < "$work/wanted") files and the index."
