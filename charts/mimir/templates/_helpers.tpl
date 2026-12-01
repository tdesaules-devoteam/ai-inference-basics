{{- define "lab-mimir.selector" -}}
app.kubernetes.io/component: monolith
app.kubernetes.io/instance: {{ .Release.Name }}
app.kubernetes.io/name: mimir
{{- end }}
