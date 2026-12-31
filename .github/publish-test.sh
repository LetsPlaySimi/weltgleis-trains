#!/usr/bin/env bash
# Tries publish.sh against a made-up GitHub that often fails, before or after it has done what it was asked for.
#
#     .github/publish-test.sh [ROUNDS]
set -euo pipefail
export LC_ALL=C

here=$(cd "$(dirname "$0")" && pwd)
root=$(mktemp -d)
trap 'rm -rf "$root"' EXIT
mkdir "$root/bin"
export STORE=$root/store GH_REPO=a/b RELEASE=trains PAUSE=0 PATH=$root/bin:$PATH

# Each asset is a file "ID STATE NAME" with its content. FAIL is how many of 100 calls fail, BROKEN a kind of call that always does.
cat > "$root/bin/gh" <<'GH'
#!/usr/bin/env bash
shopt -s nullglob
echo "$*" >> "$STORE/../calls"
fail() { echo "HTTP 500" >&2; exit 1; }
unlucky() { ((RANDOM % 100 < FAIL)); }
asset() { local f; for f in "$STORE"/"$1 "*; do echo "$f"; done; }
named() { local f; for f in "$STORE"/*" $1"; do echo "$f"; done; }
[ -n "$BROKEN" ] && [[ "$*" =~ $BROKEN ]] && fail
late=; if unlucky; then if ((RANDOM % 2)); then fail; else late=1; fi; fi
case "$1 $2" in
  "release view") [ -d "$STORE" ] && echo 1 ;;
  "release upload")
    name=${4##*/}; [ -n "$(named "$name")" ] && fail
    n=$(($(cat "$STORE/../ids") + 1)); echo $n > "$STORE/../ids"
    if [ -n "$late" ] && ((RANDOM % 2)); then : > "$STORE/$n starter $name"; else cp "$4" "$STORE/$n uploaded $name"; fi ;;
  "release download") f=$(named "$5"); [ -n "$f" ] || fail; mkdir -p "$7"; cp "$f" "$7/$5" ;;
  "api --paginate") for f in "$STORE"/*; do set -- ${f##*/}; echo "$1 $2 $(stat -c %s "$f") $3"; done ;;
  "api -X")
    id=${4##*/}; f=$(asset "$id"); [ -n "$f" ] || fail
    if [ "$3" = DELETE ]; then rm "$f"; else name=${6#name=}; [ -n "$(named "$name")" ] && fail; set -- ${f##*/}; mv "$f" "$STORE/$1 $2 $name"; fi ;;
  *) echo "Unknown: $*" >&2; exit 1 ;;
esac
[ -z "$late" ] || fail
GH
chmod +x "$root/bin/gh"

names() { ls "$STORE" | cut -d' ' -f3 | sort | tr '\n' ' '; }
index() { cat "$STORE"/*" uploaded index.json"; }
# A version of the vehicles: out N has the files a-N.zip and b.N.png, and c.zip, which never changes.
make() {
  rm -rf "$root/out$1"; mkdir "$root/out$1"
  for f in "a-$1.zip" "b.$1.png" c.zip; do echo "$f" > "$root/out$1/$f"; done
  echo "{\"vehicles\":[{\"file\":\"a-$1.zip\",\"liveries\":[{\"file\":\"c.zip\",\"picture\":\"b.$1.png\"}]}]}" > "$root/out$1/index.json"
}
publish() { "$here/publish.sh" "$root/out$1" > "$root/log" 2>&1; }
begin() { rm -rf "$STORE"; mkdir "$STORE"; echo 0 > "$root/ids"; : > "$root/calls"; }
trap 'echo "Stopped in line $LINENO"; tail -20 "$root/log"' ERR
check() { if [ "$2" != "$3" ]; then echo "FAILED: $1"; echo "  expected: $2"; echo "  is:       $3"; tail -20 "$root/log"; exit 1; fi; }
for n in 1 2 3; do make $n; done
export FAIL=0 BROKEN=

begin
publish 1; check "first" "a-1.zip b.1.png c.zip index.json " "$(names)"
publish 2; check "files of the version before stay" "a-1.zip a-2.zip b.1.png b.2.png c.zip index.json " "$(names)"
publish 3; check "older ones go" "a-2.zip a-3.zip b.2.png b.3.png c.zip index.json " "$(names)"
: > "$root/calls"; publish 3; check "the same again uploads nothing" "" "$(grep upload "$root/calls" || true)"

begin; publish 1; before=$(index)
BROKEN="name=index.json" TRIES=3 publish 2 && check "says that it failed" 1 0
BROKEN='' publish 2; check "a stopped run is made up for" "$(cat "$root/out2/index.json")" "$(index)"

begin; publish 1
BROKEN="upload .*index.next" TRIES=3 publish 2 && check "says that it failed" 1 0
check "the index before stays" "$before" "$(index)"

begin; publish 1; mv "$STORE"/*" index.json" "$STORE/99 uploaded index.before.json"
BROKEN="upload" TRIES=2 publish 2 && check "says that it failed" 1 0
check "a missing index is put back first" "$before" "$(index)"

begin; publish 1; echo '{"vehicles":[]}' > "$root/out2/index.json"
publish 2 && check "refuses an empty index" 1 0
check "the index before stays" "$before" "$(index)"
make 2

rounds=${1:-60} failed=0
export FAIL=20 TRIES=12
for ((r = 1; r <= rounds; r++)); do
  FAIL=0 begin; FAIL=0 publish 1
  if publish 2; then check "round $r" "$(cat "$root/out2/index.json")" "$(index)"; for f in a-1.zip a-2.zip b.2.png c.zip; do check "round $r, $f" "$f" "$(cat "$STORE"/*" uploaded $f")"; done
  else failed=$((failed + 1)); [ -n "$(index)" ]; fi
done
echo "All fine. With 20 of 100 calls failing, $((rounds - failed)) of $rounds runs were published; the others kept an index."
