
import os
import re
import json
import random
import hashlib
import requests
from groq import Groq

# ==================================================
# 网站配置
# ==================================================

SITE_NAME = "数码前沿"
SITE_DOMAIN = "womdtb.cn"

API_URL = "https://womdtb.cn/api/article.php"

GROQ_API_KEY = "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"
API_KEY = "123456lll"

MODEL = "openai/gpt-oss-120b"

AUTO_PUBLISH = True

HISTORY_FILE = "womdtb_history.json"

AUTHOR = "数码前沿编辑部"
SOURCE = "数码前沿"

# ==================================================
# 初始化
# ==================================================

if not GROQ_API_KEY:
    raise RuntimeError("缺少 GROQ_API_KEY 环境变量")

if not API_KEY:
    raise RuntimeError("缺少 ARTICLE_API_KEY 环境变量")

client = Groq(api_key=GROQ_API_KEY)

# ==================================================
# 历史记录
# ==================================================

def load_history():
    if not os.path.exists(HISTORY_FILE):
        return {"titles": []}

    try:
        with open(HISTORY_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)

        if not isinstance(data, dict):
            return {"titles": []}

        if "titles" not in data:
            data["titles"] = []

        return data

    except Exception:
        return {"titles": []}


def save_history(history):
    temp_file = HISTORY_FILE + ".tmp"

    with open(temp_file, "w", encoding="utf-8") as f:
        json.dump(history, f, ensure_ascii=False, indent=2)

    os.replace(temp_file, HISTORY_FILE)


# ==================================================
# 数码科技主题库
# ==================================================

TOPICS = [
    "人工智能技术的发展与实际应用",
    "AI大模型给普通用户带来的变化",
    "人工智能如何改变办公方式",
    "AI智能助手的未来发展趋势",
    "人工智能在教育领域的应用",
    "人工智能在医疗行业的应用",
    "AI编程工具的发展与应用",
    "本地部署大语言模型的优势",
    "开源人工智能模型的发展",
    "人工智能生成内容的技术变化",

    "Windows系统使用技巧",
    "Windows系统常见问题解决方法",
    "Windows系统性能优化方法",
    "Windows系统更新需要注意的问题",
    "Windows电脑运行缓慢的原因",
    "Windows系统安全设置技巧",
    "Windows电脑磁盘空间清理方法",
    "Windows系统驱动管理技巧",
    "Windows电脑开机速度优化",
    "Windows系统实用快捷键",

    "Linux系统入门与日常使用",
    "Linux服务器安全配置",
    "Linux系统常用命令介绍",
    "Linux服务器运行维护技巧",
    "Linux系统与Windows系统的区别",
    "Ubuntu系统使用经验",
    "Debian服务器管理技巧",
    "Linux系统软件安装方法",

    "智能手机处理器发展趋势",
    "手机运行内存对使用体验的影响",
    "手机存储空间不足的解决方法",
    "手机电池续航能力影响因素",
    "手机系统更新是否值得安装",
    "安卓手机实用功能介绍",
    "手机拍照技术的发展",
    "智能手机屏幕技术变化",
    "手机散热技术的发展",
    "手机日常保养技巧",

    "电脑CPU性能与选购知识",
    "显卡性能对游戏体验的影响",
    "电脑内存容量如何选择",
    "固态硬盘与机械硬盘的区别",
    "电脑电源选购需要注意什么",
    "笔记本电脑选购指南",
    "台式电脑配置搭配技巧",
    "电脑散热系统如何选择",
    "电脑硬件升级注意事项",
    "电脑性能测试方法",

    "家庭网络速度优化方法",
    "路由器选购需要注意的问题",
    "WiFi信号不稳定的原因",
    "无线网络安全设置技巧",
    "千兆网络和百兆网络的区别",
    "家庭网络设备如何布局",
    "DNS设置对网络访问的影响",
    "网络延迟过高的解决方法",
    "宽带网络常见故障排查",
    "家庭网络安全防护技巧",

    "浏览器安全与隐私保护",
    "浏览器插件的实用功能",
    "网页加载速度优化方法",
    "网站访问异常的常见原因",
    "云存储服务的发展趋势",
    "数据备份的重要性",
    "个人电脑数据安全保护",
    "文件管理软件使用技巧",
    "办公软件效率提升方法",
    "PDF文件处理实用技巧",

    "软件开发行业的发展变化",
    "Python语言在自动化中的应用",
    "PHP网站开发技术介绍",
    "JavaScript前端技术发展",
    "HTML5网页开发实用技巧",
    "数据库性能优化基础",
    "MySQL数据库常见问题",
    "网站服务器配置与维护",
    "网站访问速度优化方法",
    "网站安全防护基础知识",

    "云计算技术的发展趋势",
    "云服务器与传统服务器的区别",
    "虚拟化技术的应用场景",
    "Docker容器技术入门",
    "网络安全技术发展趋势",
    "个人信息保护的重要性",
    "数据中心基础设施发展",
    "边缘计算技术应用",
    "物联网设备发展趋势",
    "智能家居技术发展",

    "机械键盘选购知识",
    "电脑显示器参数如何选择",
    "无线鼠标使用体验分析",
    "移动硬盘选购注意事项",
    "NAS网络存储设备介绍",
    "家庭打印设备选购指南",
    "电脑摄像头使用技巧",
    "蓝牙耳机技术发展",
    "智能手表功能发展",
    "移动电源选购注意事项",

    "普通用户如何选择电脑",
    "新手购买笔记本电脑需要注意什么",
    "旧电脑是否值得升级",
    "电脑日常维护有哪些技巧",
    "手机和电脑如何高效协同",
    "数字设备如何保护个人隐私",
    "科技产品更新换代的趋势",
    "数码设备使用寿命如何延长",
    "科技行业未来发展方向",
    "数字化生活正在发生哪些变化"
]

