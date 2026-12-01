# Shared training tools

One Dex session opens three separately deployed development tools. Each
Deployment, Service and namespace has the tool's name:

- `/ttyd/`: ttyd serves the shared Zellij session. The non-root process uses
  the `ttyd` ServiceAccount with cluster-admin rights for lab exercises.
- `/code/`: code-server opens `/repo` as a viewer, with Nord and Geist Mono.
  It has no Kubernetes token or model API key.
- `/scalar/`: [Scalar](requester.md) sends editable requests to the model API.

Each viewer mounts its own verified snapshot at `/repo` **read-only**. The
separate home PVCs retain preferences; `/tmp` is writable. Files edited in
one tool's home do not appear in the other tool. Neither viewer clones Git.

At bootstrap the RustFS `publish-materials` hook resolves the public training
repository's `main` once per generation. It archives the main repository
(submodule contents are not included), writes `repos/<commit>.tar.gz` to the
`lab-materials` bucket, then activates `generations/<generation>.json` with the
commit and SHA-256. A dedicated publisher can write; the viewers' init containers
only have a read-only materials account, never the models or observability keys.

To refresh explicitly, increment `materialsGeneration` (default 1) in the
environment JSON and sync Helmfile. Identical generation numbers reuse their
published snapshot even after a pod restart or a new push to `main`. Inspect
`/repo/.lab-revision` in either tool. A blank disk resolves `main` anew.

On devenv with a chat model enabled, run `opencode` in ttyd for interactive
chat, or `opencode run "Explain an embedding in one sentence."`. OpenCode
2.4.1 uses the private agentgateway Service and the existing model key from
the terminal environment. Its local provider uses Chat Completions without
tool calls; the model is not configured for agentic shell or file operations.
The bastion image includes the checksum-verified OpenCode binary and Helix (`hx`), the default editor.
The separate `vi` command comes from Fedora’s `vim-minimal` package. Use `/tmp` or the writable
home directory to edit files; `/repo` is read-only.
