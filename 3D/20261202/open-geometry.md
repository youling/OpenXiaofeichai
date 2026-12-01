# 成年小肥柴的公开三维几何与可编辑分件路线

**调研截止 2026-12-02（上海）。** 当前最值得比较的是两类证据。对相同造型有可信机位时，Pixal3D-MV 可以把已知轮廓投影到同一空间。机位未知而各图确为同一姿势时，UniForge3D 和 GenIA 可以从稀疏观察估计或对齐几何。对于团队可以直接编辑的头部，还需要单独比较保留整身表面的分面切割与生成式分件。本报告只查看了官方代码、权重目录、论文和本地历史记录，没有生成本角色的新模型，也没有向网站提交图像。

## 现有几何能证明什么

12 月 1 日实际取回的几何来自 Hunyuan3D-2mv，输入是 11 月 16 日自制整身图的正面、背面和近似左侧；中格实际标注为 LEFT 3/4，未经标定。参数是 30 步、seed 42、octree 256。另一份 Stable Fast 3D 只用了正面，同一次比对混合了模型及视图数量两个变量。旧模型确有 144,525 个顶点、289,046 个有效三角形、一个闭合连通体。单独头部有 168,106 个三角形，其中 41,734 个用于颈底封口。整身闭合、细分很多、重开 Blender 成功，只证明资产可读取及有体积。历史记录列出的鼻端偏宽、掌趾偏软、卷尾凹环仍是造型问题。项目尚未确认这些缺陷中哪些来自机位，哪些来自模型先验。官方纹理分支失败后用的是本地材质，不能据此给混元贴图打分。[固定版本的项目记录](https://github.com/youling/OpenXiaofeichai/blob/641a6f4969b0aa58730208dd98d01a50ea2bc504/3D/20261201-provider-base.json)

## 单图与多图生成

| 路线与发布日期 | 实际输入、输出与发行状态 | 显存及对本角色的意义 |
|---|---|---|
| **Pixal3D / Pixal3D-MV**。论文 2026-05-11，多视图推理 2026-09 | 单图及多图入口分开。多图有独立的 shape / texture 等权重和 pipeline_mv.json，输出 PBR GLB。传入各视角原图、4×4 camera-to-world 矩阵与水平 FOV。首帧为规范正面。对四张同高度正交方位的透视轨道照，官方给出 0/90/180/270°、20° FOV 的模板。这里的“正交方位”指相邻方位相差 90°，投影仍是透视。项目及其原始权重标 MIT，依赖另有条款。 | 低显存模式默认 1024，标准默认 1536；上游说明未给统一显存下限。把真正匹配相机的侧面纳入条件最有希望约束鼻端、后脑和耳根。作者明确不会替各视图重新取景，旧裁图不能机械套模板。五月论文指标对应 Direct3D-S2 分支，不能挪作九月 TRELLIS.2 主线多图版的实测数字。[官方仓库与输入格式](https://github.com/TencentARC/Pixal3D) · [多图权重](https://huggingface.co/TencentARC/Pixal3D/tree/main/ckpts) · [论文](https://arxiv.org/abs/2605.10922) |
| **UniForge3D**。论文 2026-10-11 | 同一物体的少量无机位照片联合估计可见几何并补全不可见区域。官方 infer.py 直接接受图组并写 prediction.glb；实际权重包含 VGGT adapter 和多分辨率去噪器。Toys4K、GSO 上报告几何和外观结果。 | 有低显存选项，未证实固定 GB。可优先对身份、姿势一致但机位未知的参考做研究对照。平涂画的跨图夸张和非透视形变超出照片基准，不保证恢复指定嘴长。原始代码 MIT 不覆盖权重，VGGT 衍生权重涉及 CC BY-NC 4.0，抠图另有 BRIA 条款。[论文](https://arxiv.org/abs/2610.15357) · [推理与许可](https://github.com/xibushu/UniForge3D) · [权重](https://huggingface.co/xibushu/UniForge3D/tree/main) |
| **GenIA**。论文 2026-10-08，11 月更新推理实现 | 冻结 SAM 3D Objects，在推理时用几何与光度观测对齐；官方有静态多视图入口，会给规范空间的网格、高斯和每帧姿态；另有动态视频模式。项目 CC BY-NC 4.0，SAM 权重需接受官方许可。 | 官方示例在空闲显存低于 44 GiB 时自动开启低显存模式，举 24 GB 卡为例，未证明 24 GB 可处理任意视图数。对真实同一物体拍摄的角度与遮挡有研究价值。不同画师、表情或时代的图会违反静态一致性。[论文](https://arxiv.org/abs/2610.12388) · [实现](https://github.com/facebookresearch/GenIA) |
| **TRELLIS.2-4B**。2025-12 | 官方单图主干，O-Voxel 表示可保留开放表面、薄结构和 PBR 外观，最终可导出贴图网格；官方也有给已有形体生成材质的入口。公开 4B 权重，模型和代码 MIT，依赖例外。 | 官方最低 NVIDIA 24 GB，在 A100/H100 测试。可用同一张成年正面作为单视图基线，观察耳边和面颊的几何细节。原生主入口没有 Pixal3D-MV 的逐图相机与专用多视图权重，自己推断的侧面仍需独立核验。[官方实现](https://github.com/microsoft/TRELLIS.2) · [权重](https://huggingface.co/microsoft/TRELLIS.2-4B) |
| **Hunyuan3D-2mv / 2.1 / Omni**。分别 2025-03-18、06-13、09-25 | 2mv 是公开的多面形体权重，整身为 trimesh，可导出 GLB。2.1 提供形体及 PBR 两阶段和权重。Omni 接受图与点云、体素、骨架或包围盒等空间控制，能把人工已确定的鼻端和头壳体积作为粗几何约束。更高版本的服务或技术报告需单独核对权重。 | 2 系列主页列形体 6 GB、形体与纹理 16 GB，为家族官方值。2.1 官方分别列形体 10、纹理 21、组合 29 GB。Omni 列 10 GB。保留 2mv 原模型参数，换成可信角度能检验旧结果中输入的作用。Omni 的点云或体素需要独立几何依据，从旧头采样会把旧误差带入。[2mv 权重](https://huggingface.co/tencent/Hunyuan3D-2mv) · [2 系列说明](https://github.com/Tencent-Hunyuan/Hunyuan3D-2) · [2.1](https://github.com/Tencent-Hunyuan/Hunyuan3D-2.1) · [Omni](https://github.com/Tencent-Hunyuan/Hunyuan3D-Omni) |
| **SAM 3D Objects**。2025-11-19 发布，2026-06 新增编码器和作者基准 | 单图加物体蒙版推断完整形体、纹理和布局，可得到网格及高斯。SAM 许可，申请并接受后可获取权重。可用于背景混乱的参考图或独立头部候选，蒙版不能告诉模型被围脖遮住的下颌形状。 | 官方安装文档要求 NVIDIA ≥32 GB。GenIA 的多图对齐和下面 SAM3D-Part 的点选网格分别是独立项目。[官方代码](https://github.com/facebookresearch/sam-3d-objects) · [硬件及权重指引](https://github.com/facebookresearch/sam-3d-objects/blob/main/doc/setup.md) |
| **TripoSG**。2025-03，scribble 版 04 月 | 1.5B 单图形体、SDF VAE；另有草图加文字的轻量原型入口。公开 TripoSG 权重，不等同于 Tripo 商用线上 H/P 系列。 | 官方 ≥8 GB。可作单张正面的便宜几何基准；它也是 PartCrafter / FlexPart 的上游，三者不能算三份独立的底模证据。[实现与显存](https://github.com/VAST-AI-Research/TripoSG) · [权重](https://huggingface.co/VAST-AI/TripoSG) |
| **MeshAxiom-Base**。论文 2026-11-26，更新权重 11-30 | 单图加目标面数，直接生成显式三角拓扑，导出 GLB、OBJ、JSON 及顶点/拓扑数组。geometry_report.json 记录实际面数、边界和退化面。权重库实有 topology、vertex、vae 三组文件。 | 上游要求 Linux/CUDA，未确认显存下限。适合评估低面数是否仍留下嘴角与下颌轮廓；目标面数不保证语义头身分件、四边形环线和绑定。作者代码 Apache-2.0，作者自有权重还没有单独公开许可，并包含 DINOv3 张量。[论文](https://arxiv.org/abs/2611.36484) · [代码](https://github.com/AlayaLab/MeshAxiom) · [权重条款](https://huggingface.co/AlayaLab/MeshAxiom-Base/blob/main/LICENSE.md) |

## 独立头部与可编辑网格

| 路线与发布依据 | 能实际拿到什么 | 对头、颈底和编辑的限制 |
|---|---|---|
| **FlexPart**，2026-10-22 | 在同一张图上给每个目标部件点、框或二值蒙版。导出 part_00.glb 等独立部件及组装的 object.glb。官方已发布 transformer 权重，其他组件取自 TripoSG；显存随部件数、token 和网格提取参数变化。 | 可按画师确定的头/身边界标注，明确控制要几个什么部件。被身体遮挡的颈底由生成先验补全，组装时要检查穿插。独立部件与旧整身不自动对齐。[论文](https://arxiv.org/abs/2610.31671) · [实现和输出结构](https://github.com/Gucci233/FlexPart) · [权重](https://huggingface.co/gucci233/FlexPart) |
| **SAM3D-Part**，论文 2026-09-14，作者 10-26 展示 | 给已有网格，在渲染视图点击头部；利用源网格隐空间和点选推断完整部件，直接以源对象坐标输出独立网格。公开专用权重，另需接受 Meta 权重条款，组合使用 TRELLIS.2 / 混元 ShapeVAE 等。作者参考单卡 A100/H100 80 GB，未承诺此为硬下限。 | 最直接检验旧头大块人工颈底封面能否改进。它会生成内侧和新表面，分件后仍须与母体逐面/逐像素核验；旧母体已有的宽鼻不会凭分件自然修好。[论文](https://arxiv.org/abs/2609.15639) · [参考配置](https://github.com/Jiahao620/sam3d-part) · [模型](https://huggingface.co/bj6/sam3d-part) |
| **Hunyuan3D-Part、HoloPart**，2025-09、2025-04 | 前者 P3-SAM 以已有整身网格识别部分、X-Part 生成完整部件，开权重的是轻量版 X-Part。HoloPart 接收已按面标好区域的网格，逐部件补全，作者开放权重。两者未在此核实完整流程显存下限。 | 可将人工确定的颈线与自动颈线分开检验。只要外表面必须完全保持，Blender 中复制选面、分离并单独封底能保留原边界；补全模型会改动局部几何，适合另存候选。[混元代码](https://github.com/Tencent-Hunyuan/Hunyuan3D-Part) · [混元权重](https://huggingface.co/tencent/Hunyuan3D-Part) · [HoloPart](https://github.com/VAST-AI-Research/HoloPart) |
| **PartCrafter、OmniPart、PartPacker**，2025-07-13、2025-10、2025-06 | PartCrafter 在单张 RGB 上联合生成多个网格，指定部件数，公开了物体权重，最低 8 GB 可降低部件数/token。OmniPart 已发权重，支持在二维图上用不同部件 ID 的蒙版后再合成。PartPacker 发了 VAE / flow 权重，用双体积容器容纳可分开编辑的几何，官方 fp16 约 10 GB。 | PartCrafter 的部件数不能等价于指定“完整头”。OmniPart 的图上蒙版利于明确薄耳、围脖界限。PartPacker 的双体积不是两块指定解剖部件的承诺。三者均需要检查不同部件重叠、裂隙及脸部标记是否被几何化。[PartCrafter](https://github.com/wgsxm/PartCrafter) · [OmniPart](https://github.com/HKU-MMLab/OmniPart) · [PartPacker](https://github.com/NVlabs/PartPacker) |

## 邻近路线与证据强度

- NVIDIA **Axolotl3D**（ECCV 2026）把局部点云、相机、可见性蒙版与图像联合输入，作者在 Toys4K 与 OmniObject3D 上验证几何补全。与已有的、经独立参考校正后的头壳有直接关系；在所查官方项目页仅列论文和补充材料，未确认可下载推理权重。[项目](https://research.nvidia.com/labs/sil/projects/axolotl3d/)
- **Meshy T2**（2026-07 论文）报告直接生成显式拓扑、目标顶点预算和多部件。官方 GitHub 的公开说明仍为准备开放，因此该论文不能算本机已具备可调用权重。[论文](https://arxiv.org/abs/2607.28675) · [发布仓库](https://github.com/meshy-dev/meshy-t2)
- 有单侧风格化角色研究直接比较了侧视输入、扩散生成的辅助视图和一致性检查。该研究的原始数据目前仅可向作者申请，并未验证本项目的成年拟人柴。2026-11-20 的 PAWS 则提供真实犬扫描支持的犬类姿态与体形研究，适合作为真实狗解剖先验的证据；本角色的大头、直立身体及简化嘴线仍要用原作轮廓定义。[侧面风格化角色论文](https://www.mdpi.com/2079-9292/15/13/2963) · [PAWS](https://arxiv.org/abs/2611.27720)
- 上述权重可下载与当前工作站可推理是两件事。本次只读枚举到 Intel UHD Graphics 770 和虚拟显示适配器，未找到 nvidia-smi。未验证远端节点的 CUDA 或任何新模型在本机的可运行性。未做付费推理、部署或图像上传，也没有用论文、图库或渲染视频伪充本角色回执。

## 对照设计

1. **先定义侧面参考。** 每张图记录出处、成年版本、姿态/表情、所在一侧、可见地标，以及机位是否已知。正面主参考配独立的真侧或可靠近侧；背面负责耳距、后脑与颈线，避免让背面替嘴长作证。3/4 只按实角使用。双耳、鼻端、下颌与后脑的可见性单独标出。
2. **把视图数量和模型更换拆开。** 正面一图使用同一参考做单图基线；在同一几何模型内比较“只有正面”与“加可靠侧面”；2mv 保持旧参数以测输入效应。有机位用 Pixal3D-MV，无机位评估 UniForge3D 或 GenIA。将同姿势且未经生成器使用的可靠角度留作核验，不用输入拟合度替代盲角比较。
3. **先看无灯光干扰的几何。** 正、侧、后与中间角同投影导出轮廓和灰模，单列鼻端相对额头的前伸、口鼻与下颌高度、后脑最远点、耳根前后与宽距、头宽/肩宽和颈底接入位置。可靠的对应机位记录轮廓 IoU 与归一化地标误差；没有真侧就把 90° 标成预测，允许目测但不能给出“侧脸已还原”的分数。模型背面补全、耳边等细节也须实际旋转核验。
4. **另验可编辑性。** 保留原始整身、无纹理灰模与同坐标独立头。重开后检查相对缩放、颈底封口比例、裸露切边、非流形、浮动碎片、耳嘴是否与脸粘连；已有头制作简单旋转和缩放检查接缝。独立网格可雕刻、低面数、已有动画环线/绑定是三种不同的交付属性，需要分别记录。
