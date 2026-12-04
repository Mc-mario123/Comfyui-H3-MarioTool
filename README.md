# Comfyui-H3-MarioTool

统一维护 H3 / ComfyUI 自定义节点。版本 0.1.1。

## 安装 / 更新

在 ComfyUI 的 custom_nodes 目录执行：

```bash
git clone https://github.com/Mc-mario123/Comfyui-H3-MarioTool.git
```

已安装则在插件目录执行 git pull。旧 H3CustomNodes 或 H3IntrinsicAlbedo 请备份后移出 custom_nodes，避免重复注册。

**必须使用 ComfyUI 启动日志中 Python executable 对应的解释器**，不能仅凭 standalone-env 目录推断。以下 PowerShell 命令在 ComfyUI 主程序目录运行，以 Windows .venv 为例：

```powershell
$py = (Resolve-Path ".\.venv\Scripts\python.exe").Path
$plugin = (Resolve-Path ".\custom_nodes\Comfyui-H3-MarioTool").Path
& $py -m pip install -r "$plugin\requirements.txt"
```

若没有 pip，可用 uv pip install --python $py -r "$plugin\requirements.txt"（需要 uv）。已成功导入依赖者无需重复安装。不要强制升级或降级 PyTorch/CUDA；遇到解析冲突先停止并检查安装日志。

## Intrinsic 模型预检

```powershell
& $py -u "$plugin\scripts\prepare_intrinsic.py" --check-only
```

确认信任 [EfficientNet 仓库](https://github.com/rwightman/gen-efficientnet-pytorch) 后，显式执行：

```powershell
& $py -u "$plugin\scripts\prepare_intrinsic.py" --trust-efficientnet --device cpu --smoke-test
```

该命令会授权并执行指定第三方 Torch Hub 仓库的 Python 代码，加载 Intrinsic 权重并运行单帧测试。可将 cpu 改成 cuda（建议先关闭正在推理的 ComfyUI）。成功标志：Intrinsic Model Load OK 和 Intrinsic Single Frame Inference OK。

模型缓存沿用 torch.hub.get_dir()，脚本打印实际路径及缓存状态，不修改全局设置。上游 v2 加载器可能下载全部五个 stage 权重，即便本节点只使用 stage 3。首次运行需联网。若已经信任仓库，可以省略 --trust-efficientnet。运行环境必须与 ComfyUI 的缓存配置一致。

## 节点

- H3 Intrinsic Albedo (Shadow Removal)，注册 ID H3IntrinsicAlbedo；输入 images / max_side / device 不变，原工作流兼容。
- 用于 RGB → Albedo → Canny。逐帧分解可能保留硬阴影或出现闪烁。
- 上游代码与模型的许可需分别核对，商业使用需获得适用授权。
- 上游依赖仍使用 main.zip，未锁定版本，后续需在实测后固定兼容版本。
- 新版尚未在实际 Windows / H3 GPU 环境验证。

## 维护

新增节点放在 nodes/，根 __init__.py 统一注册。保留已有节点 ID 与接口。其他会话的节点尚未迁入。不要提交本地模型权重、素材或个人配置。
