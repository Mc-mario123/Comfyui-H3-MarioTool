"""Explicit dependency and model preflight; use the actual ComfyUI interpreter."""
import argparse
import importlib
import sys
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--trust-efficientnet", action="store_true",
                        help="Explicitly trust and execute Torch Hub code from rwightman/gen-efficientnet-pytorch.")
    parser.add_argument("--check-only", action="store_true", help="Check imports/cache without loading models.")
    parser.add_argument("--device", choices=["cpu", "cuda", "auto"], default="cpu")
    parser.add_argument("--smoke-test", action="store_true", help="Run a synthetic single-image Albedo inference.")
    args = parser.parse_args()
    if args.check_only and (args.trust_efficientnet or args.smoke_test):
        parser.error("--check-only cannot be combined with --trust-efficientnet or --smoke-test")
    print("Python:", sys.executable, flush=True)
    print("Version:", sys.version, flush=True)
    for name in ("torch", "numpy", "intrinsic.pipeline", "altered_midas", "chrislib"):
        try:
            module = importlib.import_module(name)
            print(name, "OK", getattr(module, "__file__", ""), flush=True)
        except ImportError as exc:
            print("Import failed:", exc, file=sys.stderr)
            print("Install requirements.txt with this Python interpreter.", file=sys.stderr)
            return 1
    import torch
    from intrinsic.pipeline import load_models, run_pipeline
    hub = Path(torch.hub.get_dir())
    print("Torch:", torch.__version__, "CUDA:", torch.cuda.is_available(), flush=True)
    print("Torch Hub cache:", hub, flush=True)
    print("TORCH_HOME or ComfyUI runtime settings may affect this path.", flush=True)
    for i in range(5):
        path = hub / "checkpoints" / f"stage_{i}.pt"
        print(path.name, "cached" if path.is_file() else "not cached", flush=True)
    if args.check_only:
        return 0
    if args.trust_efficientnet:
        print("Explicit trust: rwightman/gen-efficientnet-pytorch", flush=True)
        torch.hub.list("rwightman/gen-efficientnet-pytorch", trust_repo=True)
    device = args.device
    if device == "auto":
        device = "cuda" if torch.cuda.is_available() else "cpu"
    if device == "cuda" and not torch.cuda.is_available():
        parser.error("CUDA is unavailable in this interpreter.")
    print("Loading Intrinsic v2, stage 3 on", device, flush=True)
    models = load_models("v2", stage=3, device=device)
    print("Intrinsic Model Load OK", flush=True)
    if args.smoke_test:
        import numpy as np
        rgb = np.linspace(0.1, 0.9, 384 * 384 * 3, dtype=np.float32).reshape(384, 384, 3)
        with torch.no_grad():
            out = np.asarray(run_pipeline(models, rgb, stage=3, resize_conf=384, device=device)["hr_alb"])
        if out.shape != rgb.shape or not np.isfinite(out).all():
            raise RuntimeError(f"Invalid albedo output: {out.shape}")
        print("Intrinsic Single Frame Inference OK:", out.shape, flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
