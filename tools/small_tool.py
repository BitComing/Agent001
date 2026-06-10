import time
import json
import re
import html as _html
import requests


def get_time():
    """获取当前时间"""
    return json.dumps({"time": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime())})


def search(query: str) -> str:
    """
    使用 DuckDuckGo 搜索网页。
    返回每个结果的标题、摘要和 URL。

    :param query: 搜索关键词
    :return: JSON 格式的搜索结果
    """
    if not query or not query.strip():
        return json.dumps({"error": "搜索查询不能为空"}, ensure_ascii=False)

    try:
        search_url = "https://html.duckduckgo.com/html/"
        headers = {
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/120.0.0.0 Safari/537.36"
            )
        }

        response = requests.post(
            search_url,
            data={"q": query.strip()},
            headers=headers,
            timeout=15
        )
        response.raise_for_status()
        html_text = response.text

        # 从 HTML 中提取标题、摘要和 URL
        titles = re.findall(
            r'class="result__a"[^>]*>(.*?)</a>', html_text, re.DOTALL
        )
        snippets = re.findall(
            r'class="result__snippet"[^>]*>(.*?)</a>', html_text, re.DOTALL
        )
        urls = re.findall(
            r'class="result__url"[^>]*>(.*?)</a>', html_text, re.DOTALL
        )

        def clean(text: str) -> str:
            """去除 HTML 标签并解码 HTML 实体"""
            text = re.sub(r'<[^>]+>', '', text).strip()
            return _html.unescape(text)

        results = []
        for i in range(min(len(titles), 10)):
            item = {"title": clean(titles[i])}
            if i < len(snippets):
                item["snippet"] = clean(snippets[i])
            if i < len(urls):
                item["url"] = clean(urls[i])
            results.append(item)

        if not results:
            return json.dumps({
                "query": query,
                "results": [],
                "message": "未找到搜索结果"
            }, ensure_ascii=False)

        return json.dumps({
            "query": query,
            "results": results
        }, ensure_ascii=False)

    except requests.exceptions.Timeout:
        return json.dumps({
            "error": "搜索请求超时",
            "query": query
        }, ensure_ascii=False)
    except requests.exceptions.RequestException as e:
        return json.dumps({
            "error": f"网络请求失败: {e}",
            "query": query
        }, ensure_ascii=False)
    except Exception as e:
        return json.dumps({
            "error": f"搜索失败: {e}",
            "query": query
        }, ensure_ascii=False)