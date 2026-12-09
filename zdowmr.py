import os
import re
import json
import time
import random
import requests

from datetime import datetime
from groq import Groq


# ============================================================
# 一、网站配置
# ============================================================

SITE_NAME = "职场观察"
SITE_DOMAIN = "zdowmr.cn"

API_URL = "https://zdowmr.cn/api/article.php"

# 建议将 API_KEY 放入环境变量 ARTICLE_API_KEY
# 暂时保留原接口密钥作为本地测试默认值
API_KEY = os.getenv("ARTICLE_API_KEY", "123456lll")

GROQ_API_KEY = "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"

MODEL = "openai/gpt-oss-120b"

# True：生成后自动发布
# False：只生成文章，不发布
AUTO_PUBLISH = True

# 每篇文章生成后的等待时间（秒）
# 单次运行只生成一篇；循环运行时再使用
WAIT_SECONDS = 0

# 历史记录文件
HISTORY_FILE = "zdowmr_history.json"

# 生成文章保存目录

# 请求超时时间
API_TIMEOUT = 60


# ============================================================
# 二、AI 客户端
# ============================================================

if not GROQ_API_KEY:
    raise RuntimeError(
        "没有找到 GROQ_API_KEY，请先设置 Groq API Key。"
    )

client = Groq(api_key=GROQ_API_KEY)


# ============================================================
# 三、TAG 标签库
# ============================================================

tag_library = [
    "职场观察",
    "职场经验",
    "职业发展",
    "求职技巧",
    "面试攻略",
    "简历优化",
    "薪资待遇",
    "劳动权益",
    "职场沟通",
    "团队协作",
    "职场人际关系",
    "职业规划",
    "转行就业",
    "职场成长",
    "工作效率",
    "办公技巧",
    "远程办公",
    "职场新人",
    "管理经验",
    "领导力",
    "员工关系",
    "招聘信息",
    "就业趋势",
    "行业分析",
    "职场压力",
    "工作方法",
    "职业技能",
    "职场规则",
    "升职加薪",
    "创业就业"
]


# ============================================================
# 四、人工智能选题库
# ============================================================

