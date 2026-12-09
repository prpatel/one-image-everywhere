# Xet dedup measurement (not part of the template)

A throwaway image for measuring Xet deduplication: one ~400 MB pip layer, and v2 bumps pandas 2.2.2 → 2.2.3.
Measured on 2026-12-09 (`hf` 2.5.0, `hf-containers` 1.2.0):

| Push | Layers | Uploaded |
|---|---|---|
| r1 (pandas 2.2.2) | 443 MB | 98.4 MB (Xet already had 185 MB of it from other images) |
| r2 (pandas 2.2.3) | 443 MB | **16.7 MB** (363 MB deduplicated, 90%) |
| docker push of r2, estimated | the changed 400 MB layer | **117 MB** (`gzip -c` of that layer) |
| v2, ordinary build (no reproducible flags) | 526 MB | 140 MB |

```bash
hf containers create you/xet-demo --private              # replace `you` with your username or org
docker buildx create --name hfc --driver docker-container   # once: the default docker driver can't write an OCI layout
for v in r1:2.2.2 r2:2.2.3; do t=${v%%:*}; p=${v#*:}
  docker buildx build --builder hfc --build-arg PANDAS_VERSION=$p --build-arg SOURCE_DATE_EPOCH=1700000000 \
    --output type=oci,dest=oci-$t,tar=false,compression=uncompressed,rewrite-timestamp=true .
done
PY=~/.local/share/hf/extensions/hf-containers/venv/bin/python
$PY -I push_oci.py oci-r1 cr.hf.co/you/xet-demo:r1
$PY -I push_oci.py oci-r2 cr.hf.co/you/xet-demo:r2
```

`push_oci.py` calls the hf-containers helper directly, because `hf containers push --from oci:<dir>` still
refuses when Docker isn't using the containerd image store, even though the OCI-layout path never touches it.
With the containerd store enabled, plain `hf containers push --from oci:oci-r2 ...` should work.
