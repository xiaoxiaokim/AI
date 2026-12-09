
import os
import re
import json
import random
import time
import html
import requests

from datetime import datetime
from groq import Groq


# ==================================================
# 网站配置
# ==================================================

SITE_NAME = "数创建站"
SITE_DOMAIN = "scjutuan.cn"

API_URL = "https://scjutuan.cn/api/article.php"
ARTICLE_API_KEY = os.getenv("ARTICLE_API_KEY", "123456lll")

GROQ_API_KEY = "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"

MODEL = "openai/gpt-oss-120b"

AUTO_PUBLISH = True

HISTORY_FILE = "scjutuan_history.json"
OUTPUT_DIR = "scjutuan_generated"

os.makedirs(OUTPUT_DIR, exist_ok=True)


# ==================================================
# Groq 客户端
# ==================================================

if not GROQ_API_KEY:
    raise RuntimeError("没有设置 GROQ_API_KEY 环境变量")

client = Groq(api_key=GROQ_API_KEY)


# ==================================================
# 网站选题库
# ==================================================

TOPICS = [
    "企业网站建设需要考虑哪些核心问题",
    "公司官方网站制作的完整流程",
    "中小企业如何选择适合自己的网站建设方案",
    "企业网站设计如何体现品牌形象",
    "网站建设前需要准备哪些资料",
    "企业官网首页应该包含哪些内容",
    "网站栏目结构应该如何规划",
    "企业网站建设预算应该如何安排",
    "响应式网站设计有哪些实际优势",
    "移动端网站建设需要注意哪些细节",
    "网站页面布局如何提升用户体验",
    "网页设计中的色彩搭配与视觉层次",
    "网站导航设计如何帮助用户快速找到信息",
    "企业网站图片应该如何优化",
    "网站字体和排版如何影响阅读体验",
    "WordPress 建站适合哪些类型的网站",
    "WordPress 企业网站制作的基本步骤",
    "WordPress 网站主题应该如何选择",
    "WordPress 网站插件安装需要注意什么",
    "WordPress 网站速度优化方法",
    "PHP 网站开发的基本流程",
    "PHP 网站后台管理系统如何设计",
    "HTML5 在现代网站建设中的应用",
    "CSS3 如何实现更加灵活的网页布局",
    "JavaScript 在网站交互设计中的作用",
    "网站前后端开发分别负责什么",
    "网站数据库设计需要考虑哪些问题",
    "网站表单功能如何设计得更加合理",
    "网站搜索功能的实现思路",
    "企业网站后台管理功能如何规划",
    "网站改版前需要做好哪些准备",
    "老旧企业网站改版有哪些注意事项",
    "网站迁移服务器时需要注意什么",
    "网站域名选择有哪些基本原则",
    "网站服务器应该如何选择",
    "网站部署上线前需要检查哪些内容",
    "网站 HTTPS 证书配置的基本知识",
    "网站访问速度慢可能有哪些原因",
    "网站图片压缩与加载优化方法",
    "网站 CSS 和 JavaScript 文件优化",
    "网站缓存机制对访问速度的影响",
    "网站安全防护需要关注哪些方面",
    "网站后台登录安全应该如何加强",
    "网站数据备份为什么很重要",
    "网站出现异常访问时如何排查",
    "企业网站日常维护包括哪些工作",
    "网站内容更新应该如何安排",
    "网站死链检查与处理方法",
    "网站 SEO 基础结构如何规划",
    "网站标题和描述应该如何设置",
    "网站 URL 结构如何设计更合理",
    "网站内链布局需要注意什么",
    "网站图片 ALT 属性有什么作用",
    "网站移动端适配常见问题",
    "网站无障碍设计有哪些基础要求",
    "企业网站如何展示产品和服务",
    "网站案例展示页面应该如何制作",
    "网站联系方式页面如何设计",
    "网站建设完成后还需要做什么",
    "定制网站与模板网站有什么区别",
    "企业网站应该选择定制开发还是模板",
    "网站建设公司应该如何选择",
    "网站开发项目如何进行需求沟通",
    "网站开发周期受到哪些因素影响",
    "网站设计稿如何转化为网页",
    "网站测试阶段需要检查哪些项目",
    "网站兼容性测试应该如何进行",
    "网站访问统计工具有哪些用途",
    "网站日志分析可以发现哪些问题",
    "网站前端代码维护需要注意什么",
    "网站程序升级前应该做哪些准备",
    "网站长期运营为什么需要定期维护",
]


# ==================================================
# 文章写作角度
# ==================================================