topic_directions = [
    "职场新人入职前三个月应该重点做好哪些事情",
    "没有工作经验的求职者如何准备第一份简历",
    "面试结束后如何判断岗位是否适合自己",
    "简历中的项目经历应该怎样表达才更清楚",
    "求职时如何解释职业空窗期",
    "频繁跳槽会对职业发展产生哪些影响",
    "转行之前需要评估哪些现实因素",
    "如何判断一份招聘信息是否值得投递",
    "线上面试前需要检查哪些细节",
    "面试中被问到离职原因时如何回答",
    "如何准备一场结构化面试",
    "应届毕业生求职时容易忽略的几个问题",
    "工作多年后如何重新整理个人简历",
    "如何向招聘方说明自己的核心优势",
    "求职谈薪时应该提前了解哪些信息",
    "试用期内员工需要关注哪些劳动权益",
    "入职前如何核实劳动合同中的重要条款",
    "劳动合同中的试用期约定有哪些注意事项",
    "遇到拖欠工资时可以通过哪些正规渠道处理",
    "加班安排与加班工资需要注意什么",
    "离职时如何做好工作交接",
    "主动离职前应该考虑哪些实际问题",
    "被通知调整岗位时员工应该如何沟通",
    "绩效考核结果不理想时如何应对",
    "如何与直属领导建立有效沟通",
    "向领导汇报工作时怎样突出重点",
    "跨部门协作中如何减少沟通成本",
    "同事之间出现工作分歧时如何处理",
    "如何拒绝不合理的临时工作安排",
    "职场中如何建立清晰的工作边界",
    "如何应对工作中反复出现的低效会议",
    "团队协作时怎样明确责任分工",
    "新员工如何尽快熟悉团队工作流程",
    "如何在团队中表达不同意见",
    "职场沟通中哪些表达方式容易引发误解",
    "如何向同事提出建设性的反馈",
    "工作任务过多时如何安排优先级",
    "如何制定一份可执行的年度职业计划",
    "职业发展遇到瓶颈时可以从哪些方面调整",
    "如何判断自己是否需要换一份工作",
    "稳定工作与职业成长之间应该如何权衡",
    "如何建立长期有效的个人技能提升计划",
    "工作几年后如何寻找新的职业方向",
    "专业不对口时怎样积累可迁移能力",
    "如何把兴趣转化为可持续的职业能力",
    "职场人怎样建立自己的专业影响力",
    "如何评估一份工作的长期发展空间",
    "管理岗位与专业岗位的发展路径有什么不同",
    "普通员工如何逐步提升项目管理能力",
    "如何培养独立解决问题的工作能力",
    "怎样提升日常办公效率而不是单纯延长工时",
    "如何减少工作中的重复劳动",
    "电子表格在日常办公中有哪些实用技巧",
    "如何整理工作资料并建立个人知识库",
    "远程办公时怎样保持工作节奏",
    "混合办公模式下如何做好团队协作",
    "如何安排一天的工作时间更合理",
    "待办事项很多时怎样避免频繁切换任务",
    "如何写出清晰易懂的工作汇报",
    "会议纪要应该记录哪些关键信息",
    "如何制定适合自己的工作复盘方法",
    "工作中如何使用自动化工具提升效率",
    "人工智能工具正在怎样改变办公室工作",
    "使用AI辅助办公时需要注意哪些信息安全问题",
    "如何判断哪些工作适合交给AI工具辅助完成",
    "职场人应该怎样学习新的数字化办公工具",
    "管理者如何制定清晰的团队目标",
    "新任主管如何完成从员工到管理者的转变",
    "团队成员积极性不足时管理者可以怎么做",
    "如何进行有效的一对一员工沟通",
    "管理者怎样开展公平透明的绩效反馈",
    "小团队如何建立简单实用的管理流程",
    "如何减少团队内部的信息差",
    "管理工作中授权与监督应该如何平衡",
    "员工离职率较高时企业应该检查哪些问题",
    "如何帮助新员工更快融入团队",
    "职场压力较大时如何调整工作节奏",
    "长期疲惫可能与哪些工作习惯有关",
    "如何面对工作中的不确定性",
    "当工作与个人生活发生冲突时如何安排",
    "怎样建立更可持续的工作习惯",
    "如何避免把忙碌误认为高效率",
    "职场中如何处理负面反馈",
    "面对工作失误时怎样复盘和改进",
    "如何在高压任务下保持清晰的判断",
    "就业市场变化下哪些通用能力更值得培养",
    "行业调整期间求职者应该做好哪些准备",
    "数字化转型对传统岗位提出了哪些新要求",
    "企业招聘时通常会关注求职者哪些能力",
    "远程岗位求职需要重点核实哪些信息",
    "自由职业与全职工作各有哪些现实差异",
    "兼职工作选择时需要注意哪些风险",
    "如何识别招聘过程中的不合理收费要求",
    "求职平台上的岗位信息应该怎样交叉核实",
    "如何评估新兴行业岗位的稳定性",
    "职业资格证书对求职和晋升有什么帮助",
    "没有管理职务如何体现自己的工作价值",
    "如何准备内部竞聘和岗位晋升",
    "薪资增长缓慢时可以考虑哪些职业策略",
    "如何与公司沟通岗位职责和工作目标",
    "职场新人如何建立靠谱的职业形象",
    "工作中如何积累可展示的成果",
    "如何把复杂任务拆解成可执行的小步骤",
    "如何提升书面表达和文档写作能力",
    "职场中怎样建立稳定的学习习惯",
    "面对职业选择时如何减少盲目跟风"
]


# ============================================================
# 五、文章切入角度
# ============================================================

article_angles = [
    "从技术原理出发，解释背后的实现机制",
    "从普通用户的实际需求出发，分析使用价值",
    "从开发者角度分析技术实现过程",
    "从企业应用角度讨论落地条件",
    "从实际操作流程出发，介绍具体方法",
    "从技术优缺点出发进行客观分析",
    "从成本、效率和使用门槛三个方面分析",
    "从行业发展角度观察技术变化",
    "通过具体应用场景解释技术价值",
    "从常见误区出发，纠正常见理解偏差",
    "从技术选型角度分析不同方案",
    "从实际部署角度讨论资源与环境要求",
    "从初学者角度解释复杂概念",
    "从技术发展过程梳理相关变化",
    "从实际问题出发，提供解决思路",
    "从不同应用方案之间的差异展开讨论",
    "从系统架构角度分析整体运行方式",
    "从安全性和可靠性角度进行分析",
    "从未来应用可能性出发进行探讨",
    "从真实工作流程出发分析使用方法"
]


