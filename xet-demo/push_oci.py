"""Push an OCI layout with hf-containers' own helper, skipping the Docker image-store check
(the layout path never touches Docker's store)."""
import sys, time
from pathlib import Path
from hf_container.cli import hf_token
from hf_container.helper import LAYOUT, Helper, Layout
from hf_container.reference import ImageRef
layout_dir, image = sys.argv[1], sys.argv[2]
ref = ImageRef.parse(image)
t = time.time()
res = Helper(None).run(["push", str(ref), "--from", f"oci:{LAYOUT}"], hf_token(None), Layout(Path(layout_dir), writable=False))
print(res, f"\n{time.time()-t:.1f}s")
