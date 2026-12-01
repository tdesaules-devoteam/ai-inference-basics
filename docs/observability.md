# Observability

Open `/grafana/` on the lab web origin and sign in with the shared Dex account.
In Explore select Mimir (Prometheus), Loki (logs) or Tempo (traces). Helmfile
provisions these three data sources; no dashboards are installed.

`otel-node` collects container logs, host and kubelet metrics. `otel-cluster`
collects Kubernetes events, cluster metrics, vLLM and Envoy scrapes and the
gateways' OTLP spans. Only eligible GPU nodes supply DCGM metrics. Agentgateway access logs
contain the request ID, model and token counts; these fields are not Loki
index labels. A sampling rate of 100 is intentional for this local lab.

- Mimir: query `vllm:generation_tokens_total{model="qwen3-0-6b"}`.
- Loki: query `{k8s_namespace_name="agentgateway"} | json` and filter by request ID.
- Tempo: search `{ resource.service.name = "envoy-gateway" }` for web traffic,
  `agent-gateway` for the model API and `vllm` for inference spans. The operation
  name (for example `ingress`) is independent of the service name. Existing
  traces retain the service name used when they were ingested.

RustFS stores logs in `loki`, traces in `tempo`, and Mimir data in `mimir-blocks`,
`mimir-ruler` and `mimir-alertmanager`. Kyverno distributes a dedicated account
for these five buckets. The models account has no access to them. Grafana uses
a PVC for its configuration and database. Keep model prompts and credentials out
of telemetry.

Mimir runs as one process (`-target=all`) on this single-node lab. The
`mimir-gateway` ClusterIP sends reads and writes directly to it, without an
NGINX pod. Its StatefulSet retains the name `mimir-ingester`, the PVC
`storage-mimir-ingester-0` and TSDB path `/data/tsdb` to replay the existing
write-ahead log on upgrades. The former store-gateway and compactor PVCs
may remain after migration; they are not mounted by the monolith.

`node tests/browser/qualify.mjs` exercises the authenticated browser and datasource
path. It submits a uniquely marked chat request, checks Mimir's generation token
counter, matches the reported token total in Loki and searches Tempo for the
corresponding span. See [lab access](lab.md) for qualification credentials.