# ============================================================
# 六、文章结构库
# ============================================================

writing_styles = [

    "技术解析型：概念介绍、技术原理、核心环节、应用价值、总结",
    "问题解决型：问题表现、产生原因、解决步骤、注意事项、总结",
    "入门教程型：基础概念、准备工作、操作流程、常见问题、总结",
    "深度分析型：行业背景、核心变化、技术影响、现实挑战、展望",
    "场景应用型：应用需求、技术方案、实施过程、效果分析、总结",
    "对比分析型：方案介绍、比较维度、差异分析、选择建议、总结",
    "开发实践型：需求说明、技术选型、实现思路、关键细节、总结",
    "知识科普型：提出问题、解释概念、原理说明、生活案例、总结",
    "行业观察型：行业背景、技术进展、应用变化、发展难点、趋势",
    "经验分享型：实际需求、准备过程、实施经验、问题记录、建议",
    "原理拆解型：整体结构、组成模块、运行过程、关键技术、总结",
    "误区分析型：常见认识、错误原因、正确理解、判断方法、总结",
    "实用指南型：适用对象、工具准备、使用方法、效率技巧、总结",
    "成本分析型：成本组成、资源需求、影响因素、优化方案、总结",
    "安全分析型：风险来源、影响范围、防护措施、管理建议、总结",
    "流程介绍型：任务目标、流程设计、执行步骤、结果检查、总结",
    "案例研究型：业务背景、技术方案、实施难点、应用价值、启示",
    "选型建议型：需求分析、选择标准、方案差异、适用场景、总结",
    "技术演进型：早期方案、技术变化、当前方式、未来方向、总结",
    "问答解释型：核心问题、逐项解答、实际案例、注意事项、总结",
    "功能拆解型：功能概述、核心能力、使用方式、限制条件、总结",
    "系统架构型：系统目标、架构组成、模块关系、数据流程、总结",
    "开发入门型：基础知识、开发环境、实现步骤、调试方法、总结",
    "效率提升型：原有流程、效率问题、AI介入、优化方法、总结",
    "技术评估型：评估目标、关键指标、测试方法、结果判断、总结",
    "应用边界型：适用任务、能力优势、能力限制、使用建议、总结",
    "专题研究型：主题背景、核心概念、关键技术、现实影响、结论",
    "实践复盘型：目标设定、执行过程、遇到的问题、改进方向、总结",
    "产品分析型：产品定位、功能设计、技术特点、使用场景、分析",
    "未来展望型：当前基础、发展动力、潜在变化、现实挑战、展望"
]


# ============================================================
# 七、开篇方式
# ============================================================

opening_methods = [
    "从一个日常生活中的实际问题切入",
    "从开发者经常遇到的技术难题切入",
    "先提出一个值得思考的问题",
    "从一个典型应用场景切入",
    "从技术概念的误解切入",
    "从行业需求变化切入",
    "从实际操作中的困难切入",
    "先描述技术带来的具体变化",
    "从普通用户的使用体验切入",
    "从企业数字化需求切入",
    "从一个技术原理开始解释",
    "从不同技术方案的差异切入",
    "从一个常见疑问开始展开",
    "从技术应用的限制条件切入",
    "从效率提升的需求切入",
    "从软件开发流程的变化切入",
    "从一个具体任务的完成过程切入",
    "从技术发展背景切入",
    "从成本与资源问题切入",
    "从容易被忽略的关键细节切入"
]


# ============================================================
# 八、文章长度
# ============================================================

article_lengths = [
    "约1000至1400个中文字符，重点突出，内容紧凑",
    "约1400至1800个中文字符，解释充分，结构清晰",
    "约1800至2200个中文字符，增加技术细节和应用分析",
    "约2200至2600个中文字符，适合深入专题讨论",
    "约1200至2000个中文字符，根据主题复杂度灵活安排"
]


# ============================================================
# 九、历史记录
# ============================================================

