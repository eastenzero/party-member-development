# 软著第二、第三份文档撰写计划

## Goal

基于用户提供的《发展党员流程智能督导管理系统.doc》和第三份“入党积极分子个性化定制评估工具”构思，检索相关政策与同类应用场景资料，形成两份可用于给老师沟通的软件名称/项目名称与项目思路文档，并尽量输出为 Word 文档。

## Phases

| Phase | Status | Notes |
|---|---|---|
| 1. 读取现有材料 | complete | 已确认原 Word 抽取内容位于 `_doc2_content.txt`，并参考已有软著规范 |
| 2. 政策与场景资料检索 | complete | 已整理共产党员网、教育部高校学生党建标准等关键依据 |
| 3. 文案撰写 | complete | 已生成第二份与第三份 Markdown 草稿 |
| 4. 文档生成与校验 | complete | 已生成并用 `python-docx` 打开校验两份 Word |

## Key Questions

- 第二份软著标题是否应偏“流程督导/节点预警/材料闭环”，还是偏“智能审校/合规监督”？
- 第三份是否定位为“入党积极分子综合评价与推优决策支持”，还是更强调“学院自定义指标体系”？
- 最终文档是否需要严格套用已有软著说明书模板，还是先给老师看名称和思路即可？

## Errors Encountered

| Error | Attempt | Resolution |
|---|---|---|
| minimax-docx env_check.ps1 not found | 1 | 脚本目录仅有 env_check.sh，后续改用 bash 或其他可用方式 |
| minimax-docx env_check.sh line ending / missing dotnet | 2 | 工具链 NOT READY，改用项目可用的 `python-docx` 生成 Word |
