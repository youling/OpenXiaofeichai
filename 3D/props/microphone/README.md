# 手持麦克风

网罩、环箍、直柄、下端盖和接缝环由脚本建模。网格、颜色和网罩的法线纹理均由本项目生成。[可复用 GLB](microphone.glb) · [Blender 创建脚本](build.py)

在 Blender 5.3 下运行 `blender -b --factory-startup --python-exit-code 1 -P build.py -- output`，会在指定目录写入可编辑工程和 GLB。选择一个新的输出目录即可保留已有版本。

模型原点设在直柄握位，Blender 局部 +Z 指向网罩。直柄半径为 0.020 BU，有效直段沿 Z 为 −0.088 至 +0.058 BU。在角色上安装时，先核对两侧指垫到直段的间隙与夹角，再核对整支网罩、环箍和手腕的相交。[整身持麦检验数据](../../20261202/adult-paw-contact.json)