# ==================================================
# TAG 标签库
# ==================================================

TAG_LIBRARY = [
    "数码科技",
    "科技资讯",
    "人工智能",
    "AI技术",
    "电脑知识",
    "手机技巧",
    "软件应用",
    "Windows",
    "Linux",
    "网络技术",
    "互联网",
    "电脑硬件",
    "智能设备",
    "科技发展",
    "系统优化",
    "网络安全",
    "云计算",
    "软件开发",
    "硬件评测",
    "使用技巧",
    "技术分享",
    "数码产品",
    "办公技巧",
    "服务器技术",
    "数据安全"
]


# ==================================================
# 随机文章风格
# ==================================================

ARTICLE_STYLES = [
    "采用科技资讯分析风格，从行业变化和技术趋势展开。",
    "采用实用经验分享风格，重点介绍实际使用场景。",
    "采用技术科普风格，用普通用户容易理解的语言解释原理。",
    "采用问题分析风格，从常见问题出发逐步展开。",
    "采用深度观察风格，分析技术变化背后的原因。",
    "采用使用指南风格，提供清晰、实用的操作建议。",
    "采用对比分析风格，介绍不同技术或产品之间的差异。",
    "采用行业观察风格，分析相关领域的发展方向。",
    "采用知识讲解风格，介绍技术原理和应用价值。",
    "采用经验总结风格，归纳常见误区和注意事项。"
]


ARTICLE_STRUCTURES = [
    "使用自然段落展开，适当设置小标题。",
    "采用引言、问题分析、解决思路、总结的结构。",
    "采用多个小标题分段讲解，不要使用固定模板。",
    "从实际应用场景切入，再逐步介绍相关技术。",
    "先介绍背景，再分析问题，最后给出实用建议。",
    "围绕核心主题展开，穿插具体例子和使用场景。",
    "采用知识点逐层展开的方式，保持内容连贯。",
    "从技术发展、实际应用和未来趋势三个方面展开。"
]


# ==================================================
# 随机选择主题
# ==================================================

