# Audiodeskription Webapp

A Flask-based web application that runs the Audiodeskription pipeline: VAD pause detection, Whisper transcription, scene image extraction, and GPT-powered audio description generation.

## Quick Start (Docker)

```bash
docker build -f webapp/Dockerfile -t audiodeskription-webapp .

docker run \
  -p 5000:5000 \
  -e OPENAI_API_KEY=sk-... \
  -v /my/local/jobs:/app/jobs \
  audiodeskription-webapp
```

Then open [http://localhost:5000](http://localhost:5000).

---

## Kubernetes / ArgoCD Deployment

All Kubernetes manifests live in [`k8s/`](../k8s/) and are managed by Kustomize.
Point an ArgoCD **Application** at that directory — ArgoCD will create every resource
(Namespace, ConfigMaps, Secret, PVC, Deployment, Service, Ingress) automatically.

### ArgoCD Application manifest

Save this as `k8s/argocd-app.yaml` (already included) and apply it **once** into the
`argocd` namespace. It is **not** part of the Kustomize root so ArgoCD doesn't try to
manage itself.

```yaml
apiVersion: argoproj.io/v1alpha1
kind: Application
metadata:
  name: audiodeskription
  namespace: argocd
spec:
  project: default
  source:
    repoURL: https://github.com/YOUR_ORG/Audiodeskriptionen_SS25   # ← replace
    targetRevision: main
    path: k8s
  destination:
    server: https://kubernetes.default.svc
    namespace: audiodeskription
  syncPolicy:
    automated:
      prune: true
      selfHeal: true
    syncOptions:
      - CreateNamespace=true
      - ServerSideApply=true
```

```bash
# Apply once – ArgoCD takes it from there
kubectl apply -k k8s/argocd/root -n argocd
```

### Pre-flight checklist

> [!IMPORTANT]
> Complete these steps **before** applying the Application manifest:
>
> 1. **Image** — set your real image reference in `k8s/base/deployment.yaml` and the relevant `k8s/overlays/*/kustomization.yaml`:
>    `ghcr.io/YOUR_ORG/audiodeskription-webapp:latest`
> 2. **Domain** — replace `audiodeskription.example.com` in `k8s/base/ingress.yaml`.
> 3. **OpenAI API key** — inject the real key via External Secrets Operator or ArgoCD Vault Plugin
>    instead of committing it in `k8s/secret.yaml`.
> 4. **Storage class** — update `storageClassName` in `k8s/base/pvc.yaml` to match your cluster
>    (e.g. `gp2`, `longhorn`, `ceph-rbd`).

### What ArgoCD deploys (`k8s/overlays/staging`)

The recommended setup uses the App of Apps pattern:

| Path | Purpose |
|------|---------|
| `k8s/argocd/root` | Root ArgoCD Application. Points to `k8s/argocd/apps`. |
| `k8s/argocd/apps` | Child ArgoCD Applications for staging and release. |
| `k8s/overlays/staging` | Staging deployment in `audiodeskription-staging`, pinned by CI to a `sha-*` image tag. |
| `k8s/overlays/release` | Release deployment in `audiodeskription`, pinned by release-please to a version tag. |

If you manage the root ArgoCD Application outside this repository, point it to
`webapp/k8s/argocd/apps` and deploy it into the `argocd` namespace. The child
Applications then deploy staging and release into their own target namespaces.

| File | Resource | Purpose |
|------|----------|---------|
| `base/namespace.yaml` | Namespace | `audiodeskription` |
| `base/configmap-gpt.yaml` | ConfigMap `gpt-config` | GPT model presets → `/app/config/gpt_config.yaml` |
| `base/configmap-prompts.yaml` | ConfigMap `prompts-config` | Prompt `.txt` files → `/app/config/prompts/` |
| `overlays/*/openai-sealedsecret.yaml` | SealedSecret | OpenAI API key for staging/release |
| `overlays/*/huggingface-sealedsecret.yaml` | SealedSecret | Hugging Face model hub token for staging/release |
| `base/pvc.yaml` | PVC `audiodeskription-jobs` | 50 Gi scratch space for `/app/jobs` |
| `base/deployment.yaml` | Deployment | Single-replica Flask/Gunicorn app |
| `base/service.yaml` | Service | ClusterIP, port 80 → 5000 |
| `base/ingress.yaml` | Ingress | Nginx, 4 GB body limit, cert-manager TLS |

### Sealed OpenAI secrets

The app reads `OPENAI_API_KEY` from a Kubernetes Secret. The overlays include
Bitnami SealedSecret manifests. To create or rotate the encrypted values for
your cluster:

```bash
# Staging: creates Secret openai-secret-staging in audiodeskription-staging
printf '%s' 'sk-...' \
  | kubeseal --raw \
      --name openai-secret-staging \
      --namespace audiodeskription-staging

# Release/prod: creates Secret openai-secret in audiodeskription
printf '%s' 'sk-...' \
  | kubeseal --raw \
      --name openai-secret \
      --namespace audiodeskription
```

Paste the resulting ciphertext as `spec.encryptedData.OPENAI_API_KEY` in:

- `k8s/overlays/staging/openai-sealedsecret.yaml`
- `k8s/overlays/release/openai-sealedsecret.yaml`

Keep the names and namespaces unchanged; SealedSecrets are namespace/name bound
unless you deliberately use a different sealing scope.

### Sealed CNPG bootstrap secrets

CNPG bootstrap credentials are managed as SealedSecrets in overlays:

- `k8s/overlays/release/cnpg-sealedsecret.yaml`
- `k8s/overlays/staging/cnpg-sealedsecret.yaml`

Generate fresh random passwords and ciphertexts with:

```bash
./k8s/scripts/generate-cnpg-sealed-secrets.sh release
./k8s/scripts/generate-cnpg-sealed-secrets.sh staging
```

The script uses:
`kubeseal --controller-name sealed-secrets --controller-namespace kube-system`
by default.

Paste the printed ciphertexts into the matching `encryptedData` keys.  
Do not commit plain Kubernetes `Secret` manifests with raw passwords.

### Hugging Face model hub token

The backend passes the optional `HF_TOKEN` environment variable to
`huggingface_hub` when downloading FaceMoE model weights. Staging and release
use separate strict-scope SealedSecrets, because each encrypted value is bound
to its Kubernetes Secret name and namespace:

- `k8s/overlays/staging/huggingface-sealedsecret.yaml`
- `k8s/overlays/release/huggingface-sealedsecret.yaml`

Keep replacement tokens out of Git in plaintext; reseal a rotated token for
each target name and namespace with the cluster's `kubeseal` certificate.

### Updating prompts or GPT config

Edit the relevant ConfigMap file and push to `main` — ArgoCD syncs within ≈3 minutes and rolls the pod.

```bash
# Example: update the AD rules
vim k8s/base/configmap-prompts.yaml
git commit -am "chore: update AD rules"
git push
```

---

## Environment Variables

| Variable | Default | Required | Description |
|---|---|---|---|
| `OPENAI_API_KEY` | *(empty)* | **Yes** | OpenAI API key for GPT scene-description calls. The app will reject `/api/run/gpt` if not set. Can also be supplied per-request in the JSON body as `api_key`. |
| `AD_JOBS_DIR` | `/app/jobs` | No | Directory where per-job temp files (uploaded video, extracted audio, frames) are written. **Mount a Docker volume here** to persist data across container restarts. |
| `MAX_UPLOAD_MB` | `2048` | No | Maximum video upload size in megabytes. Maps to Flask's `MAX_CONTENT_LENGTH`. Increase for very large video files. |
| `GUNICORN_WORKERS` | `1` | No | Number of gunicorn worker processes. **Keep at 1** — the pipeline stores large in-memory state (DataFrames, image lists) per job; multiple workers do not share this state. |
| `GUNICORN_THREADS` | `4` | No | Threads per worker. Increase to handle more concurrent SSE progress streams. |
| `GUNICORN_TIMEOUT` | `600` | No | Request timeout in seconds. Pipeline steps (Whisper transcription, GPT calls) can take several minutes. |
| `GPT_CONFIG_PATH` | `/app/config/gpt_config.yaml` | No | Path to the GPT preset YAML (see section below). |
| `GPT_PROMPTS_DIR` | *(unset)* | No | Directory containing the four prompt `.txt` files. When set, `/api/run/gpt` reads and assembles prompts automatically if none are supplied in the request body (see *GPT Prompt Files* section below). |
| `OIDC_ISSUER_URL` | *(unset)* | No | OpenID Connect issuer base URL (e.g. `https://id.example.com/realms/main`). Set together with client ID/secret to enable optional login. |
| `OIDC_CLIENT_ID` | *(unset)* | No | OIDC client ID for the web app. |
| `OIDC_CLIENT_SECRET` | *(unset)* | No | OIDC client secret for the web app. |
| `OIDC_SCOPES` | `openid profile email` | No | Space-separated scopes requested during login. |
| `OIDC_REDIRECT_URI` | *(auto from request)* | No | Override callback URL if your ingress/proxy requires a fixed external redirect URI. |
| `OIDC_SESSION_SECRET` | *(unset)* | No | Cookie/session signing secret used for authenticated browser sessions. Set in production. |
| `OIDC_COOKIE_SECURE` | `false` | No | Set to `true` when running behind HTTPS so session cookies are marked `Secure`. |
| `OIDC_ID_TOKEN_COOKIE_NAME` | `oidc_id_token` | No | Cookie name used to store the OIDC ID token (JWT). |
| `AD_DATABASE_URL` | *(unset)* | No | PostgreSQL DSN for relational metadata storage (users, user config, presets). Example: `postgresql://user:pass@host:5432/descraibe`. If unset, the app uses file-based fallback for user config/presets. |
| `HF_TOKEN` | *(unset)* | No | Optional Hugging Face access token used by `huggingface_hub` when downloading FaceMoE model weights. In Kubernetes, it is injected from a SealedSecret. |
| `AD_USER_CONFIG_DIR` | `${AD_JOBS_DIR}/users` | No | Directory for per-user config storage (`jobs`, `saved metadata`, and pipeline settings) for logged-in users. |
| `AD_PERSON_CPU_WORKERS` | `1` | No | Maximum number of person-analysis scene/frame/person tasks active in the shared thread pool. Tracking uses this to decode independent scenes concurrently; in the Kubernetes backend it is set to `8`. RF-DETR uses one shared, serialized inference lane, so scene readers and CPU-side tracking overlap batched GPU inference without loading duplicate models. |
| `AD_PERSON_RFDETR_BATCH_SIZE` | `8` | No | Number of sampled scene frames sent in one RF-DETR prediction call (maximum `16`). Each scene has a bounded one-batch prefetch queue. RetinaFace remains single-image because its current wrapper does not expose a batch API. |
| `AD_PERSON_MAX_PENDING` | `2 × AD_PERSON_CPU_WORKERS` | No | Additional person-analysis tasks allowed to wait in the bounded task queue across all jobs. |
| `AD_PERSON_MODEL_SLOTS` | `1` | No | Maximum number of model-heavy person stages allowed to hold their model set at once. Raise only after measuring GPU/host memory. |
| `AD_PERSON_STAGE_WORKERS` | `2` | No | Number of person-stage coordinators that can run at once. Coordinators submit bounded work to the task pool. |
| `AD_PERSON_STAGE_PENDING` | `4` | No | Additional person-stage coordinators allowed to queue. Further requests receive HTTP `429` until a slot opens. |

> [!IMPORTANT]
> `OPENAI_API_KEY` is the only **required** environment variable. The container will start without it, but calls to `/api/run/gpt` will return a `400` error until it is provided.

---

## GPT Config YAML

The app expects a YAML file that defines **presets** – named configurations for the GPT description step. The file path is set via the `GPT_CONFIG_PATH` env var (default: `/app/config/gpt_config.yaml`).

### File format

```yaml
presets:
  <preset-name>:
    model: gpt-6-luna          # OpenAI model name
    temperature: 1.0           # GPT-6 uses a fixed temperature of 1.0
    max_output_tokens: 1024    # Max tokens in the completion
    detail: high               # Image detail level: "low" | "high" | "auto"
```

All keys inside a preset are optional — missing values fall back to the defaults used by `/api/run/gpt`.

### Included presets (K8s ConfigMap default)

| Preset | Model | Temp | Max tokens | Detail |
|--------|-------|------|-----------|--------|
| `standard` | `gpt-6-luna` | 1.0 | 1024 | high |
| `fast` | `gpt-6.1-terra` | 1.0 | 1024 | low |
| `quality` | `gpt-6.1-sol` | 1.0 | 2048 | high |

### Local Docker usage

Mount your own preset file into the container:

```bash
docker run \
  -p 5000:5000 \
  -e OPENAI_API_KEY=sk-... \
  -e GPT_CONFIG_PATH=/app/config/gpt_config.yaml \
  -v /path/to/my/gpt_config.yaml:/app/config/gpt_config.yaml:ro \
  audiodeskription-webapp
```

### Kubernetes / ArgoCD

In K8s, the file is stored as the `gpt-config` ConfigMap and mounted read-only at `/app/config/`. To add or update presets, edit [`k8s/base/configmap-gpt.yaml`](k8s/base/configmap-gpt.yaml) and push — ArgoCD will sync the change and restart the pod automatically.

---

## Text-to-Speech

The default TTS model is `openai/tts-1-hd`. The **Vertonung (TTS)** tab in the configuration also lets users select `openai/tts-1`; the selection is saved with their settings and sent to the backend.

---

## GPT Prompt Files

The notebook (step **05a**) loads the GPT prompts from **plain `.txt` files** rather than hard-coding them. The webapp's `/api/run/gpt` endpoint accepts the same content as request-body strings. Understanding the file structure helps you author prompts that match the notebook's behaviour.

### Prompt files

| File | Required | Role |
|------|----------|------|
| `system_instruction.txt` | **Yes** | Model role & ground rules (e.g. *"You are a professional audio describer…"*). |
| `ad_rules.txt` | **Yes** | Domain-specific AD style rules (e.g. Naturdoku conventions, sentence length, forbidden phrases). |
| `user_instruction.txt` | **Yes** | Task description sent as the user message: what the model should produce, tone, output format. |
| `few_shots.txt` | No | Example input/output pairs that improve stylistic consistency. |
| `person_guidance.txt` | No | Backend-injected instructions for leading visible persons consistently; active by default and controlled by the GPT configuration toggle. |

### How they are assembled (notebook `_build_prompts_from_loaded_parts`)

The notebook concatenates the files into two final prompts:

```
SYSTEM_FINAL  =  system_instruction
              +  "\n\n# Audiodeskription – Regeln\n"  +  ad_rules
              +  "\n\n# Few-Shots / Beispiele\n"      +  few_shots   (only if provided)

USER_BASE     =  user_instruction
```

`SYSTEM_FINAL` becomes the OpenAI `system` message. `USER_BASE` is sent as the `user` message together with the slot image(s).

### Using prompt files with the webapp

Pass the assembled text directly in the POST body of `/api/run/gpt`:

```json
{
  "job_id": "<uuid>",
  "system_prompt": "<contents of SYSTEM_FINAL>",
  "user_prompt":   "<contents of USER_BASE>",
  "model": "gpt-6-luna",
  "temperature": 1.0,
  "max_tokens": 1024,
  "detail": "high"
}
```

> [!TIP]
> To replicate the notebook exactly, read your three text files locally and concatenate them with the separators shown above before sending the request. The frontend wizard's *"Prompts"* step does this for you.

### Auto-loading via `GPT_PROMPTS_DIR`

When the `GPT_PROMPTS_DIR` environment variable is set, the app reads the base prompt files from
that directory at request time and assembles `SYSTEM_FINAL` / `USER_BASE` automatically.
Explicit `system_prompt` / `user_prompt` fields in the request body always take precedence.
The backend loads `person_guidance.txt` separately and appends it when **Personenführung** is enabled, including when custom prompts are supplied. If this file is missing, the built-in guidance is used.
Previously saved notebook-style user instructions are normalized in local and remote settings; custom text after `BESCHREIBUNG:` is retained. Slot details and context are added by the webapp and should not be embedded as notebook placeholders in the user instruction.

#### Local Docker usage

```bash
mkdir -p my_prompts
# put your .txt files in my_prompts/
docker run \
  -p 5000:5000 \
  -e OPENAI_API_KEY=sk-... \
  -e GPT_PROMPTS_DIR=/app/config/prompts \
  -v $(pwd)/my_prompts:/app/config/prompts:ro \
  audiodeskription-webapp
```

#### Kubernetes / ArgoCD

The prompts are stored in [`k8s/base/configmap-prompts.yaml`](k8s/base/configmap-prompts.yaml) and
mounted read-only at `/app/config/prompts/`. Edit the file and push — ArgoCD will sync and
restart the pod. The `GPT_PROMPTS_DIR=/app/config/prompts` env var is already set in
[`k8s/base/deployment.yaml`](k8s/base/deployment.yaml).

---

## Person Analysis

The Person Analysis stages (Tracking, Personenzuordnung, Attribute) automatically detects and tracks persons in video frames using computer vision:

### Features

- **Face Detection**: Uses RetinaFace and face-quality checks to identify usable face observations
- **Person Names**: Names can be edited manually; OCR is not part of the current person pipeline
- **Visual Attributes**: Extracts twelve attributes from selected person crops with the first model configured in `GPT_CONFIG_PATH`
- **Person Tracking**: Uses RF-DETR and ByteTrack; FaceMoE and clustering assign tracks to persons
- **Prompt Integration**: Person guidance is enabled by default in the GPT settings and can be disabled there. When enabled, the backend includes slot-matched person names and functions and adds dedicated person-guidance instructions, even with custom AD prompts. Extracted visual attributes are not included in this context.

### Models, Sources and Licenses

| Model / implementation | Source | License |
| --- | --- | --- |
| RF-DETR Nano | [Roboflow RF-DETR](https://github.com/roboflow/rf-detr) | Apache-2.0 |
| ByteTrack via Roboflow Trackers | [Roboflow Trackers](https://github.com/roboflow/trackers) | Apache-2.0 (implementation) |
| RetinaFace MobileNetV2 via UniFace | [UniFace](https://github.com/yakhyo/uniface), [RetinaFace implementation](https://github.com/yakhyo/retinaface-pytorch) | MIT according to the [UniFace license overview](https://yakhyo.github.io/uniface/license-attribution/#model-credits) |
| FaceMoE | [Source code](https://github.com/Kartik-3004/FaceMoE), [model weights](https://huggingface.co/kartiknarayan/FaceMoE) | MIT (code); Apache-2.0 for weights according to the model card |
| Person attribute model | First preset in `GPT_CONFIG_PATH` via the OpenAI-compatible API | Depends on the configured model/provider |

The vendored FaceMoE code retains its [MIT license](backend/vendor/facemoe/LICENSE) and [upstream commit](backend/vendor/facemoe/UPSTREAM_COMMIT.txt). Model weights are downloaded separately and are not included in this repository. This overview does not replace the upstream license texts or applicable redistribution requirements.

### How It Works

1. After scene images are extracted, RF-DETR and ByteTrack process video frames at a default stride of `max(1, round(fps * 0.233))`. Tracking scenes run as independent bounded tasks; each scene keeps its own sequential ByteTrack state.
2. Tracking reuses the full-video shot boundaries saved by the image extraction step and restarts tracks at each cut. Run image extraction first. Changed boundaries invalidate tracking, identities and attributes; unchanged boundaries preserve them.
3. RetinaFace runs on every second sampled frame; face metadata and person crops are saved. Tracking also keeps up to five lossless face crops per track for identity analysis.
4. Optional review supports face/track exclusions and logical track splits.
5. Identity analysis aligns saved face crops and creates embeddings in RAM without decoding the source video again. Track-pair cosine distances drive a deterministic global clustering pass. Up to five normalized reference vectors per track are retained in compact float16 form so person similarities can be recalculated during review. If a split or exclusion needs a fallback image absent from tracking crops, only those missing samples are decoded.
6. The configured OpenAI vision model extracts attributes from up to five selected existing crops per person. Requests use `OPENAI_API_KEY` and, when set, `OPENAI_BASE_URL`; attributes can be edited manually.
7. Current data is stored under `person_analysis/` in the job directory, without run history. Earlier changes invalidate dependent results.
8. When person guidance is enabled, GPT prompts receive names and configured functions for people whose appearances overlap the current slot, together with first-visible-appearance markers. The prompt asks the model to describe visible people and their relevant actions without inventing names or relationships. Extracted visual attributes are not included in this person context.

While person analysis runs, the progress modal reports active parallel tasks and throughput when the stage provides those counters. Tracking also reports sampled server CPU and GPU utilization, queued batches and frames, and RF-DETR batch size. CPU utilization is sampled from Linux `/proc/stat`; GPU utilization is sampled once per second through PyTorch when the driver exposes it. RF-DETR lane idle time is a host-side proxy for gaps between inference calls, not a GPU measurement. The modal can be hidden while work continues and closes after completion.

Staging uses a CPU request of `8` cores and limit of `16`, with `AD_PERSON_CPU_WORKERS=16` and `AD_PERSON_RFDETR_BATCH_SIZE=16` for a throughput trial on the 3g.40gb MIG. Production remains at eight workers and batch size `8`. Compare tracking frames per second, average RF-DETR batch size, detector-lane idle time, queued frames, and GPU utilization on the same video before changing production. Each active scene has a bounded queue sized to one batch; staging has at most 256 queue slots across 16 active scenes, and full queues apply backpressure to their reader threads. Worker-held batches and RGB copies are also bounded by the 16 concurrent workers.

Person results are stored in `person_analysis/`. The job's in-memory person overview is rebuilt from these files when loaded.

The existing settings dialog now includes **Personen**: tracking interval (default `0.233` seconds), clustering similarity threshold (default `0.214`; higher is stricter), and maximum attribute images per person (`1–5`, default `5`). Changes apply on the next execution of the respective stage; the dialog also shows the settings used for the current results.

### Person Context for GPT

Person guidance is active by default and can be disabled in the **Prompts & GPT** configuration tab. When enabled, the backend appends the dedicated instructions even if a user supplies custom prompts. It sends names and configured functions for people whose actual appearance intervals overlap the AD slot; older data without intervals uses the first-to-last appearance bounds. Instructions ask GPT to describe visible people and relevant actions, use known names consistently, and avoid invented names, relationships, or technical person IDs. Extracted visual attributes are not included.

### API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/jobs/{job_id}/person-analysis/tracking` | Run tracking and face detection |
| POST | `/api/jobs/{job_id}/person-analysis/identities` | Run identity clustering |
| POST | `/api/jobs/{job_id}/person-analysis/attributes` | Run attribute extraction |
| GET | `/api/jobs/{job_id}/persons` | Get detected persons list |

### PostgreSQL Schema

The existing `job_persons` table remains in the database schema (migration `0013_job_persons.sql`). The current person pipeline uses job files (`tracks.json`, `persons.json`, `attributes.json` and observation/crop files) as its source of truth.

```sql
CREATE TABLE job_persons (
    id              BIGSERIAL PRIMARY KEY,
    job_id          TEXT NOT NULL REFERENCES jobs(id) ON DELETE CASCADE,
    person_id       INTEGER NOT NULL,
    name            TEXT,
    attributes      JSONB,
    first_seen_ts   DOUBLE PRECISION,
    last_seen_ts    DOUBLE PRECISION,
    description     TEXT,
    appearances     JSONB,
    created_at      TIMESTAMPTZ DEFAULT now()
);
```

---

## Development (without Docker)

### Prerequisites
- Python ≥ 3.11
- [`uv`](https://docs.astral.sh/uv/) (`pip install uv` or `curl -Lsf https://astral.sh/uv/install.sh | sh`)
- `ffmpeg` on `$PATH` (required by moviepy / scenedetect)

### Install & Run

```bash
cd webapp
uv sync                          # installs all deps from uv.lock

export OPENAI_API_KEY=sk-...
uv run python -m backend.app     # or: flask --app backend.app run --debug
```

The dev server starts on [http://localhost:5000](http://localhost:5000).
For local reloads, the backend uses a short graceful-shutdown timeout so open
SSE connections do not block code updates for long. Override it if needed:

```bash
UVICORN_GRACEFUL_TIMEOUT=5 uv run python -m backend.app
```

---

## Job Data & Persistence

Each uploaded video creates a **job directory** under `$AD_JOBS_DIR/<uuid>/` containing:

```
<uuid>/
├── <original-filename>.mp4   # uploaded video
├── audio.wav                 # extracted 16 kHz mono audio
├── frames/                   # scene mid-frames (JPEGs)
├── gapfill/                  # extra frames extracted for AD slots
├── person_analysis/          # current tracks, faces, crops, persons and attributes
└── output/
    ├── ad_broadcast.srt
    ├── ad_broadcast.json
    ├── ad_directors.srt
    └── ad_directors.json
```

> [!WARNING]
> Large job artifacts are stored in `$AD_JOBS_DIR`. Active runs are interrupted on restart; saved person data and corrections remain in the job directory.
> If `AD_DATABASE_URL` is configured, user config and presets are persisted in PostgreSQL; otherwise they are file-based under `AD_USER_CONFIG_DIR`.

### Relational Metadata (PostgreSQL)

With `AD_DATABASE_URL` set, the backend uses PostgreSQL for:
- user config (`/api/user/config`)
- user-managed AD presets (`/api/user/presets`)

Run migrations before rollout:

```bash
AD_DATABASE_URL=postgresql://... uv run python -m backend.db.migrate
```

Kubernetes CNPG resources are included in `k8s/base/`:
- `cnpg-cluster.yaml`
- `cnpg-pooler.yaml`

CNPG bootstrap credentials are provided via SealedSecrets in overlays:
- `k8s/overlays/release/cnpg-sealedsecret.yaml`
- `k8s/overlays/staging/cnpg-sealedsecret.yaml`

---

## GPU Support

The image is GPU-first. It is based on the official PyTorch runtime image with
CUDA 13.2 and cuDNN 9 preinstalled, so the Docker build does not download the
large `torch`/CUDA Python wheels again. The Kubernetes GPU Operator must still
provide the node driver, device plugin, NVIDIA container runtime hooks and the
`nvidia` RuntimeClass selected by the backend pod.

Run locally with:

```bash
docker run --gpus all -p 5000:5000 -e OPENAI_API_KEY=sk-... audiodeskription-webapp
```

When changing the PyTorch version, keep the Docker base image tag aligned with
the `torch`/`torchaudio` versions in `uv.lock`.

---

## Running Tests

Backend unit and integration tests use [pytest](https://pytest.org/):

```bash
cd webapp
uv run pytest backend/tests/ -v           # Run all backend tests
uv run pytest backend/tests/test_person_stages.py -v  # Person analysis tests
uv run pytest backend/tests/test_attribute_pipeline.py -v   # Pipeline integration tests
```

Frontend unit and end-to-end UI tests use Node.js and [Playwright](https://playwright.dev/):

```bash
cd frontend
npm ci
npm test             # frontend unit tests
npm run test:e2e     # browser tests; starts the Vite frontend server
```

From the repository root, `npm run test:ci` runs the same Playwright browser suite in CI mode.
