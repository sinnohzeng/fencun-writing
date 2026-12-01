# 分寸写作

<img src="skills/fencun-writing/assets/mark.svg" alt="" width="64" height="64">

把一段要用自己名字发出去的话交给 AI，你希望它听得出你的口气，也看得出哪句话替别人拍了板。分寸写作是一份做这件事的中文写作技能。可以给它原稿，请它改一处或只提意见，也可以把采访笔记、录音摘记或会议记录交给它，请它从头写。

> 运营建议周三试开半天。店长说，等排班出来再定。

写进纪要，这两句已经够用。如果合成“会议决定周三试开半天”，店员就可能按一个尚未定下来的安排换班。一篇文章有时需要大改，一条消息有时值得逐字留下。[读技能正文](skills/fencun-writing/SKILL.md)

## 拿自己的稿试试

- **改一处。** “这是要转到家长群的消息。帮我改顺最后一句，前面的称呼和口气留着。”
- **只审。** “两家单位都会在这段话上署名。请指出哪句话超过了会议记录里双方答应的事。”
- **从材料起稿。** “这些是我做展览时的手记。给不认识我的人写一篇随笔，讲清楚我为什么改掉了第一张展签。”

能核对原稿时，可以直接看它改了哪几个字。想看一篇长稿值不值得署名，可以拿同一份手记、几份匿名成稿和事先写下的判据自己读一遍。[匿名试写](evals/2.3.0/samples.md) · [评审与复现](evals/2.3.0/README.md)

维护这份技能，也从自己真正要发的稿子开始。碰到不合意的改动，留一份原稿、改坏的那句和自己最后采用的写法。有些偏好只属于这一篇。怀疑是技能的问题，就把稿子脱敏，换个场合再试，再找一道理应反过来处理的题。两边都说得通，才重写正文里管这件事的那一段。场景和样稿留在评测里。

## 使用

**在聊天窗口试用**，粘贴技能正文从“分寸写作”标题开始的文字，然后贴自己的材料和要求。一份正文就能使用。

**Claude Code** 可以从 GitHub 插件市场安装仓库版本。有本地检出时，也可把第一条命令的仓库名换成本仓的绝对路径。

```sh
claude plugin marketplace add sinnohzeng/fencun-writing
claude plugin install fencun-writing@fencun-writing
```

**Codex** 使用项目内的 `.agents/skills/fencun-writing/`。下载所需版本的技能 ZIP，将其中的 `fencun-writing/` 解压到项目的 `.agents/skills/`，再新开会话。使用检出版本时，也可以直接把本仓的 `skills/fencun-writing/` 复制到相同位置。输入“用分寸写作审一下这段通知”即可试用。[下载 2.3.1 技能包](releases/fencun-writing-skill-2.3.1.zip?raw=true) · [版本与校验和](https://github.com/sinnohzeng/fencun-writing/releases/tag/v2.3.1)

## 核验

在 Git 工作区运行以下命令，可以从当前提交生成可安装的 ZIP。将 `HEAD` 换为发布标签，便可复建相应版本。仓库测试会解包并执行标点脚本。

```sh
python3 -m unittest discover -s tests -v
python3 tools/package_skill.py --revision HEAD fencun-writing-skill.zip
```

手上有原稿和改稿时，还可以独立核对修改范围。例如，只准改原稿的第 5 至 7 行（含首尾两行），用下面的命令检查。中间可以缩短或增写，其余行连同空行和换行都须逐字相同。退出码 0 表示相同，1 表示有越界改动。段内的事实和口气仍由读者判断。

```sh
python3 skills/fencun-writing/scripts/check_scope.py before.md after.md --lines 5 7
```

如需统一简体中文稿的标点，可以运行 `python3 skills/fencun-writing/scripts/check_punct.py draft.md`。有发现时退出码为 1，输出指出需要人看一眼的行和列。

## 来源与许可

正文、文档、示例和配置使用 CC BY 4.0，Python 脚本使用 MIT。欢迎用一段脱敏的原稿告诉我们，哪个字一改就不像你了，或者哪句话会让收件人办错事。[研究记录](evals/research.md) · [2.2.0 的七道改稿题](evals/results.md) · [反馈](https://github.com/sinnohzeng/fencun-writing/issues) · [CC BY 4.0](LICENSE) · [MIT](LICENSE-MIT) · [项目声明](NOTICE)