def choose_topic(history):
    used_topics = history.get("topics", [])

    available = [
        topic for topic in TOPICS
        if topic not in used_topics
    ]

    if not available:
        history["topics"] = []
        available = TOPICS[:]

    topic = random.choice(available)

    history.setdefault("topics", []).append(topic)

    # 只保留最近使用的100个主题
    history["topics"] = history["topics"][-100:]

    return topic


# ==================================================
# AI生成文章
# ==================================================

def generate_article(topic, history):

    used_titles = history.get("titles", [])[-100:]

    style = random.choice(ARTICLE_STYLES)
    structure = random.choice(ARTICLE_STRUCTURES)

    min_length = random.randint(1000, 1600)
    max_length = random.randint(1000, 1500)

    prompt = f"""
你是一名专业的数码科技网站编辑，负责为中文科技网站《数码前沿》撰写原创文章。

网站名称：数码前沿
网站定位：数码科技、人工智能、电脑硬件、手机、软件、互联网、网络技术、操作系统、科技行业。

本次核心主题：
{topic}

文章写作风格：
{style}

文章结构要求：
{structure}

具体要求：

1. 围绕核心主题写作，不要偏离主题。
2. 文章必须具有实际信息价值，不能只是泛泛而谈。
3. 使用自然、流畅的中文表达。
4. 不要使用夸张标题，不要刻意制造焦虑。
5. 不要编造具体产品参数、测试数据、新闻事件或官方消息。
6. 不要声称进行了实际上没有进行的测试。
7. 避免重复表达，同一个观点不要反复解释。
8. 文章要有清晰的逻辑和合理的段落。
9. 可以根据内容使用多个小标题，但不要每篇文章都采用完全相同的结构。
10. 结尾自然总结，不要使用机械化的套话。
11. 正文建议控制在{min_length}至{max_length}个中文字符左右。
12. 文章要适合普通互联网用户阅读，同时具备一定专业性。
13. 不要在文章中提及AI生成、提示词或写作任务。
14. 不要添加虚构的作者采访、用户评价或调查结果。
15. 不要输出Markdown代码围栏。

历史文章标题，禁止重复或高度相似：
{json.dumps(used_titles[-30:], ensure_ascii=False)}

请直接返回JSON对象，格式如下：

{{
    "title": "文章标题",
    "description": "文章简介，约80至120字",
    "keywords": "关键词1,关键词2,关键词3",
    "content": "完整HTML正文"
}}

正文HTML要求：
- 使用<h2>作为主要小标题。
- 使用<h3>作为必要的次级小标题。
- 普通段落使用<p>。
- 必要时可以使用<ul><li>列表。
- 可以使用<strong>强调重要内容。
- 不要输出<html>、<head>、<body>标签。
- 不要添加文章标题，因为标题会单独显示。
- 不要在正文中添加TAG标签。
- 不要添加外部链接。
- 不要添加图片占位符。
- 不要输出文章简介和关键词。
- 只返回合法JSON，不要添加任何解释。
"""

    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": "你是一名专业的中文数码科技编辑，擅长撰写原创、准确、有实用价值的科技文章。"
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.85,
        max_completion_tokens=6000
    )

    result = response.choices[0].message.content.strip()

    # 清理可能出现的Markdown代码围栏
    result = re.sub(r"^```(?:json)?\s*", "", result)
    result = re.sub(r"\s*```$", "", result)

    article = json.loads(result)

    required_fields = [
        "title",
        "description",
        "keywords",
        "content"
    ]

    for field in required_fields:
        if not article.get(field):
            raise ValueError(f"AI生成文章缺少字段：{field}")

    article["title"] = article["title"].strip()
    article["description"] = article["description"].strip()
    article["keywords"] = article["keywords"].strip()
    article["content"] = article["content"].strip()

    return article


# ==================================================
# 标题重复检查
# ==================================================

def normalize_title(title):
    return re.sub(r"[\s，。！？、：；,.!?;:'\"“”‘’（）()【】\[\]《》<>]", "", title).lower()


