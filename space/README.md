---
title: One Image, Everywhere
emoji: 📦
colorFrom: yellow
colorTo: gray
sdk: docker
app_port: 7860
pinned: false
short_description: Template for Hugging Face Containers (cr.hf.co)
---

# One image, everywhere

A template for [Hugging Face Containers](https://huggingface.co/docs/hub/containers). It's one small image that
reports where it is running. Push it to `cr.hf.co`, then run the same image on your laptop, as an HF Job, in a
Space or on Kubernetes, and watch the page change.

This repo is itself a Docker Space: Hugging Face builds this Dockerfile and runs it for you. That is the
difference in one sentence. **A Space runs one app on Hugging Face. A container repo stores images that you
run anywhere.**

## Try it in one line

```bash
docker run --rm -p 7860:7860 cr.hf.co/prpatel/one-image-everywhere:v1     # open http://localhost:7860
```

The image is public, so no login is needed. To make your own, start at step 1.

## 1. Get the template

```bash
hf download prpatel/one-image-everywhere --repo-type space --local-dir my-app
cd my-app
```

## 2. Set up (once)

1. Turn on Container Repos in your [account settings](https://huggingface.co/settings) (or your org's).
2. Install the CLI extension and log in. You need Docker running, with the containerd image store.

```bash
hf extensions install hf-containers
hf auth login
```

## 3. Create the repo, then build and push

Replace `you` with your username or org, here and in the `Dockerfile` (`APP_IMAGE`).

```bash
hf containers create you/my-app            # add --private for a private repo
hf containers build -t cr.hf.co/you/my-app:v1 --platform linux/amd64,linux/arm64 .
```

Build for both platforms. HF Jobs and Spaces run on x86_64, so an image built only for Apple Silicon fails there
with `exec format error`.

## 4. Run it anywhere

**Your laptop**

```bash
docker run --rm -p 7860:7860 cr.hf.co/you/my-app:v1     # open http://localhost:7860
hf containers run --rm cr.hf.co/you/my-app:v1 python app.py --once
```

**An HF Job** (Hugging Face hardware, billed while it runs)

```bash
hf jobs run -e RUNNING_ON="HF Jobs" cr.hf.co/you/my-app:v1 python app.py --once
```

**A Space.** To run your pushed image instead of building from source, replace this Space's Dockerfile with the
line below. The image must be **public**, because a Space build can't pull a private `cr.hf.co` image.

```dockerfile
FROM cr.hf.co/you/my-app:v1
```

**Kubernetes.** Public images need no secret. For a private one, create a `docker-registry` secret for
`cr.hf.co` and reference it in `imagePullSecrets`.

## 5. Push v2 and see what uploads

Change `APP_VERSION=v1` to `v2` in the `Dockerfile`, then:

```bash
hf containers build -t cr.hf.co/you/my-app:v2 --platform linux/amd64,linux/arm64 .
```

The layers are stored on Xet, so only the chunks that changed upload. Every other layer is already on the Hub.

## Files

| File | What it does |
|---|---|
| `app.py` | Standard library only. Serves a page on :7860, or prints and exits with `--once` |
| `Dockerfile` | `python:3.12-slim`, runs as uid 1000 like a Space does, and keeps the version line last |
