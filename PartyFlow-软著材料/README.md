# PartyFlow 软著材料说明

本目录由 `partycheck/generate_softcopy_materials.py` 自动生成，主要产物如下：

- `PartyFlow-源代码清单.docx`：全局连续编号的代码文档，当前正文共 `2990` 行。
- `PartyFlow-源代码清单.txt`：与代码文档对应的纯文本版本，便于抽查和二次编辑。
- `PartyFlow-使用说明.docx`：基于真实截图与操作流程扩写的图文版使用说明。
- `PartyFlow-Git开发过程记录.docx`：基于当前仓库 Git 提交、reflog 和文件时间线生成的开发过程佐证。
- `assets/`：生成 Git 终端截图时使用的图片资源。

说明：

- 本次生成只使用 `PartyFlow` 项目本身的源码、截图和 Git 信息，不引用其他无关仓库的提交记录。
- 使用说明按 Word 标准标题样式组织，便于左侧导航显示。
- 代码文档采用全局连续序号，且移除了源码空行。
