#!/usr/bin/env bash
# Every production and every publishing visit checks that the heartbeat is alive, and starts it again if not.
for s in waiting queued pending in_progress; do
  n=$(gh run list -w heartbeat.yml -s $s --json databaseId -q length) || exit 0      # GitHub unreachable: the next visit will check
  [ "$n" -gt 0 ] && exit 0
done
sleep 20      # a beat may be handing over to the next one right now
for s in waiting queued pending in_progress; do [ "$(gh run list -w heartbeat.yml -s $s --json databaseId -q length)" -gt 0 ] && exit 0; done
echo "heartbeat was missing: started again"; gh workflow run heartbeat.yml
