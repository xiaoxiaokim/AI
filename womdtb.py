
import os
import re
import json
import random
import requests

from datetime import datetime
from zoneinfo import ZoneInfo
from groq import Groq


# ============================================================
# 一、网站配置
# ============================================================

SITE_NAME = "数码前沿"
SITE_DOMAIN = "womdtb.cn"

API_URL = "https://womdtb.cn/api/article.php"

# GitHub Secrets
GROQ_API_KEY = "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"
API_KEY = "123456lll"

MODEL = "openai/gpt-oss-120b"

# True：自动发布
# False：只生成，不发布
AUTO_PUBLISH = True

API_TIMEOUT = 60

HISTORY_FILE = "womdtb_history.json"

CHINA_TZ = ZoneInfo("Asia/Shanghai")


# ============================================================
# 二、AI 客户端
# ============================================================

if not GROQ_API_KEY:
    raise RuntimeError("没有找到 GROQ_API_KEY，请检查 GitHub Secrets。")

if AUTO_PUBLISH and not API_KEY:
    raise RuntimeError("没有找到 ARTICLE_API_KEY，请检查 GitHub Secrets。")

client = Groq(api_key=GROQ_API_KEY)


# ============================================================
# 三、TAG 标签库
# ============================================================

tag_library = [
    "数码科技",
    "电脑硬件",
    "手机数码",
    "科技资讯",
    "软件应用",
    "操作系统",
    "Windows教程",
    "苹果设备",
    "安卓手机",
    "处理器",
    "显卡",
    "主板",
    "内存",
    "固态硬盘",
    "电脑装机",
    "外设产品",
    "网络技术",
    "路由器",
    "智能设备",
    "数码评测",
    "选购指南",
    "系统优化",
    "办公软件",
    "实用工具",
    "科技创新",
    "移动互联网",
    "人工智能",
    "消费电子",
    "硬件知识",
    "电脑技巧"
]


# ============================================================
# 四、选题方向
# ============================================================

topic_directions = [
    "电脑硬件与装机：处理器、显卡、主板、内存、固态硬盘、散热、电源和电脑配置",
    "手机与移动数码：手机使用体验、系统功能、影像、续航、屏幕、平板和智能穿戴",
    "软件应用与效率工具：常用软件、办公工具、文件管理、浏览器和实用软件技巧",
    "操作系统与电脑教程：Windows、macOS、Linux 设置、维护、故障排查和使用方法",
    "网络与智能设备：家庭网络、Wi-Fi、路由器、NAS、蓝牙和智能家居",
    "数码产品选购：不同预算、使用场景下的配置思路、参数理解和选购注意事项",
    "科技原理与知识：硬件技术、接口协议、存储技术、显示技术和通信技术",
    "数码维护与故障处理：电脑变慢、存储空间不足、网络异常、设备连接和常见故障",
    "电脑使用技巧：系统快捷操作、文件整理、桌面管理、性能优化和日常维护",
    "消费电子发展：智能手机、笔记本电脑、平板电脑和智能设备的技术变化"
]


# ============================================================
# 五、文章切入角度
# ============================================================

angles = [
    "从普通用户实际使用场景切入，解释问题和解决办法",
    "从技术原理切入，用通俗语言解释关键知识",
    "围绕常见误区展开，说明容易忽略的细节",
    "从选购决策切入，比较不同方案适合的人群和场景",
    "从实际操作流程切入，给出清晰、可执行的步骤",
    "从性能、体验和成本之间的取舍切入",
    "从日常使用中容易遇到的问题展开分析",
    "从产品技术变化对普通用户的影响展开"
]


# ============================================================
# 六、文章写作风格
# ============================================================

styles = [
    "实用教程型：问题引入、原因分析、操作步骤、注意事项、总结",
    "知识科普型：现象引入、基础原理、关键差异、应用场景、总结",
    "选购分析型：需求分析、核心参数、方案比较、适用人群、建议",
    "经验分享型：使用场景、遇到的问题、处理过程、经验总结",
    "技术观察型：背景介绍、技术变化、实际影响、发展方向、总结",
    "问题解答型：提出问题、分析原因、解决方法、补充说明"
]


# ============================================================
# 七、开篇方式
# ============================================================

openings = [
    "从一个用户经常遇到的具体问题开篇",
    "从一个容易被忽略的数码细节开篇",
    "先提出一个常见疑问，再逐步解释",
    "从实际使用场景切入，不写空泛的行业套话",
    "先说明读者能从本文解决什么问题",
    "从一个常见的错误操作或使用误区开篇"
]


# ============================================================
# 八、历史记录
# ============================================================

