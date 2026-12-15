# 临时抱佛脚 · Exam Sprint

[English](README.en.md) | **中文**

> 一个**通用 Agent Skill**：不挑宿主，也不绑定任何一家模型——任何能读 `SKILL.md`、执行本地命令的 Agent 都能用。

把散落在讲义里的考点变成一份能点、能查、能做题的离线课件。考试前只有一晚，可以先顺着思维导图了解全局，再拆掉最难的几句，最后对照老师原话查漏补缺。

[下载互动课件](https://raw.githubusercontent.com/HRuiCcc/RuiC-ExamSprint/main/example/lesson.html) · [查看五页 A4 复习单](example/review.pdf) · [查看示例资料](example/materials) · [下载项目 ZIP](https://github.com/HRuiCcc/RuiC-ExamSprint/archive/refs/heads/main.zip)

## 🚀 安装

skill 本体就是 `SKILL.md` + Markdown + 一个纯 Python 脚本，**不挑宿主，也不绑定任何一家模型**——只要宿主能读 `SKILL.md`、执行本地命令，并且能在工作区读写文件，就能用。把仓库根目录放进宿主的 skills 目录即可（目录名即 skill 名；通用约定是 `~/.agents/skills/`，别的宿主换成自己的 skills 目录即可），建议目录名为 `exam-sprint`，并确认根目录下的 `SKILL.md`、`scripts` 和 `assets` 都在。已有同名文件时保留自己的修改。重开任务后，可直接点名「临时抱佛脚」或 `exam-sprint`。不同宿主的安装入口和技能目录可能不同，按它的技能安装方式放置即可。

也可以直接对常用的 Agent 说：

> 把 GitHub 上 HRuiCcc/RuiC-ExamSprint 安装成名为 exam-sprint 的技能，放进你的 skills 目录。

装好后，把自己的讲义拖进输入框，试试这句话：

> 用临时抱佛脚整理这批资料。我只有一晚，先画出能展开的知识地图。重点讲清非谓语动词，逐句拆主干、修饰和从句。每个考点给一条原文和页码，保留老师的批注，再出一道题。最后给我能离线打开的互动课件和一份适合 A4 打印的复习单。

### 点一下，看看每个词组在做什么

![拆解台的英语例句、引文和练习](preview/desk.png)

点「逐步拆解」从原句看到主干、修饰和完整结构。单独点英文片段可以查解释。右侧可以在多条引文间切换，直接回到来源页的提取文本。按左右键切换考点，按空格切换拆解阶段，按 1 至 5 选答案。⌘ K 或 Ctrl K 可以搜索原文、考点和个人笔记。

### 沿着一条线，找出自己卡在哪里

![点击节点后展开五个分支，当前路径变蓝，其余路径保持黑色](preview/map.png)

知识地图默认以黑线连接。展开考点后，蓝线指向当前分支，点击末端节点查看规律、易错点、例句、引文和练习。拖动画布可以移动视野。答错的题会加入错题列表，订正后移出。

## 运行示例

下载 example/lesson.html 后直接在浏览器打开即可，不需要服务器、账号或 API 密钥。示例是 8 份共 346 页的原创模拟练习，包含 12 个精选考点。批注、考频和题目均为演示内容，不能用作真实考情数据。

如需从 PDF 重新生成，可在项目根目录使用 Python 3.9 以上版本运行以下命令。PDF 需要 PyMuPDF、pypdf、pdftotext 三选一，示例用 PyMuPDF 测试。TXT、Markdown、DOCX 和 PPTX 的读取使用 Python 标准库。建议在虚拟环境中安装依赖。

```sh
python3 -m pip install pymupdf
python3 scripts/sprint.py scan example/materials -o build/index
python3 scripts/sprint.py read build/index/sources.json D05:18
python3 scripts/sprint.py check build/index/sources.json example/course.json
python3 scripts/sprint.py build build/index/sources.json example/course.json -o build/lesson.html
```

打开 build/lesson.html，选择「复习单 → 打印 / 存为 PDF」。如已安装 Playwright 和 Chromium，或电脑上有可用的 Chrome，可在 build 命令末尾附加 `--pdf build/review.pdf`。

## 换一批资料

模型根据 [技能说明](SKILL.md) 阅读原文、选择考点、撰写讲解并命题。Python 工具负责逐页索引、检查引用与拼句、套用界面和导出文件。自己运行命令时，需要按 [数据格式](references/format.md) 给新材料编写对应的 course.json。英语使用 english 模式，其他学科使用 general 模式。

- 单文件课件会内嵌导入的全部文本，适合个人离线复习。分享前请确认拥有相应权利，避免公开私人笔记。宿主 AI 如何处理附件取决于其设置。
- 页面无远程脚本、无埋点。进度、错题和笔记保存在当前浏览器。朗读使用本机英语语音，设备没有可用语音时可继续阅读。
- PDF 按文件中的实际页序计数。Word 和文本用段组定位。双栏、扫描件、公式与手写批注可能提取不全。核验通过只表示原文文字匹配，讲解和推理仍需对照上下文。

---

## 许可

[MIT](LICENSE) © 2026 HRuiCcc

---

## 赞赏支持

<div align="center">
  <img src="assets/wechat-donate.png" width="300" alt="微信赞赏码" />
  <p><strong>微信扫码赞赏</strong></p>
  <p>微号：<strong>hrc_rch</strong>（说明来意）</p>
</div>
