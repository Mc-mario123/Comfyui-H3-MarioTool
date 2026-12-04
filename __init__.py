from .nodes.intrinsic_albedo import H3IntrinsicAlbedo

# Keep registered IDs stable for existing workflows.
NODE_CLASS_MAPPINGS = {"H3IntrinsicAlbedo": H3IntrinsicAlbedo}
NODE_DISPLAY_NAME_MAPPINGS = {"H3IntrinsicAlbedo": "H3 Intrinsic Albedo (Shadow Removal)"}
__all__ = ["NODE_CLASS_MAPPINGS", "NODE_DISPLAY_NAME_MAPPINGS"]
