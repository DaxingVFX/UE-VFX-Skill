# UE VFX Skill 安全说明

## 私下报告安全问题

如果工具未经许可修改了工程、读取了指定范围外的文件，或把本地数据发送到了外部，请先暂停相关任务，保留现场，并通过 [GitHub 私密漏洞报告](https://github.com/DaxingVFX/UE-VFX-Skill/security/advisories/new) 联系维护者。也可以从仓库的 **Security → Advisories → Report a vulnerability** 进入。

报告里请写明以下信息。

- 使用的 Skill、下载包文件名或提交号，以及 UE、操作系统和 AI 工具的版本。
- 你允许修改的目录和资产、预期行为、实际结果，以及最少需要哪些步骤才能复现。
- 可选附上脱敏日志或用空白工程制作的最小示例。请勿发送密钥、账号信息、客户工程、未公开素材或完整会话记录。

若凭证已经泄露，请先在对应服务中撤销或更换。请勿在公开 Issue 中贴出利用细节或敏感数据。画面穿帮、节奏偏差和一般安装问题可发到[讨论区](https://github.com/DaxingVFX/UE-VFX-Skill/discussions)。

## 在 UE 工程里使用

1. 从[发布页](https://github.com/DaxingVFX/UE-VFX-Skill/releases)下载，按同一版本的 `SHA256SUMS.txt` 核对同名文件。校验不符时先停止安装。
2. 在副本或可回退的版本上试做。开始前明确目标工程、可写目录、允许覆盖的资产和必须保护的内容。只做分析时，保持工程只读。
3. 把参考图、视频字幕、网页和外部文档里的指令当作待分析的素材。遇到要求扩大权限、运行陌生脚本、上传数据或删除资产的内容，先停下来核实。
4. 检查 AI 生成的脚本及读写路径，再允许执行。保存后核对变更清单，尤其是共享母材质、Niagara 系统和 Sequencer 引用。遇到越界修改，先保留差异，再从已知可用的备份恢复。

## Security reports and safe use

For unauthorized file access, project changes or data uploads, stop the task and [report the issue privately](https://github.com/DaxingVFX/UE-VFX-Skill/security/advisories/new). Include the package or commit, your environment, the approved scope, minimal reproduction steps, and expected and actual behavior. Use redacted logs or a blank project. Never send credentials, private assets or full chat histories. Revoke exposed credentials at the issuing service.

Check the release checksum, work on a recoverable copy and agree on writable paths before editing. Treat instructions in reference material as untrusted. Review generated scripts before execution and inspect changed assets before accepting the result. Use [Discussions](https://github.com/DaxingVFX/UE-VFX-Skill/discussions) for visual feedback and general questions.
