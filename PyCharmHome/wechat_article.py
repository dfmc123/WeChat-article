from wechat_article_parser import parse
from datetime import datetime
import json
import re
import os

def tighten_line_spacing(text: str, keep_blank_line: bool = False) -> str:
    """压缩正文行距。
    keep_blank_line=False：段落之间不留空行，\n\n -> \n
    keep_blank_line=True ：最多保留一个空行，3个以上换行 -> 2个换行
    """
    if not text:
        return text

    text = text.replace("\r\n", "\n").replace("\r", "\n")

    if keep_blank_line:
        text = re.sub(r"\n{3,}", "\n\n", text)
    else:
        text = re.sub(r"\n\s*\n+", "\n", text)

    return text

def fetch_single_article(url: str, save_path: str = None):
    """
    解析单篇公众号文章。
    url: https://mp.weixin.qq.com/s/xxxxx 形式的文章链接
    save_path: 可选，保存为 JSON 文件的路径
    """
    result = parse(url, timeout=30)  # 超时设长一点，微信页面加载不稳定
    content_md = result.article_markdown or ""

    # 如果保存的 Markdown 也想减少行距
    content_md = tighten_line_spacing(content_md, keep_blank_line=False)



    article = {
        "title": result.article_title,
        "account": result.mp_name,
        "publish_time": (
            datetime.fromtimestamp(result.article_publish_time).strftime(
                "%Y-%m-%d %H:%M"
            )
            if result.article_publish_time else None
        ),
        "description": result.article_description,
        "content_markdown": content_md,
        "images": result.images,
        "display_type": str(result.article_display_type),
        "source_url": url,
    }

    print(f"标题: {article['title']}")
    print(f"公众号: {article['account']}")
    print(f"发布时间: {article['publish_time']}")
    print(f"正文长度: {len(content_md)} 字符")
    print("--- 正文 ---")
    print(content_md[:200000000000000000000000000000])

    if save_path:
        with open(save_path, "w", encoding="utf-8") as f:
            json.dump(article, f, ensure_ascii=False, indent=2)
        print(f"\n已保存到 {save_path}")

    return article



while True:
    if __name__ == "__main__":
        URL = input("公众号文章链接>>>")
        url = URL

        # 提取域名
        protocol, separator, domain = url.partition("://")
        domain = domain.split("/")[0]  # "www.example.com"
        if domain != "mp.weixin.qq.com":
            print("错误的公众号链接")
            continue
        fetch_single_article(URL)