def load_history():

    if not os.path.exists(HISTORY_FILE):
        return {
            "titles": [],
            "topics": []
        }

    try:

        with open(
            HISTORY_FILE,
            "r",
            encoding="utf-8"
        ) as f:

            data = json.load(f)

        if not isinstance(data, dict):
            return {
                "titles": [],
                "topics": []
            }

        data.setdefault("titles", [])
        data.setdefault("topics", [])

        return data

    except Exception:

        return {
            "titles": [],
            "topics": []
        }


def save_history(history):

    temp_file = HISTORY_FILE + ".tmp"

    with open(
        temp_file,
        "w",
        encoding="utf-8"
    ) as f:

        json.dump(
            history,
            f,
            ensure_ascii=False,
            indent=2
        )

    os.replace(
        temp_file,
        HISTORY_FILE
    )


# ============================================================
# 九、标题重复检查
# ============================================================

def title_exists(title, history):

    title_clean = re.sub(
        r"\s+",
        "",
        str(title)
    ).lower()

    for old_title in history.get("titles", []):

        old_clean = re.sub(
            r"\s+",
            "",
            str(old_title)
        ).lower()

        if title_clean == old_clean:
            return True

        if len(title_clean) >= 12 and len(old_clean) >= 12:

            if (
                title_clean in old_clean
                or old_clean in title_clean
            ):
                return True

    return False


# ============================================================
# 十、随机选择选题
# ============================================================

def choose_topic(history):

    recent_topics = [
        item.get("topic", "")
        for item in history.get("topics", [])[-12:]
        if isinstance(item, dict)
    ]

    candidates = [
        topic
        for topic in topic_directions
        if topic not in recent_topics
    ]

    if not candidates:
        candidates = topic_directions[:]

    return random.choice(candidates)


# ============================================================
# 十一、解析 AI JSON
# ============================================================

def parse_json_response(raw_text):

    text = (raw_text or "").strip()

    text = re.sub(
        r"^```(?:json)?\s*",
        "",
        text,
        flags=re.IGNORECASE
    )

    text = re.sub(
        r"\s*```$",
        "",
        text
    )

    start = text.find("{")
    end = text.rfind("}")

    if start == -1 or end == -1 or end <= start:
        raise ValueError("AI 返回内容中没有找到完整 JSON。")

    data = json.loads(
        text[start:end + 1]
    )

    if not isinstance(data, dict):
        raise ValueError("AI 返回的数据不是 JSON 对象。")

    return data


# ============================================================
# 十二、检查文章
# ============================================================

def validate_article(article):

    required = [
        "title",
        "description",
        "keywords",
        "content"
    ]

    for key in required:

        if (
            not isinstance(article.get(key), str)
            or not article[key].strip()
        ):
            raise ValueError(
                f"文章字段缺失或为空：{key}"
            )

    article["title"] = article["title"].strip()
    article["description"] = article["description"].strip()
    article["keywords"] = article["keywords"].strip()
    article["content"] = article["content"].strip()

    if len(article["title"]) > 100:
        raise ValueError("文章标题超过100个字符。")

    if len(article["description"]) > 500:
        raise ValueError("文章摘要过长。")

    if len(article["keywords"]) > 500:
        raise ValueError("文章关键词过长。")

    if len(article["content"]) < 800:
        raise ValueError("文章正文过短，要求至少800个字符。")

    return article


# ============================================================
# 十三、生成文章
# ============================================================

