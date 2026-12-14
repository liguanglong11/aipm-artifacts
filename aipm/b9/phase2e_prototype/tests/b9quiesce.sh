#!/bin/bash
# EXPERIMENTAL / DISPOSABLE / NOT FOR PRODUCTION
# Root/admin Broker-UID quiescence gate for the Phase 2E test broker.
set -u
STORE='/Library/Application Support/AIPM-B9Test/store'
LABEL='system/com.aipm.b9.testbroker'
PLIST='/Library/LaunchDaemons/com.aipm.b9.testbroker.plist'
launchctl bootout "$LABEL" 2>/dev/null || true
sleep 0.5
# Kill every process running with the broker test UID (this includes old
# broker children). System per-user daemons may respawn; verify store FDs.
pids=$(ps -axo pid=,user= | awk '$2=="b9broker" {print $1}')
if [ -n "$pids" ]; then
  # shellcheck disable=SC2086
  kill -9 $pids 2>/dev/null || true
fi
sleep 1
# Recheck: no old process may have an open fd to the protected store.
if lsof -u b9broker 2>/dev/null | grep -F "$STORE" >/dev/null; then
  echo "QUIESCE_FAIL store_fd_remains"
  lsof -u b9broker 2>/dev/null | grep -F "$STORE" | head -20
  exit 1
fi
# Re-verify there is no process whose command path is the test broker binary.
if ps -axo user=,command= | awk '$1=="b9broker"' | grep -F 'AIPM-B9Test/bin/b9brokerd' >/dev/null; then
  echo "QUIESCE_FAIL broker_process_remains"
  exit 1
fi
launchctl bootstrap system "$PLIST"
sleep 1
echo "QUIESCE_OK"
