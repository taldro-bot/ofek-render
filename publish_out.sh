#!/bin/bash
# 15.12: add finished videos to branch "out" WITHOUT downloading its 16 GB (only the file list is fetched). usage: publish_out.sh DIR "message" [branch]
set -u
D="$1"; MSG="$2"; BR="${3:-out}"
ls "$D"/*.mp4 >/dev/null 2>&1 || { echo "nothing to publish"; exit 0; }
git config remote.origin.promisor true; git config remote.origin.partialclonefilter blob:none
git config user.name ofek-bot; git config user.email bot@tal83.com
export GIT_INDEX_FILE=/tmp/pub.idx
for i in 1 2 3 4 5 6 7 8; do
  if git fetch -q --depth 1 --filter=blob:none origin "$BR"; then
    P=$(git rev-parse FETCH_HEAD); rm -f /tmp/pub.idx; git read-tree "$P" || exit 1
    U=$(git ls-files -s upload.txt | cut -d' ' -f2)
    if [ -n "$U" ]; then git cat-file blob "$U" > /tmp/up.txt || { sleep 5; continue; }; else : > /tmp/up.txt; fi
    [ -n "$(tail -c1 /tmp/up.txt)" ] && echo >> /tmp/up.txt
    for f in "$D"/*.mp4; do b=$(basename "$f" .mp4); grep -qx "$b" /tmp/up.txt || echo "$b" >> /tmp/up.txt; done
    for f in "$D"/*; do [ -f "$f" ] && git update-index --add --cacheinfo "100644,$(git hash-object -w "$f"),videos/$(basename "$f")"; done
    git update-index --add --cacheinfo "100644,$(git hash-object -w /tmp/up.txt),upload.txt"
    T=$(git write-tree --missing-ok) && C=$(git commit-tree "$T" -p "$P" -m "$MSG") && git push -q --no-thin origin "$C:refs/heads/$BR" && { echo "published to $BR"; exit 0; }
  fi
  sleep $((RANDOM % 20 + 5))
done
echo "publish failed"; exit 1
