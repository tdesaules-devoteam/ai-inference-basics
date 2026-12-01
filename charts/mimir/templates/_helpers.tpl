{{- define "lab-mimir.selector" -}}
app.kubernetes.io/component: ingester
app.kubernetes.io/instance: {{ .Release.Name }}
app.kubernetes.io/name: mimir
{{- end }}
