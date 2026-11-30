# 资产规范

- 正式美术、音频和特效资源放在 `game/assets/`。随实体维护的规格占位资源放在对应实体的 `placeholder/` 子目录。可复用的通用资源放在 `game/shared/`。
- 目录和文件使用 `snake_case`。文件名体现用途和对应对象，例如 `tex_unit_portrait.png`、`sfx_menu_confirm.ogg`。贴图可用 `_d`、`_n` 等后缀标记用途。
- 资源按用途分组，可使用 `textures/`、`models/`、`materials/`、`audio/` 或 `vfx/` 等子目录。工程自有资源提交原件和适用的导入设置。Godot 的 `.godot/` 保持在本机。
- 像素风 2D 资源可使用最近邻过滤（nearest），以符合项目的视觉约定。实体占位资源应提供与正式资源一致的尺寸、朝向和动画约定，供美术制作、关卡编辑和测试使用。

[42 more lines in file. Use offset=7 to continue.]