def is_duplicate_title(title, history):

    normalized = normalize_title(title)

    for old_title in history.get("titles", []):
        old_normalized = normalize_title(old_title)

        if normalized == old_normalized:
            return True

        if len(normalized) >= 12 and len(old_normalized) >= 12:
            if normalized in old_normalized or old_normalized in normalized:
                return True

    return False


# ==================================================
# 随机生成 TAG
# ==================================================

def generate_tags():

    count = random.randint(1, 3)

    selected = random.sample(
        TAG_LIBRARY,
        min(count, len(TAG_LIBRARY))
    )

    return selected


# ==================================================
# 六位随机文章编号
# ==================================================

def generate_slug():

    return str(random.randint(100000, 999999))


# ==================================================
# 发布文章
# ==================================================

def publish_article(article, slug, tags):

    # 将TAG作为正文末尾的标签展示
    tag_html = (
        '<div class="article-tags">'
        + "".join(
            f'<span>{tag}</span>'
            for tag in tags
        )
        + '</div>'
    )

    content = article["content"] + "\n" + tag_html

    payload = {
        "title": article["title"],
        "slug": slug,
        "description": article["description"],
        "keywords": article["keywords"][:500],
        "content": content,
        "tags": ",".join(tags)[:255],
        "author": AUTHOR,
        "source": SOURCE
    }

    headers = {
        "Content-Type": "application/json",
        "X-API-Key": API_KEY
    }

    response = requests.post(
        API_URL,
        json=payload,
        headers=headers,
        timeout=60
    )

    print("接口状态码：", response.status_code)
    print("接口返回：", response.text)

    response.raise_for_status()

    try:
        result = response.json()
    except ValueError:
        raise RuntimeError("文章接口返回的不是合法JSON")

    if isinstance(result, dict):
        if result.get("success") is False:
            raise RuntimeError(
                result.get("message", "文章发布失败")
            )

        if result.get("code") not in (None, 0, 200, 201, "200", "201"):
            raise RuntimeError(
                result.get("message", "文章发布失败")
            )

    return result


# ==================================================
# 主程序
# ==================================================

def main():

    print("=" * 50)
    print(f"开始运行：{SITE_NAME}")
    print(f"网站域名：{SITE_DOMAIN}")
    print("=" * 50)

    history = load_history()

    # 最多尝试5次，避免标题重复
    article = None
    topic = None

    for attempt in range(1, 6):

        print(f"\n第 {attempt} 次生成文章")

        topic = choose_topic(history)

        print("本次主题：", topic)

        article = generate_article(topic, history)

        print("\n生成标题：")
        print(article["title"])

        print("\n文章简介：")
        print(article["description"])

        if not is_duplicate_title(article["title"], history):
            break

        print("检测到重复标题，重新生成……")
        article = None

    if article is None:
        raise RuntimeError("连续5次生成重复标题，停止发布")

    # 随机标签
    tags = generate_tags()

    print("\n文章标签：")
    print(tags)

    # 六位随机编号
    slug = generate_slug()

    print("\n文章编号：")
    print(slug)

    # 测试模式
    if not AUTO_PUBLISH:

        print("\n当前为测试模式，不发布文章")
        print(json.dumps(article, ensure_ascii=False, indent=2))

        return

    # 发布文章
    print("\n开始提交文章……")

    result = publish_article(
        article,
        slug,
        tags
    )

    print("\n文章发布成功！")
    print("文章标题：", article["title"])
    print("文章编号：", slug)
    print("文章地址：", f"https://{SITE_DOMAIN}/article/{slug}.html")

    # 只有发布成功后才记录标题
    history.setdefault("titles", []).append(article["title"])
    history["titles"] = history["titles"][-200:]

    save_history(history)

    print("\n历史记录已更新")
    print("=" * 50)


# ==================================================
# 程序入口
# ==================================================

if __name__ == "__main__":

    try:
        main()

    except Exception as e:
        print("\n程序运行失败：")
        print(str(e))
        raise