ANGLES = [
    "从实际建站需求出发进行分析",
    "从初学者容易遇到的问题切入",
    "从企业经营者的角度展开说明",
    "从技术实现过程进行讲解",
    "从常见错误和解决办法展开",
    "从网站用户体验角度进行分析",
    "从成本、效率和维护角度进行比较",
    "从项目实施流程进行梳理",
    "从实际应用场景展开讨论",
    "从网站长期运营角度进行分析",
    "从设计与开发协作角度进行说明",
    "从网站性能和安全角度展开",
    "从常见需求变化进行分析",
    "从实际操作步骤进行讲解",
    "从行业发展和技术变化进行讨论",
]


# ==================================================
# 文章结构
# ==================================================

STRUCTURES = [
    "问题引入、原因分析、解决思路、实践建议、总结",
    "背景介绍、核心知识、实施步骤、注意事项、总结",
    "实际场景、常见问题、解决方案、优化方向",
    "需求分析、方案规划、开发实施、测试维护",
    "概念解释、应用场景、操作方法、常见误区",
    "现状分析、关键因素、具体方法、后续建议",
    "用户需求、设计思路、技术实现、体验优化",
    "基础介绍、重点拆解、案例场景、实用建议",
    "现象描述、问题定位、处理步骤、预防方法",
    "建设目标、功能规划、技术选择、上线准备",
]


# ==================================================
# 开篇方式
# ==================================================

OPENINGS = [
    "从一个常见的网站建设问题开始",
    "从企业实际使用网站的需求开始",
    "先解释这个问题为什么值得关注",
    "从网站开发过程中容易忽略的细节开始",
    "结合当前网站技术应用情况展开",
    "从用户访问网站时的真实体验开始",
    "先介绍相关概念，再逐步深入",
    "从一个具体的建站场景切入",
    "围绕网站建设中的实际选择展开",
    "先分析常见误区，再说明正确思路",
]


# ==================================================
# 文章长度
# ==================================================

LENGTHS = [
    "约1200至1600个汉字",
    "约1500至1900个汉字",
    "约1800至2200个汉字",
    "约2000至2400个汉字",
]


# ==================================================
# 历史记录
# ==================================================

def load_history():
    if not os.path.exists(HISTORY_FILE):
        return {
            "titles": [],
            "topics": []
        }

    try:
        with open(HISTORY_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)

        if not isinstance(data, dict):
            raise ValueError("历史文件格式不正确")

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

    with open(temp_file, "w", encoding="utf-8") as f:
        json.dump(history, f, ensure_ascii=False, indent=2)

    os.replace(temp_file, HISTORY_FILE)


# ==================================================
# 选择新选题
# ==================================================

def choose_topic(history):
    old_topics = set(history.get("topics", []))

    available = [
        topic for topic in TOPICS
        if topic not in old_topics
    ]

    if not available:
        history["topics"] = []
        available = TOPICS.copy()

    return random.choice(available)


# ==================================================
# 生成文章提示词
# ==================================================

def build_prompt(topic, history):
    old_titles = history.get("titles", [])[-80:]

    angle = random.choice(ANGLES)
    structure = random.choice(STRUCTURES)
    opening = random.choice(OPENINGS)
    length = random.choice(LENGTHS)

    return f"""
你是一名资深网站建设技术编辑，负责为中文网站《{SITE_NAME}》撰写原创技术文章。

网站主题：
企业网站建设、网页设计、网站开发、WordPress、PHP、前端技术、
网站部署、网站维护、网站性能、安全和SEO基础。

本次文章选题：
{topic}

写作角度：
{angle}

文章结构参考：
{structure}

开篇方式：
{opening}

文章长度：
{length}

写作要求：

1. 使用自然、准确、专业的简体中文。
2. 文章必须紧扣本次选题，不要偏离网站建设主题。
3. 不要写成广告，不要刻意宣传某家公司。
4. 不要虚构客户案例、调查数据、项目经历和具体统计数字。
5. 不要编造软件功能、技术标准或不存在的工具。
6. 文章要有实际内容，不能反复表达同一个意思。
7. 不要使用空洞的套话凑字数。
8. 开头不要使用千篇一律的新闻式表达。
9. 根据选题灵活安排小标题，不要每篇文章使用完全相同的结构。
10. 正文使用HTML格式，合理使用<h2>、<h3>、<p>、<ul>、<li>等标签。
11. 不要输出Markdown代码围栏。
12. 不要在正文中添加网站友情链接或外部推广链接。
13. 不要把文章写成问答列表，除非选题确实适合。
14. 结尾自然总结，不要使用夸张的营销口号。
15. 不要提及AI生成、模型、提示词等内容。

标题要求：
- 简洁、准确，符合中文搜索用户的阅读习惯。
- 不要堆砌关键词。
- 不要使用夸张标题党。
- 不要与以下历史标题重复：

{json.dumps(old_titles, ensure_ascii=False)}

关键词要求：
- 提取3至6个与文章直接相关的关键词。
- 使用中文逗号分隔。

请严格返回JSON对象，不要输出其他文字：

{{
  "title": "文章标题",
  "description": "文章摘要，约60至100个汉字",
  "keywords": "关键词1,关键词2,关键词3",
  "content": "完整HTML文章正文"
}}
"""


