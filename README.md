# H3-MarioTool

统一维护 H3 / ComfyUI 自定义节点。当前版本：0.1.0。

## 安装

```bash
cd ComfyUI/custom_nodes
git clone https://github.com/Mc-mario123/H3-MarioTool.git
cd H3-MarioTool
python -m pip install -r requirements.txt
```

使用 ComfyUI 对应的 Python 环境安装依赖，然后重启 ComfyUI。旧 H3CustomNodes 或 H3IntrinsicAlbedo 目录请先备份并移出 custom_nodes，避免重复注册。

## 节点

- H3 Intrinsic Albedo (Shadow Removal)，注册 ID：`H3IntrinsicAlbedo`，用于 RGB → Albedo → Canny 预处理。
- 首次运行可能下载 Intrinsic 权重。请核对上游代码与模型许可，商业使用需取得适用授权。
- 逐帧本征分解可能残留硬阴影或产生闪烁，尚未在实际 H3 推理环境验证。

## 更新

```bash
cd ComfyUI/custom_nodes/H3-MarioTool
git pull
```

新增功能放在 nodes/，根 __init__.py 统一注册，保留旧节点 ID 与接口。原有 Albedo 工作流无需修改节点名称。其他会话的节点尚未迁入。
