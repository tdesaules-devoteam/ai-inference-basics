#!/usr/bin/env bash
# Verify isolation and snapshot consistency in the actual runtime containers.
set -euo pipefail
for identity in system:serviceaccount:ttyd:ttyd system:serviceaccount:headlamp:headlamp; do
  kubectl auth can-i '*' '*' --all-namespaces --as="$identity" | grep -Fx yes
done
expected=''
for tool in ttyd code-server; do
  run=(kubectl -n "$tool" exec "deployment/$tool" -c "$tool" --)
  revision=$("${run[@]}" cat /repo/.lab-revision)
  [[ $revision =~ ^[0-9a-f]{40}$ && ( -z $expected || $revision == "$expected" ) ]]
  expected=$revision
  "${run[@]}" sh -ec 'test -s /repo/README.md; ! touch /repo/.lab-write-probe; touch /tmp/.lab-write-probe; rm /tmp/.lab-write-probe'
done
kubectl -n ttyd exec deployment/ttyd -- kubectl auth can-i '*' '*' --all-namespaces | grep -Fx yes
kubectl -n code-server exec deployment/code-server -- test ! -e /var/run/secrets/kubernetes.io/serviceaccount/token
echo "Both viewers use read-only materials at $expected."
