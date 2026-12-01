# Three.js 如何承载小肥柴的浏览器角色

截至 2026 年 12 月 2 日，Three.js 的 npm `latest` 为 0.187.0，对应 2026 年 10 月 30 日发布的 r187。本轮将它用于读取 GLB、播放骨骼和表情动画、切换机位、逐帧审片以及比较浏览器渲染后端。Blender 工程保留造型、网格拓扑、骨架、权重和形态键，GLB 作为发布给运行时的资产。这个分工允许用同一份字节分别检验角色资产和浏览器表现。[Three.js r187 发行记录](https://github.com/mrdoob/three.js/releases/tag/r187) · [npm 包](https://registry.npmjs.org/three/0.187.0) · [glTF 2.0 规范](https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html) · [Blender glTF 导出文档](https://docs.blender.org/manual/en/5.1/addons/import_export/scene_gltf2.html)

## 公开案例与可迁移做法

| 案例 | 可核对的做法 | 对小肥柴的启发 |
| --- | --- | --- |
| Tashi Temple，2026 年 12 月 1 日 | 开发者报告两个有因果关系的交互。手接触转经轮后文字才动，灯笼从手中升起并保持在画面内。 | 设计一次挥手或招呼时，让动作结果跟随身体接触或动作时点，并确认手机视野仍能读到动作。此帖说明体验目标，未提供手部约束实现或性能基准。[作者帖](https://discourse.threejs.org/t/tashi-temple-a-three-js-mountain-temple-you-can-explore/98180) |
| Pixel Peaks，2026 年 11 月 30 日 | 作者提供单 HTML 源码、角色选择和缩小绘制缓冲区后最近邻放大的做法，并记录移动视口细线闪烁与分辨率调整。作者报告页面约 749 KB。 | 单 HTML 是可选发布形式。小肥柴当前采用本地脚本与内置 GLB，原始 GLB 约 12.5 MB。像素化会改变眼口和肩缘的读法，审片页保留完整轮廓，游戏场景再按设备试验绘制像素预算。[作者帖](https://discourse.threejs.org/t/pixel-peaks-a-16-bit-ski-resort-in-three-js-one-749-kb-file/98070) · [公开源码](https://github.com/kyuson-web/cundi/blob/main/pages/pixel-peaks.html) |
| SaaSCity，2026 年 12 月 1 日 | 作者报告约 2,000 个地块使用静态合批、BVH 加速拾取，并准备 Canvas 2D 降级。帖子标题的 60 fps 是作者报告。 | 静态建筑、路标和重复道具适合按空间与材质组织。角色有逐实例骨骼、表情和状态，须另测。当前三维查看器有 WebGL 2 路径，Canvas 2D 降级是独立产品功能。[作者帖](https://discourse.threejs.org/t/saascity-interactive-60fps-isometric-3d-startup-city-2-000-buildings-static-batching-three-mesh-bvh/98170) · [three-mesh-bvh](https://github.com/gkjohnson/three-mesh-bvh) |
| Bruno Simon 的 folio-2025 | 可读源码把玩家控制与物理层拆开，物理层使用 Rapier 的 World、事件队列和碰撞分组，并导入 `three/webgpu`。这是交互式驾驶案例。 | 借鉴输入、模拟、反馈和渲染分工。小肥柴浏览器里目前只有预设动作播放器，未来有角色移动再按关卡要求加入物理。车辆操控模块只用于参考其组织方式。[项目源码](https://github.com/brunosimon/folio-2025) · [Player.js](https://github.com/brunosimon/folio-2025/blob/main/sources/Game/Player.js) · [Physics.js](https://github.com/brunosimon/folio-2025/blob/main/sources/Game/Physics/Physics.js) |

案例采用文中所列的开发者帖子与公开源码。各项目的帧率和内存数据来自各自的测试条件。

## 资产制作与游戏运行

**先在资产端解决袖根、腹侧和蒙皮。** Three.js 可以构造和修改几何并求值蒙皮，它提供程序化控制与显示层。本轮要求的腹侧补面、清理残手、肩根嵌合、布线、左右权重隔离及动作中穿插检查，仍由 Blender 工程和独立几何测量承担。这个边界有直接证据。旧版在对应抬臂姿势下出现连接腹部的扇形拉膜，候选在峰值的肘、腕投影分别出现 0.203、0.327 BU 空隙，躯干顶点无臂骨权重。五个采样帧中，交面质心都位于各自肩关节 0.20 BU 内。峰值可见肩根嵌合轮廓，屈肘内侧略有折面。浏览器后端切换只改变渲染路径，修改这些几何表现应回到资产端。[Blender 回读与几何测量摘要](arm-runtime-check.json)

**只在实际需要时叠加动作。** `GLTFLoader` 读取场景与动画片段，`AnimationMixer` 以角色根为作用域，`AnimationAction` 负责循环、权重、淡入淡出和一次动作。主查看器实测的是逐个选择两段原始片段。游戏化可先以待机为基础状态、招手为一次动作、表情作为拆分后的独立通道。对于交叉淡化，要明确定义中途打断、回到待机和归零时机。若用增量动作，应先按明确参考帧生成相对变化，再把增量片段限制到经审查的目标轨道。当前两个导出片段各有 64 条轨道，直接叠加可能对同一骨骼或形态权重重复写入。测试上应同时让一次招手、一次眨眼运行，采样确认两路通道都在预期时间变化，并确认收尾后回到各自基准。[GLTFLoader](https://threejs.org/docs/pages/GLTFLoader.html) · [AnimationMixer](https://threejs.org/docs/pages/AnimationMixer.html) · [AnimationAction](https://threejs.org/docs/pages/AnimationAction.html) · [AnimationUtils](https://threejs.org/docs/pages/AnimationUtils.html)

**重定向服务于不同骨架之间的复用。** 同一小肥柴骨架的片段优先直接复用。跨骨架时可以用 `SkeletonUtils.retargetClip` 转接骨骼轨道，需要核对名称对应、绑定姿、骨轴、比例、髋部位移与末端接触。眼口形态键需要另行定义名称和语义映射。近景多角色可共享几何和材质，但每个有独立姿势的角色需要自己的骨架实例和动作时钟。用 `SkeletonUtils.clone` 克隆整个角色根，使蒙皮与对应克隆骨骼关联，避免单独浅拷贝某个蒙皮网格。验收时应让两个同资产角色播放不同时间点，断言接近的一方不会被另一方的动作状态覆盖。[r187 SkeletonUtils 源码](https://github.com/mrdoob/three.js/blob/r187/examples/jsm/utils/SkeletonUtils.js)

**角色控制和碰撞属于游戏层的新增能力。** 若引入场景探索，可用 Rapier 的运动学角色控制器，根据简化碰撞体对移动请求求解地面、坡面和障碍，再更新渲染根和相机。输入与碰撞宜在固定模拟步推进，动作通过显式事件或时间窗把交互结果同步到表现。移动碰撞体只能回答角色与场景是否接触。肩根交叠和腹侧穿插仍需对当时的变形网格检查。本轮没有集成 Rapier、移动控制、IK 或多人状态同步。[Rapier 角色控制器](https://rapier.rs/docs/user_guides/javascript/character_controller/)

## 性能策略与验证次序

| 手段 | 小肥柴的适用范围 | 首要验证 |
| --- | --- | --- |
| 距离细节层级 | 近景保留眼口轮廓、肩根和手爪。中远景另制低面资产；用 `LOD` 和迟滞切换，保持必要动作通道。 | 切换边界反复移动，检查跳变、眼口、外形和动画相位。[LOD](https://threejs.org/docs/pages/LOD.html) |
| Meshopt 与 KTX2 | Meshopt 优化与压缩网格数据，GLTFLoader 对压缩资产需要相应解码器。KTX2/Basis 重点是具备纹理的资产，可转码为设备支持的 GPU 压缩格式；应先核查实际贴图字节占比和转码开销。 | 分别测文件字节数、冷加载、首次可见及运行时统计，再对照顶点权重、形态、肩缘和颜色画面。文件压缩率、GPU 几何量和纹理显存分别测量。[meshoptimizer glTF 流程](https://github.com/zeux/meshoptimizer/tree/master/gltf) · [GLTFLoader 扩展](https://threejs.org/docs/pages/GLTFLoader.html) · [KTX2Loader](https://threejs.org/docs/pages/KTX2Loader.html) |
| 静态合批、实例化与 BVH | 静态道具可按地块、材质分组合批。同几何与材质、变换各异的物件可用 `InstancedMesh`。拾取确实成为成本时尝试 BVH。大批独立动画角色另外评估远景简化、共享动作相位或烘焙姿势。 | 核对大批实例的可见性、拾取与实例标识。普通实例矩阵只处理对象变换，独立蒙皮还需要一条单独设计并实测的姿势求值与提交路径。[InstancedMesh](https://threejs.org/docs/pages/InstancedMesh.html) · [three-mesh-bvh](https://github.com/gkjohnson/three-mesh-bvh) |
| WebGPURenderer 与 TSL | 试验页等待 `WebGPURenderer.init()` 完成再读取实际后端。TSL 适合未来需在新渲染器下维护的定制节点材质；标准 GLB 材质已足以做本轮的造型和动作核验。 | 用同资产、机位、时间和画布尺寸比较输出，并分别运行原生 WebGPU、强制 WebGL 2 和主查看器的 `WebGLRenderer`。新节点材质逐项复核两后端覆盖。[WebGPURenderer](https://threejs.org/docs/pages/WebGPURenderer.html) · [Three.js Shading Language](https://github.com/mrdoob/three.js/wiki/Three.js-Shading-Language) |

## 同一最终 GLB 的本机实测

两套查看器以 SHA-256 核对，均读取同一份最终 GLB。测试环境为 Windows 桌面、Chromium 158 与 Intel 集成图形。主查看器在浏览器模拟断网后由 `file://` 从内嵌数据打开，默认播放抬臂，两段动作各 2 秒、各 64 条轨道。暂停、时间轴、24 fps 单帧步进、三机位、显示模式以及表情权重变化均在浏览器实测。独立 WebGPU 页加载同一 GLB，在 0 秒与 1 秒截图并核对骨骼四元数变化。原生 WebGPU 报告 Intel gen-12lp 且 `isFallbackAdapter=false`。强制 WebGL 2 的后端报告 ANGLE、Direct3D11 和 Intel 集成图形。[浏览器与双后端实测摘要](arm-runtime-check.json)

| 路径和观察条件 | draw calls | 三角面 | 0–1 秒截图中亮度差至少 12 的画布像素 |
| --- | ---: | ---: | ---: |
| `WebGLRenderer`，完整角色，1 秒 | 15 | 307,588 | — |
| `WebGLRenderer`，仅双臂，1 秒 | 2 | 36,422 | — |
| `WebGLRenderer`，隐藏双臂，1 秒 | 13 | 271,166 | — |
| `WebGPURenderer`，原生 WebGPU，完整角色，0 与 1 秒 | 16 | 307,589 | 6,766 |
| `WebGPURenderer`，强制 WebGL 2，完整角色，0 与 1 秒 | 16 | 307,589 | 6,763 |

表中数字为各渲染器自行报告的计数。两种 `WebGPURenderer` 后端的截图变化是在各自时间点之间计算，能证明画布确有渲染变化；跨后端的逐像素一致性和速度未测。WebGL 2 分支通过 `forceWebGL` 进入，自然缺失 WebGPU 时的自动回退流程未在另一台设备复现。此次检查覆盖单人物、固定场景、单桌面环境、两段动作和特定时间点。手机支持、温控、实际帧时间、加载时长、显存、场景规模以及角色动画交叠需要单独实测。两后端的相近提交计数不能推出同等帧时间。若进入游戏性能阶段，宜对同资产记录冷启动与稳态时间，在同分辨率下再改变角色数、阴影、像素比和 LOD，逐项测 CPU、GPU 与内存。现阶段主查看页保留 WebGL 2；额外的 WebGPU/TSL 工作以具体材质、场景或性能目标为触发条件。[计数、截图采样条件与覆盖范围](arm-runtime-check.json)