def load_history():

    if not os.path.exists(HISTORY_FILE):
        return {
            "topics": [],
            "titles": []
        }

    try:
        with open(HISTORY_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)

        if not isinstance(data, dict):
            raise ValueError("历史记录格式错误")

        data.setdefault("topics", [])
        data.setdefault("titles", [])

        return data

    except Exception:
        print("历史记录读取失败，将创建新的历史记录。")

        return {
            "topics": [],
            "titles": []
        }


def save_history(history):

    history["topics"] = history.get("topics", [])[-300:]
    history["titles"] = history.get("titles", [])[-500:]

    with open(HISTORY_FILE, "w", encoding="utf-8") as f:
        json.dump(
            history,
            f,
            ensure_ascii=False,
            indent=2
        )


# ============================================================
# 十、选择未使用的选题
# ============================================================

def choose_topic(history):

    used_topics = set(history.get("topics", []))

    available_topics = [
        topic
        for topic in topic_directions
        if topic not in used_topics
    ]

    if not available_topics:

        print("基础选题已经使用过一轮，重新开放选题库。")

        available_topics = topic_directions[:]

    topic = random.choice(available_topics)

    angle = random.choice(article_angles)

    return topic, angle


# ============================================================
# 十一、检查标题重复
# ============================================================

def normalize_title(title):

    title = str(title or "").strip().lower()

    title = re.sub(r"[\s，。！？、：；,.!?;:（）()【】\[\]《》\"'“”‘’]", "", title)

    return title


def title_exists(title, history):

    new_title = normalize_title(title)

    if not new_title:
        return True

    for old_title in history.get("titles", []):

        old_title = normalize_title(old_title)

        if new_title == old_title:
            return True

    return False


# ============================================================
# 十二、生成提示词
# ============================================================

def build_prompt(topic, angle, style, opening, length, history):

    recent_titles = history.get("titles", [])[-30:]
    recent_topics = history.get("topics", [])[-30:]

    recent_titles_text = "\n".join(
        "- " + str(x) for x in recent_titles
    ) or "暂无历史标题"

    recent_topics_text = "\n".join(
        "- " + str(x) for x in recent_topics
    ) or "暂无历史选题"

    return f"""
你是一名长期关注就业市场、职业发展和企业管理的中文职场编辑。
你负责为「职场观察」撰写有实际参考价值的原创文章。

网站定位：
职场观察关注求职招聘、简历面试、职业规划、职场沟通、
劳动权益、办公效率、团队管理、就业趋势和职业成长。

本次文章主题：
{topic}

本次文章切入角度：
{angle}

本次文章结构参考：
{style}

本次开篇方式：
{opening}

本次文章长度：
{length}

一、内容要求

1. 围绕本次主题展开，不能写成空泛的职场鸡汤。
2. 提供具体方法、判断思路、操作步骤或真实可理解的工作场景。
3. 根据主题选择合适结构，不要机械重复固定章节。
4. 文章要有明确重点，避免同一观点反复表达。
5. 涉及劳动法律、薪酬和用工规定时，谨慎表达，不要编造法规条文。
6. 不得编造企业案例、调查数据、招聘数据、政策公告或统计结果。
7. 不确定的信息应明确使用审慎措辞，不要伪装成确定事实。
8. 不要鼓吹无条件加班、盲目跳槽或不切实际的快速升职。
9. 兼顾求职者、普通员工和管理者的不同实际处境。
10. 语言自然、实用，符合中文读者阅读习惯。

二、文章差异化要求

近期已经使用过的标题，禁止直接重复：
{recent_titles_text}

近期已经使用过的选题，尽量避免再次采用相同角度：
{recent_topics_text}

特别注意：
- 不要每篇都用“在当今竞争激烈的职场中”开头。
- 不要每篇都采用“问题、原因、方法、总结”的固定结构。
- 不要把文章写成励志口号或关键词堆砌。
- 标题应准确概括文章的具体内容，不要夸张标题党。
- 同一主题可以继续深入，但必须更换具体问题和分析角度。
- 开头、章节数量、段落组织和论述重点应有所变化。
- 不要虚构个人经历，不要声称作者亲身经历了某件事。

三、正文格式

正文必须输出 HTML 片段，不要输出完整 HTML 页面。

允许使用：
<h2>章节标题</h2>
<h3>小节标题</h3>
<p>自然段落</p>
<ul><li>列表内容</li></ul>
<ol><li>步骤内容</li></ol>
<strong>重点内容</strong>
<blockquote>提示内容</blockquote>

要求：
- 结构清晰，适当使用 h2、h3。
- 每个段落表达一个相对完整的意思。
- 不要输出 Markdown。
- 不要输出 style、script、html、head、body 标签。
- 不要生成 article-tags 标签，标签由程序统一添加。
- 不要生成虚假的参考资料或链接。
- 不要添加文章之外的编辑说明。

四、SEO要求

标题：
- 尽量控制在20至35个汉字左右。
- 简洁、具体、有信息价值。
- 不要强行堆砌关键词。

描述：
- 用自然语言概括文章内容，建议60至100个汉字。
- 不要简单重复标题。

关键词：
- 生成4至8个相关关键词。
- 使用中文逗号分隔。
- 必须与文章内容相关。

五、返回格式

只返回合法 JSON，不要添加 Markdown 代码围栏或解释。
格式：
{{
    "title": "文章标题",
    "description": "文章描述",
    "keywords": "关键词一,关键词二,关键词三",
    "content": "<h2>章节标题</h2><p>正文内容</p>"
}}
"""


