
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

SITE_NAME = "智域科技"
SITE_DOMAIN = "trvaq.cn"

API_URL = "https://trvaq.cn/api/article.php"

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
HISTORY_FILE = "trvaq_history.json"

# 生成文章保存目录
OUTPUT_DIR = "trvaq_generated"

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
    "人工智能",
    "AI技术",
    "大语言模型",
    "AI大模型",
    "机器学习",
    "深度学习",
    "神经网络",
    "自然语言处理",
    "计算机视觉",
    "生成式AI",
    "AI智能体",
    "智能自动化",
    "AI应用",
    "AI工具",
    "AI编程",
    "AI开发",
    "AI绘图",
    "AI视频",
    "AI办公",
    "智能机器人",
    "科技创新",
    "数字化转型",
    "人工智能应用",
    "模型训练",
    "模型推理",
    "提示词工程",
    "开源模型",
    "智能助手",
    "自动化工作流",
    "科技趋势",
    "算法技术",
    "数据分析",
    "AI行业",
    "智能计算",
    "软件开发",
    "云计算",
    "边缘计算",
    "多模态模型",
    "AI教育",
    "AI商业应用"
]


# ============================================================
# 四、人工智能选题库
# ============================================================

topic_directions = [

    # 大模型与基础技术
    "人工智能大模型的基本工作原理",
    "大语言模型如何理解人类语言",
    "大模型训练过程中的关键技术",
    "AI模型推理过程是如何完成的",
    "开源大模型的发展与应用",
    "国产大模型的技术发展方向",
    "多模态人工智能模型的应用",
    "小参数模型与大参数模型的区别",
    "模型微调技术的实际应用",
    "AI模型量化技术及其作用",
    "大模型上下文窗口的作用",
    "AI模型幻觉问题及解决方法",
    "人工智能推理速度优化方法",
    "模型部署对硬件资源的要求",
    "本地运行大模型的技术方案",
    "AI模型知识库与检索增强技术",
    "RAG技术的工作原理与应用",
    "向量数据库在人工智能中的作用",
    "模型蒸馏技术的应用价值",
    "人工智能模型评估方法",

    # AI智能体
    "AI智能体与普通聊天机器人的区别",
    "AI Agent的基本架构",
    "智能体如何调用外部工具",
    "多智能体协作系统的设计思路",
    "AI智能体在企业办公中的应用",
    "智能体自动执行任务的工作流程",
    "AI智能体的记忆机制",
    "智能体任务规划与执行机制",
    "如何搭建一个简单的AI智能体",
    "AI智能体与自动化工作流的结合",
    "智能客服系统的技术实现",
    "AI智能体在数据分析中的应用",
    "AI智能体在软件开发中的应用",
    "智能体权限管理与安全控制",
    "AI Agent未来的发展方向",

    # AI编程与软件开发
    "AI编程工具如何改变软件开发",
    "人工智能辅助代码生成的原理",
    "AI代码助手的实际使用方法",
    "AI编程与传统编程的区别",
    "AI辅助调试代码的应用",
    "利用AI生成前端网页的技术",
    "AI在Python开发中的应用",
    "AI在PHP网站开发中的应用",
    "人工智能如何帮助开发者理解代码",
    "AI代码审查的工作原理",
    "AI自动生成测试用例的方法",
    "AI辅助软件架构设计",
    "AI编程工具的局限性",
    "人工智能与低代码开发",
    "AI软件开发工作流的设计",

    # AI绘图与视觉
    "AI图像生成的基本原理",
    "扩散模型如何生成图像",
    "文生图技术的发展与应用",
    "图生图技术的工作方式",
    "AI绘图提示词的编写方法",
    "本地部署AI绘图模型的思路",
    "AI图像修复技术的应用",
    "人工智能在设计行业的应用",
    "AI图片生成与传统设计的区别",
    "AI图像识别技术的应用",
    "计算机视觉技术的实际用途",
    "AI视频生成技术的发展",
    "文本生成视频的技术原理",
    "AI数字人技术的应用场景",
    "AI语音合成与声音克隆技术",

    # AI办公与效率
    "人工智能如何提升办公效率",
    "AI在文档处理中的应用",
    "AI辅助制作演示文稿的方法",
    "人工智能在电子表格中的应用",
    "AI会议纪要生成技术",
    "AI自动整理资料的工作流程",
    "AI在企业知识管理中的应用",
    "人工智能辅助数据分析",
    "AI自动化处理重复办公任务",
    "AI智能客服的应用场景",
    "AI在客户服务中的实际价值",
    "人工智能如何辅助内容创作",
    "AI在个人知识管理中的应用",
    "AI工具如何改善团队协作",
    "企业部署AI办公系统需要考虑什么",

    # 机器人与前沿科技
    "人工智能机器人技术的发展",
    "人形机器人的核心技术",
    "机器人如何利用AI理解环境",
    "机器视觉在工业机器人中的应用",
    "AI在智能制造中的作用",
    "自动驾驶系统中的人工智能技术",
    "无人机与人工智能技术结合",
    "具身智能的基本概念",
    "具身智能与传统机器人的区别",
    "AI在智能家居中的应用",
    "人工智能与物联网的结合",
    "边缘人工智能的发展",
    "AI芯片的基本工作原理",
    "GPU在人工智能计算中的作用",
    "人工智能算力基础设施的发展",

    # 行业与商业应用
    "人工智能在医疗行业的应用",
    "AI在教育行业中的应用",
    "人工智能在金融领域的应用",
    "AI在电商行业中的应用",
    "AI在制造业中的应用",
    "人工智能在农业领域的应用",
    "AI在物流行业中的应用",
    "人工智能在传媒行业的应用",
    "AI技术如何改变传统企业运营",
    "中小企业如何开始使用人工智能",
    "企业引入AI系统需要哪些准备",
    "人工智能产品商业化的关键因素",
    "AI服务平台的商业模式",
    "人工智能应用落地面临的挑战",
    "AI技术对未来就业结构的影响",

    # 安全与技术问题
    "人工智能数据隐私保护",
    "AI生成内容的版权问题",
    "人工智能模型安全风险",
    "大模型提示词注入问题",
    "AI系统的数据安全管理",
    "人工智能生成内容的真实性判断",
    "企业使用AI工具的安全注意事项",
    "AI模型训练数据的质量问题",
    "人工智能算法偏见问题",
    "AI系统部署中的成本控制",

    # 实践与教程
    "如何选择适合自己的AI工具",
    "普通电脑运行AI模型需要什么配置",
    "如何搭建本地AI知识库",
    "如何使用API接入人工智能模型",
    "如何设计一个AI自动化工作流",
    "如何让AI辅助完成日常开发任务",
    "如何建立自己的AI应用系统",
    "AI应用开发需要掌握哪些技术",
    "如何测试人工智能模型的效果",
    "如何降低AI应用的调用成本",
    "如何为AI应用设计数据接口",
    "如何将大模型接入网站",
    "如何搭建一个简单的AI问答系统",
    "如何使用AI处理大量文本资料",
    "如何评估AI工具是否适合业务需求"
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
        "- " + str(x)
        for x in recent_titles
    ) or "暂无历史标题"

    recent_topics_text = "\n".join(
        "- " + str(x)
        for x in recent_topics
    ) or "暂无历史选题"

    return f"""
你是一名长期从事人工智能、软件开发和科技产业研究的中文科技编辑。

你负责为「智域科技」撰写原创科技文章。

网站定位：
智域科技专注人工智能、大语言模型、AI智能体、AI编程、
AI绘图、AI视频、机器人、自动化、软件开发及科技应用。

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

1. 围绕本次主题展开，不能写成泛泛而谈的人工智能介绍。
2. 必须有实际信息量，解释技术、应用、流程或问题。
3. 根据主题选择合适的内容结构，不要机械地重复固定章节。
4. 每篇文章必须有自己的分析重点。
5. 可以使用具体场景、技术原理、操作思路和应用案例。
6. 不要为了凑字数重复表达同一个观点。
7. 不能编造实验数据、调查结果、官方公告、企业案例或引用来源。
8. 不确定的技术细节应谨慎表述，不要伪造事实。
9. 不要把尚未证实的技术趋势写成已经实现的事实。
10. 文章应符合中文读者的阅读习惯。

二、文章差异化要求

下面是近期已经使用过的标题，禁止直接重复：

{recent_titles_text}

下面是近期已经使用过的选题，尽量避免再次采用相同角度：

{recent_topics_text}

特别注意：

- 不要每篇都使用“随着人工智能的发展”开头。
- 不要每篇都采用“什么是、优势、应用、总结”的固定结构。
- 不要每篇都使用相同数量的章节。
- 不要重复堆砌“人工智能、智能化、数字化”等关键词。
- 不要写成搜索引擎关键词拼接文章。
- 标题要根据具体内容自然拟定。
- 同一个技术方向可以继续写，但必须更换具体问题和分析角度。
- 不同文章的开头、段落组织和论述重点应有明显变化。

三、正文格式

正文必须输出 HTML 片段，不要输出完整 HTML 页面。

允许使用：

<h2>章节标题</h2>
<h3>小节标题</h3>
<p>自然段落</p>
<ul>
<li>列表内容</li>
</ul>
<ol>
<li>步骤内容</li>
</ol>
<strong>重点内容</strong>
<blockquote>引用或提示</blockquote>

要求：

- 正文结构清晰。
- 适当使用 h2、h3。
- 每个段落表达一个相对完整的意思。
- 不要输出 Markdown 格式。
- 不要输出 style、script、html、head、body 标签。
- 不要在正文中生成 article-tags 标签，标签由程序统一添加。
- 不要在正文中写虚假的参考资料或虚假链接。
- 不要添加文章之外的编辑说明。

四、SEO要求

标题：
- 简洁、具体、有信息价值。
- 尽量控制在20至35个汉字左右。
- 不要使用夸张标题党。
- 不要在标题中强行堆砌关键词。

描述：
- 用自然语言概括文章内容。
- 尽量控制在60至100个汉字。
- 不要简单重复标题。

关键词：
- 生成4至8个相关关键词。
- 使用中文逗号分隔。
- 必须与文章内容有关。

五、返回格式

只返回合法 JSON，不要添加 Markdown 代码围栏，不要添加解释。

格式必须为：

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
    print("智域科技：开始生成文章")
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
                        "你是一名专业的中文人工智能科技编辑。"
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
# 十八、保存文章到本地
# ============================================================

def save_article(article):

    os.makedirs(
        OUTPUT_DIR,
        exist_ok=True
    )

    filename = (
        datetime.now().strftime("%Y%m%d_%H%M%S")
        + "_"
        + str(random.randint(1000, 9999))
        + ".json"
    )

    filepath = os.path.join(
        OUTPUT_DIR,
        filename
    )

    with open(
        filepath,
        "w",
        encoding="utf-8"
    ) as f:

        json.dump(
            article,
            f,
            ensure_ascii=False,
            indent=2
        )

    print("\n文章已保存：", filepath)

    return filepath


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
    print("智域科技 - AI 文章生成结果")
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