# ==================================================
# 调用 GPT-OSS 120B
# ==================================================

def generate_article(topic, history):

    prompt = build_prompt(topic, history)

    for attempt in range(3):

        try:
            print(f"正在调用 {MODEL} 生成文章，第 {attempt + 1} 次尝试...")

            completion = client.chat.completions.create(
                model=MODEL,
                messages=[
                    {
                        "role": "system",
                        "content": "你是一名专业的中文网站建设技术编辑。严格按照用户要求返回JSON。"
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.85,
                max_completion_tokens=4500,
                response_format={"type": "json_object"}
            )

            result = completion.choices[0].message.content

            if not result:
                raise ValueError("模型返回内容为空")

            result = result.strip()

            result = re.sub(
                r"^```(?:json)?\s*|\s*```$",
                "",
                result,
                flags=re.IGNORECASE
            )

            article = json.loads(result)

            required = [
                "title",
                "description",
                "keywords",
                "content"
            ]

            for key in required:
                if not article.get(key):
                    raise ValueError(f"文章缺少字段：{key}")

            article["title"] = article["title"].strip()
            article["description"] = article["description"].strip()
            article["keywords"] = article["keywords"].strip()
            article["content"] = article["content"].strip()

            if len(article["title"]) < 5:
                raise ValueError("标题太短")

            if len(article["content"]) < 800:
                raise ValueError("正文内容太短")

            if article["title"] in history.get("titles", []):
                raise ValueError("标题与历史文章重复")

            return article

        except Exception as e:
            print("生成失败：", str(e))

            if attempt < 2:
                time.sleep(3)

    raise RuntimeError("连续三次生成失败，停止本次任务")


# ==================================================
# 生成随机 TAG
# ==================================================

TAG_POOL = [
    "网站建设",
    "网站设计",
    "网页开发",
    "企业官网",
    "网站制作",
    "响应式设计",
    "WordPress",
    "PHP开发",
    "前端开发",
    "网站优化",
    "网站维护",
    "SEO优化",
    "网站安全",
    "网页设计",
    "网站技术",
    "企业建站",
    "网站开发",
    "移动端适配",
    "网站部署",
    "用户体验",
]


def add_random_tags(content):

    count = random.randint(1, 3)

    tags = random.sample(TAG_POOL, count)

    tag_html = (
        '<div class="article-tags">'
        + "".join(
            f'<a href="/tag/{html.escape(tag)}">{html.escape(tag)}</a>'
            for tag in tags
        )
        + '</div>'
    )

    return tag_html + content, tags


# ==================================================
# 生成六位数字 slug
# ==================================================

def generate_slug():
    return str(random.randint(100000, 999999))



# ==================================================
# 发布文章
# ==================================================

def publish_article(article, slug):

    content, tags = add_random_tags(article["content"])

    payload = {
        "title": article["title"],
        "slug": slug,
        "description": article["description"],
        "keywords": article["keywords"],
        "content": content
    }

    headers = {
        "Content-Type": "application/json",
        "X-API-Key": ARTICLE_API_KEY
    }

    print("\n正在发布文章...")
    print("发布地址：", API_URL)

    response = requests.post(
        API_URL,
        json=payload,
        headers=headers,
        timeout=60
    )

    print("HTTP状态码：", response.status_code)
    print("接口返回：", response.text)

    response.raise_for_status()

    return tags


# ==================================================
# 主程序
# ==================================================

def main():

    print("=" * 55)
    print(f"{SITE_NAME} 自动文章生成程序")
    print(f"网站：{SITE_DOMAIN}")
    print(f"模型：{MODEL}")
    print("=" * 55)

    history = load_history()

    topic = choose_topic(history)

    print("\n本次选题：", topic)

    article = generate_article(topic, history)

    slug = generate_slug()

    print("\n" + "=" * 55)
    print("文章生成成功")
    print("=" * 55)

    print("标题：", article["title"])
    print("摘要：", article["description"])
    print("关键词：", article["keywords"])
    print("Slug：", slug)

    print("\n文章正文：\n")
    print(article["content"])

    if AUTO_PUBLISH:
        tags = publish_article(article, slug)
        print("TAG：", "、".join(tags))
        print("\n发布请求已完成，请检查接口返回结果。")
    else:
        print("\n当前为测试模式，没有发布文章。")

    print("\n任务结束。")


if __name__ == "__main__":
    main()
