# One image, everywhere: Hugging Face Containers

Hugging Face is now a container registry. Your Docker images live at `cr.hf.co`, next to your models, datasets
and Spaces, and are stored on Xet, the same chunk-level storage behind model repos.

This repo has the template and the measurements behind every number below. Everything here was run for real on
2026-12-09 with `hf` 2.5.0 and `hf-containers` 1.2.0.

**Try it in one line.** The image is public, so no login is needed:

```bash
docker run --rm -p 7860:7860 cr.hf.co/prpatel/one-image-everywhere:v1     # open http://localhost:7860
```

The page tells you where it's running. Run the same image as an HF Job or a Space and the page changes, while the
image stays the same.

| | |
|---|---|
| Template (Space, clone it) | [huggingface.co/spaces/prpatel/one-image-everywhere](https://huggingface.co/spaces/prpatel/one-image-everywhere) |
| Image (public container repo) | [huggingface.co/containers/prpatel/one-image-everywhere](https://huggingface.co/containers/prpatel/one-image-everywhere) |
| Docs | [huggingface.co/docs/hub/containers](https://huggingface.co/docs/hub/containers) |

## What Containers are, and what they aren't

A **container repo** is a Hub repo type that stores Docker/OCI images (and Helm charts). You push to it and pull
from it like any registry: `docker push`, `docker pull` and Kubernetes all work. It **doesn't run** anything. You
run the image wherever you want.

That's the difference from Spaces:

| | Spaces | Containers |
|---|---|---|
| What it does | **runs** your app | **stores** your image |
| Where it runs | on Hugging Face | anywhere: laptop, HF Jobs, a Space, Kubernetes, another cloud |
| What you give it | a git repo (Gradio app or a Dockerfile) | a finished image |
| Per repo | one app | many tags, multi-arch |
| Built by | the Hub, on every commit | you |
| You pay for | hardware time | storage |

They work well together. The template Space in this repo builds and runs the same Dockerfile you push to
`cr.hf.co`.

## Make your own

The template is a Docker Space: a tiny standard-library Python app and a 15-line Dockerfile.

```bash
# get the template from Hugging Face (or use ./space in this repo)
hf download prpatel/one-image-everywhere --repo-type space --local-dir my-app && cd my-app

# once: turn on Container Repos at https://huggingface.co/settings/account, then
hf extensions install hf-containers
hf auth login

# create the repo, then build and push in one step
hf containers create you/my-app            # add --private for a private repo
hf containers build -t cr.hf.co/you/my-app:v1 --platform linux/amd64,linux/arm64 .
```

Replace `you` with your username or org, including `APP_IMAGE` in the Dockerfile.

## Run it anywhere: what actually works

I tested HF Jobs and Spaces with a private image and a public one. The laptop and Kubernetes rows come from the docs, apart from the anonymous public pull, which I checked:

| Where | Command | Private image | Public image |
|---|---|---|---|
| Your laptop | `docker run --rm -p 7860:7860 cr.hf.co/you/my-app:v1` | after `docker login cr.hf.co` (per the docs) | ✅ anonymous pull checked |
| HF Jobs | `hf jobs run -e RUNNING_ON="HF Jobs" cr.hf.co/you/my-app:v1 python app.py --once` | ✅ | ✅ |
| A Space | `FROM cr.hf.co/you/my-app:v1` in the Space's Dockerfile | ❌ `pull access denied … insufficient_scope` | ✅ |
| Kubernetes | a `docker-registry` pull secret for `cr.hf.co` | per the [docs](https://huggingface.co/docs/hub/containers) | per the docs |

The Job output, pulled from a private repo:

```
   Running on: HF Jobs
        Image: cr.hf.co/you/my-app
      Version: v1
 Architecture: x86_64
       Python: 3.12.16
```

Two things that cost me a failed run each:

- **Build multi-arch.** Jobs and Spaces run on x86_64. An image built on Apple Silicon is arm64 only, and the Job
  dies with `exec format error`. Pass `--platform linux/amd64,linux/arm64`.
- **A Space can only build `FROM` a public `cr.hf.co` image.** Jobs can pull private ones.

## Xet: you upload only what changed

`hf containers` pushes layers **uncompressed** and stores them on Xet, which splits files into chunks and uploads
only the chunks the Hub doesn't already have. `docker push` works on whole gzipped layers: change one file in a
layer, and the whole layer goes up again.

**Measured:** a 443 MB image with one big pip layer. v2 bumps a single package, pandas 2.2.2 → 2.2.3.

| Push | Uploaded |
|---|---|
| v2 with `hf containers` | **16.7 MB** (363 MB deduplicated by Xet, 90%) |
| v2 with `docker push` (estimated: the changed 400 MB layer, gzipped) | **117 MB** |

About **7× less**. Xet also helps on a first push. The template image's very first push uploaded **379 kB of
86.8 MB**, because Xet already had the `python:3.12-slim` chunks from other images.

**The catch: the build has to be reproducible.** pip stamps build times into files (tar mtimes, `.pyc` headers),
which changes bytes all over the layer. With an ordinary build, the same v2 uploaded **140 MB**. To get the
16.7 MB:

```bash
docker buildx build --build-arg SOURCE_DATE_EPOCH=1700000000 \
  --output type=oci,dest=oci-v2,tar=false,compression=uncompressed,rewrite-timestamp=true .
# and in the Dockerfile: pip install --no-compile ...
```

The full measurement, with the Dockerfile and commands, is in [`xet-demo/`](xet-demo/).

**Storage is a trade-off.** Uncompressed layers take more space than gzipped ones. The docs' example: 12 vLLM
releases take 110 GB with `docker push` and 250 GB with `hf containers`. Repeated pushes of similar images are
where Xet wins.

## Gotchas

- **Enable Container Repos first** in your account or org settings. Until then, `create` fails with
  `403 Container publishing is not enabled`.
- **`hf containers build` / `push` need Docker's containerd image store.** Docker Desktop: Settings → General →
  "Use containerd for pulling and storing images". Without it you get `Docker is not using the containerd image
  store`, even for `push --from oci:<dir>`. [`xet-demo/push_oci.py`](xet-demo/push_oci.py) is the workaround I
  used. It calls the extension's own push code with an OCI layout.
- **The repo must exist before you push**, or the push fails with `NAME_UNKNOWN`.
- **Digests differ from `docker push`**, because the layers are uncompressed. If you need matching digests, use
  `hf containers push --preserve-digests` (no dedup).

## What's in this repo

| Path | What |
|---|---|
| [`space/`](space/) | The template: `app.py` (standard library only), `Dockerfile`, Space `README.md`. Published as [prpatel/one-image-everywhere](https://huggingface.co/spaces/prpatel/one-image-everywhere) |
| [`xet-demo/`](xet-demo/) | The Xet measurement: Dockerfile, reproducible-build commands, `push_oci.py` |

## License

MIT. See [LICENSE](LICENSE).