def generate_article(history):

    topic = choose_topic(history)

    angle = random.choice(angles)

    style = random.choice(styles)

    opening = random.choice(openings)

    recent_titles = history.get("titles", [])[-30:]

    recent_titles_text = "\n".join(
        f"- {title}"
        for title in recent_titles
    ) or "暂无历史标题"

    print("\n本次选题：", topic)
    print("切入角度：", angle)
    print("文章结构：", style)
    print("开篇方式：", opening)

    prompt = f"""
你是「数码前沿」网站的中文数码科技编辑。

网站域名：womdtb.cn

网站定位：
电脑硬件、手机数码、软件应用、操作系统、
网络技术、数码产品评测和选购指南。

本次选题方向：
{topic}

切入角度：
{angle}

文章风格与结构：
{style}

开篇方式：
{opening}

写作要求：

1. 写一篇有实际信息价值的中文原创文章。
2. 正文建议1200至1800个汉字。
3. 标题自然明确，符合中文搜索习惯，不要夸张标题党。
4. 正文使用HTML片段，合理使用：
   <h2>、<h3>、<p>、<ul>、<ol>、<li>、<strong>。
5. 内容要有具体解释、实际场景、操作建议或判断依据。
6. 如果写操作教程，步骤必须清楚。
7. 涉及系统设置时，不要编造不存在的菜单或选项。
8. 不要编造产品参数、售价、发布日期、测试数据或官方声明。
9. 不要声称亲自测试过设备。
10. 不要写“本文由AI生成”等字样。
11. 不要加入外部链接、广告、虚构来源。
12. 不要堆砌关键词。
13. 不要为了文章长度反复重复相同内容。
14. 文章必须围绕本次选题展开，不要偏离数码科技领域。
15. 不要复用下面的历史标题，也不要只替换几个词。

历史标题：
{recent_titles_text}

只返回合法JSON，不要使用Markdown代码块。

格式：

{{
  "title": "文章标题",
  "description": "文章摘要",
  "keywords": "关键词1,关键词2,关键词3",
  "content": "完整HTML正文"
}}
"""

    for attempt in range(1, 4):

        print(
            f"\n正在请求 Groq，尝试次数：{attempt}/3"
        )

        response = client.chat.completions.create(

            model=MODEL,

            messages=[
                {
                    "role": "system",
                    "content": (
                        "你是一名专业、严谨的中文数码科技编辑。"
                        "严格遵守要求，只返回合法JSON。"
                    )
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],

            temperature=0.85,

            max_completion_tokens=4500
        )

        raw_text = (
            response.choices[0].message.content or ""
        )

        if not raw_text.strip():

            print("AI 返回内容为空，准备重试。")

            continue

        try:

            article = parse_json_response(raw_text)

            article = validate_article(article)

            if title_exists(
                article["title"],
                history
            ):

                print("检测到历史标题重复，重新生成。")

                continue

            article["_topic"] = topic
            article["_angle"] = angle
            article["_style"] = style

            print("\n文章生成成功！")

            return article

        except Exception as e:

            print(
                "文章解析或检查失败：",
                str(e)
            )

    raise RuntimeError(
        "连续三次生成失败，本次停止发布。"
    )


# ============================================================
# 十四、随机生成 TAG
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
# 十五、生成六位文章编号
# ============================================================

def generate_slug():

    return str(
        random.randint(100000, 999999)
    )


# ============================================================
# 十六、发布文章
# ============================================================

def publish_article(article):

    tags, tag_html = generate_tags()

    slug = generate_slug()

    content = tag_html + article["content"]

    payload = {

        "title": article["title"],

        "slug": slug,

        "description": article["description"],

        "keywords": article["keywords"],

        "content": content,

        "tags": ",".join(tags),

        "author": SITE_NAME,

        "source": SITE_DOMAIN
    }

    headers = {

        "Content-Type": "application/json",

        "X-API-Key": API_KEY
    }

    print("\n正在发布文章：", API_URL)

    response = requests.post(

        API_URL,

        json=payload,

        headers=headers,

        timeout=API_TIMEOUT
    )

    try:

        result = response.json()

    except ValueError:

        raise RuntimeError(
            f"接口返回的不是JSON，HTTP状态码：{response.status_code}"
        )

    if (
        response.status_code not in (200, 201)
        or result.get("code") not in (200, 201)
    ):

        raise RuntimeError(
            "文章发布失败："
            + str(result.get("message", response.text[:500]))
        )

    data = result.get("data") or {}

    print("\n文章发布成功！")

    print(
        "文章ID：",
        data.get("id", "未知")
    )

    print(
        "文章编号：",
        data.get("slug", slug)
    )

    print(
        "访问路径：",
        data.get("url", "未知")
    )

    print(
        "TAG：",
        "、".join(tags)
    )

    return data


# ============================================================
# 十七、显示文章
# ============================================================

def show_article(article):

    print("\n")
    print("=" * 60)

    print("数码前沿 - AI文章生成结果")

    print("=" * 60)

    print("\n标题：")

    print(article["title"])

    print("\n摘要：")

    print(article["description"])

    print("\n关键词：")

    print(article["keywords"])

    print("\n正文长度：")

    print(len(article["content"]))

    print("\n文章正文：\n")

    print(article["content"])

    print("\n")
    print("=" * 60)


# ============================================================
# 十八、主程序
# ============================================================

def main():

    print("=" * 55)

    print(f"{SITE_NAME} 自动文章生成程序")

    print("网站：", SITE_DOMAIN)

    print("模型：", MODEL)

    print("自动发布：", AUTO_PUBLISH)

    print("=" * 55)

    history = load_history()

    article = generate_article(history)

    show_article(article)

    if AUTO_PUBLISH:

        publish_article(article)

    else:

        print("\n当前为测试模式，没有发布文章。")

    # 发布成功或测试生成成功后保存历史
    history.setdefault("titles", []).append(
        article["title"]
    )

    history.setdefault("topics", []).append({

        "topic": article.get("_topic", ""),

        "angle": article.get("_angle", ""),

        "style": article.get("_style", ""),

        "time": datetime.now(
            CHINA_TZ
        ).strftime("%Y-%m-%d %H:%M:%S")
    })

    history["titles"] = history["titles"][-300:]

    history["topics"] = history["topics"][-200:]

    save_history(history)

    print("\n历史记录已保存。")

    print("\n程序执行结束。")


if __name__ == "__main__":

    try:

        main()

    except Exception as e:

        print("\n程序运行失败：", str(e))

        raise
