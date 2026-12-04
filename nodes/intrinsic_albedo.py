import logging
import sys
from pathlib import Path

import numpy as np
import torch
import torch.nn.functional as F

class H3IntrinsicAlbedo:
    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {"images": ("IMAGE",), "max_side": ("INT", {"default": 768, "min": 384, "max": 2048, "step": 32}), "device": (["auto", "cpu", "cuda"],)}}

    RETURN_TYPES = ("IMAGE",)
    RETURN_NAMES = ("albedo",)
    FUNCTION = "decompose"
    CATEGORY = "H3/Preprocessing"

    def decompose(self, images, max_side, device):
        try:
            from intrinsic.pipeline import load_models, run_pipeline
        except ImportError as exc:
            raise RuntimeError(
                f"Intrinsic import failed: {exc}. Python: {sys.executable}. "
                "Install requirements.txt using this interpreter; see README."
            ) from exc
        import comfy.model_management as mm
        from comfy.utils import ProgressBar
        if device == "auto":
            device = "cuda" if torch.cuda.is_available() else "cpu"
        if device == "cuda" and not torch.cuda.is_available():
            raise RuntimeError("CUDA unavailable; select cpu or auto.")
        if device == "cuda":
            mm.unload_all_models()
            mm.soft_empty_cache()
        n, h, w, _ = images.shape
        if not n:
            raise ValueError("Intrinsic received an empty image batch.")
        outputs = []
        models = None
        progress = ProgressBar(n)
        try:
            script = Path(__file__).resolve().parents[1] / "scripts" / "prepare_intrinsic.py"
            logging.info("[H3-MarioTool] Intrinsic: device=%s, frames=%d, hub=%s", device, n, torch.hub.get_dir())
            try:
                models = load_models("v2", stage=3, device=device)
            except EOFError as exc:
                raise RuntimeError(
                    "Torch Hub requested interactive input. Review the required repository, then run "
                    f'"{sys.executable}" "{script}" --trust-efficientnet '
                    "in a terminal before retrying. No global security checks were disabled."
                ) from exc
            except Exception as exc:
                raise RuntimeError(
                    f"Intrinsic model initialization failed ({type(exc).__name__}: {exc}). "
                    f'Run "{sys.executable}" "{script}" --check-only for diagnostics. '
                    f"Torch Hub cache: {torch.hub.get_dir()}"
                ) from exc
            with torch.no_grad():
                for frame in images:
                    mm.throw_exception_if_processing_interrupted()
                    rgb = frame[..., :3].detach().cpu().float().numpy()
                    result = run_pipeline(models, rgb, stage=3, resize_conf=int(min(max_side, max(h,w))), device=device)
                    if "hr_alb" not in result:
                        raise RuntimeError("Intrinsic pipeline did not return hr_alb; check upstream package version.")
                    albedo = np.asarray(result["hr_alb"], dtype=np.float32)
                    albedo = np.nan_to_num(albedo, nan=0.0, posinf=1.0, neginf=0.0)
                    # The upstream result is linear reflectance; display gamma for RGB Canny.
                    albedo = np.clip(albedo, 0, 1) ** (1 / 2.2)
                    t = torch.from_numpy(np.ascontiguousarray(albedo)).permute(2,0,1).unsqueeze(0)
                    t = F.interpolate(t, size=(h,w), mode="bilinear", align_corners=False)
                    outputs.append(t.squeeze(0).permute(1,2,0).contiguous())
                    progress.update(1)
            return (torch.stack(outputs),)
        finally:
            if models is not None:
                del models
            if device == "cuda":
                mm.soft_empty_cache()