# ============================================================
# 十三、清理和解析 AI 返回内容
# ============================================================

def parse_json_response(raw_text):

    raw_text = raw_text.strip()

    raw_text = re.sub(
        r"^```(?:json)?\s*",
        "",
        raw_text,
        flags=re.IGNORECASE
    )

    raw_text = re.sub(
        r"\s*```$",
        "",
        raw_text
    )

    try:
        return json.loads(raw_text)

    except json.JSONDecodeError:

        start = raw_text.find("{")
        end = raw_text.rfind("}")

        if start == -1 or end == -1 or end <= start:
            raise ValueError("AI 返回内容不是有效 JSON")

        return json.loads(raw_text[start:end + 1])


# ============================================================
# 十四、文章内容检查
# ============================================================

def validate_article(article):

    required_fields = [
        "title",
        "description",
        "keywords",
        "content"
    ]

    for field in required_fields:

        if field not in article:
            raise ValueError(f"AI 返回内容缺少字段：{field}")

        if not isinstance(article[field], str):
            raise ValueError(f"字段格式错误：{field}")

        article[field] = article[field].strip()

        if not article[field]:
            raise ValueError(f"文章字段为空：{field}")

    if len(article["title"]) < 6:
        raise ValueError("文章标题过短")

    if len(article["content"]) < 300:
        raise ValueError("文章正文内容过短")

    if not re.search(
        r"<(p|h2|h3)\b",
        article["content"],
        flags=re.IGNORECASE
    ):
        raise ValueError("正文没有正常的 HTML 段落结构")

    # 禁止模型输出完整网页
    if re.search(
        r"<(html|head|body|script|style)\b",
        article["content"],
        flags=re.IGNORECASE
    ):
        raise ValueError("正文包含不允许的页面标签")

    return article


# ============================================================
# 十五、生成文章
# ============================================================

def generate_article(history):

    topic, angle = choose_topic(history)

    style = random.choice(writing_styles)

    opening = random.choice(opening_methods)

    length = random.choice(article_lengths)

    print("\n" + "=" * 60)
    print("职场观察：开始生成文章")
    print("=" * 60)

    print("选题：", topic)
    print("切入角度：", angle)
    print("文章结构：", style)
    print("开篇方式：", opening)
    print("文章长度：", length)

    prompt = build_prompt(
        topic,
        angle,
        style,
        opening,
        length,
        history
    )

    for attempt in range(1, 4):

        print(f"\n正在请求 Groq，尝试次数：{attempt}/3")

        response = client.chat.completions.create(
            model=MODEL,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "你是一名专业的中文职场内容编辑。"
                        "严格按照用户要求生成原创文章，并返回合法 JSON。"
                    )
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0.9,
            max_completion_tokens=4500
        )

        raw_text = response.choices[0].message.content or ""

        if not raw_text.strip():
            print("AI 返回内容为空，重新生成。")
            continue

        try:

            article = parse_json_response(raw_text)

            article = validate_article(article)

            if title_exists(article["title"], history):

                print("检测到重复标题，重新生成。")
                continue

            # 返回选题，供历史记录使用
            article["_topic"] = topic

            print("\n文章生成成功！")

            return article

        except Exception as e:

            print("文章解析或检查失败：", str(e))

            if attempt < 3:
                print("准备重新生成。")

    raise RuntimeError("连续三次生成失败，请检查 Groq 返回内容。")


# ============================================================
# 十六、随机生成 TAG
# ============================================================

def generate_tags():

    count = random.randint(1, 3)

    tags = random.sample(
        tag_library,
        count
    )

    tag_html = '<div class="article-tags">'

    for tag in tags:

        tag_html += (
            "<span>"
            + tag
            + "</span>"
        )

    tag_html += "</div>"

    return tags, tag_html


# ============================================================
# 十七、生成六位文章编号
# ============================================================

def generate_slug():

    return str(
        random.randint(100000, 999999)
    )


# ============================================================
# 十九、发布文章到网站
# ============================================================

def publish_article(article):

    tags, tag_html = generate_tags()

    slug = generate_slug()

    # TAG 放在正文最前面
    content = (
        tag_html
        + "\n"
        + article["content"]
    )

    payload = {

        "title": article["title"],

        "slug": slug,

        "description": article["description"],

        "keywords": article["keywords"],

        "content": content

    }

    headers = {

        "Content-Type": "application/json",

        "X-API-Key": API_KEY

    }

    print("\n" + "=" * 60)
    print("准备发布文章")
    print("=" * 60)

    print("网站：", SITE_NAME)
    print("域名：", SITE_DOMAIN)
    print("文章标题：", article["title"])
    print("文章编号：", slug)
    print("TAG：", "、".join(tags))

    try:

        response = requests.post(
            API_URL,
            headers=headers,
            json=payload,
            timeout=API_TIMEOUT
        )

        print("\n接口 HTTP 状态码：", response.status_code)

        print("接口返回内容：")
        print(response.text)

        response.raise_for_status()

        try:
            result = response.json()
        except ValueError:
            result = {}

        # 如果接口明确返回 success=false，则视为发布失败
        if isinstance(result, dict):

            if result.get("success") is False:
                raise RuntimeError(
                    "接口返回发布失败：" + response.text
                )

            if result.get("code") not in (None, 0, 200, 201, "200", "201"):
                raise RuntimeError(
                    "接口返回错误代码：" + response.text
                )

        print("\n文章发布请求完成。")

        print(
            "文章地址： https://"
            + SITE_DOMAIN
            + "/article/"
            + slug
            + ".html"
        )

        return {
            "success": True,
            "slug": slug,
            "tags": tags,
            "response": response.text
        }

    except requests.RequestException as e:

        print("\n文章发布请求失败：", str(e))

        raise


# ============================================================
# 二十、显示生成文章
# ============================================================

def show_article(article):

    print("\n")
    print("=" * 60)
    print("职场观察 - AI 文章生成结果")
    print("=" * 60)

    print("\n标题：")
    print(article["title"])

    print("\n描述：")
    print(article["description"])

    print("\n关键词：")
    print(article["keywords"])

    print("\n正文：")
    print(article["content"])

    print("\n")
    print("=" * 60)


# ============================================================
# 二十一、主程序
# ============================================================

def main():

    print("=" * 55)
    print(f"{SITE_NAME} 自动文章生成程序")
    print(f"网站：{SITE_DOMAIN}")
    print(f"模型：{MODEL}")
    print("=" * 55)

    history = load_history()

    # 生成文章
    article = generate_article(history)

    # 显示文章
    show_article(article)

    # 直接发布，不保存本地文章 JSON
    if AUTO_PUBLISH:
        publish_article(article)
        print("\n文章发布完成。")
    else:
        print("\n当前为测试模式，没有发布文章。")

    # 继续保存历史记录，避免重复选题和标题
    history.setdefault("titles", [])
    history.setdefault("topics", [])

    history["titles"].append(article["title"])
    history["topics"].append(article["_topic"])

    save_history(history)

    print("\n任务结束。")


if __name__ == "__main__":
    main()
