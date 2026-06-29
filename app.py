from __future__ import annotations

from flask import Flask, render_template, request
import json
import os
import glob
import math
import re

app = Flask(__name__)
app.config["TEMPLATES_AUTO_RELOAD"] = True

# 网站文件夹路径
BASE_DIR = 'outputWEB_translated/output'

# 每页显示的文章数
ITEMS_PER_PAGE = 20

# 日文报纸语料（与韩文站点在 UI 上区分）
JAPANESE_WEBSITES = frozenset({"kyodo", "mainichi", "nikkei", "sankei", "yahoo"})


def is_japanese_website(website_name: str) -> bool:
    return website_name.lower() in JAPANESE_WEBSITES


def corpus_template_vars(website_name: str) -> dict:
    """列表/详情页模板用：语料类型与原文侧栏标题。"""
    jp = is_japanese_website(website_name)
    return {
        "is_japanese": jp,
        "corpus_badge": "日文语料" if jp else "韩文语料",
        "source_original_label": "日文原文" if jp else "韩文原文",
    }


# 类别名称中文翻译映射
CATEGORY_TRANSLATIONS = {
    '가정-책임': '家庭责任',
    '가정 윤리': '家庭伦理',
    '가정 책임': '家庭责任',
    '개방': '开放',
    '경로 사상': '敬老思想',
    '국가 관념': '国家观念',
    '국민 책임': '国民责任',
    '다문화': '多元文化',
    '사회 관계': '社会关系',
    '아시아 인정': '亚洲认同',
    '안정': '安定',
    '애국': '爱国',
    '역내 공생': '区域内共生',
    '융합': '融合',
    '인과': '因果',
    '인연': '因缘',
    '인정 문화': '认同文化',
    '인정 사회': '认同社会',
    '자비': '慈悲',
    '절제': '节制',
    '정 문화': '正文化',
    '조화': '调和',
    '종교 신앙': '宗教信仰',
    '집단주의': '集体主义',
    '평화': '和平',
    '포용': '包容',
    '협력': '合作',
    '효도': '孝道',
    # joongang 等站点文件名中的英文板块名
    'politics': '政治',
    'money': '财经',
    'money copy': '财经（副本）',
    # 日文站点文件名中的类别片段
    "value": "价值观专题",
    "japanvalue": "日本价值观专题",
}


def get_website_data_root(website_name: str) -> str | None:
    """
    返回该网站 jsonl 所在根目录。
    munhwa：若存在 munhwa/munhwa 且其中有 jsonl 则用子目录，否则用站点根目录（与当前爬取结果一致）。
    """
    root = os.path.join(BASE_DIR, website_name)
    if not os.path.isdir(root):
        return None
    if website_name == 'munhwa':
        nested = os.path.join(root, 'munhwa')
        if os.path.isdir(nested) and glob.glob(os.path.join(nested, '*.jsonl')):
            return nested
    return root


def category_zh(category: str) -> str:
    """类别展示用中文名；未收录则回退原文，便于发现后补进 CATEGORY_TRANSLATIONS。"""
    return CATEGORY_TRANSLATIONS.get(category, category)


# 获取网站的所有类别
def get_website_categories(website_name):
    """从文件名 scraped_articles_{站点}_{类别}.jsonl 提取类别（各站点通用）；joongang 另扫 .json。"""
    data_root = get_website_data_root(website_name)
    if not data_root:
        return []

    categories_set: set[str] = set()

    jsonl_files = glob.glob(os.path.join(data_root, '**', '*.jsonl'), recursive=True)
    
    # 从文件名中提取类别名
    # 格式: scraped_articles_{website}_{category}.jsonl
    pattern = rf'scraped_articles_{website_name}_(.+)\.jsonl'
    for filepath in jsonl_files:
        filename = os.path.basename(filepath)
        match = re.match(pattern, filename)
        if match:
            categories_set.add(match.group(1))

    # joongang 的 JSON 文件也提取类别
    if website_name == 'joongang':
        json_files = glob.glob(os.path.join(BASE_DIR, website_name, '*.json'))
        pattern_json = rf'scraped_articles_{website_name}_(.+)\.json'
        for filepath in json_files:
            filename = os.path.basename(filepath)
            match = re.match(pattern_json, filename)
            if match:
                categories_set.add(match.group(1))

    categories_with_translation = []
    for category in sorted(categories_set):
        categories_with_translation.append(
            {'name': category, 'name_zh': category_zh(category)}
        )

    return categories_with_translation

# 读取网站的所有数据文件
def load_website_data(website_name, category_name=None):
    """加载网站数据，如果指定了类别，只加载该类别的数据"""
    data_root = get_website_data_root(website_name)
    if not data_root:
        return []

    all_items = []

    # 如果指定了类别，只加载该类别的文件
    if category_name:
        # 构建文件名
        jsonl_file = os.path.join(
            data_root, f'scraped_articles_{website_name}_{category_name}.jsonl'
        )
        if os.path.exists(jsonl_file):
            try:
                with open(jsonl_file, 'r', encoding='utf-8') as f:
                    for line in f:
                        line = line.strip()
                        if line:
                            all_items.append(json.loads(line))
            except Exception as e:
                print(f"Error reading {jsonl_file}: {e}")
        
        # joongang 的 JSON 文件
        if website_name == 'joongang':
            json_file = os.path.join(BASE_DIR, website_name, f'scraped_articles_{website_name}_{category_name}.json')
            if os.path.exists(json_file):
                try:
                    with open(json_file, 'r', encoding='utf-8') as f:
                        data = json.load(f)
                        if isinstance(data, list):
                            all_items.extend(data)
                        elif isinstance(data, dict):
                            all_items.append(data)
                except Exception as e:
                    print(f"Error reading {json_file}: {e}")
    else:
        # 加载所有文件
        jsonl_files = glob.glob(os.path.join(data_root, '**', '*.jsonl'), recursive=True)
        for filepath in jsonl_files:
            try:
                with open(filepath, 'r', encoding='utf-8') as f:
                    for line in f:
                        line = line.strip()
                        if line:
                            all_items.append(json.loads(line))
            except Exception as e:
                print(f"Error reading {filepath}: {e}")
        
        # joongang 有 JSON 文件，特殊处理
        if website_name == 'joongang':
            json_files = glob.glob(os.path.join(BASE_DIR, website_name, '*.json'))
            for filepath in json_files:
                try:
                    with open(filepath, 'r', encoding='utf-8') as f:
                        data = json.load(f)
                        if isinstance(data, list):
                            all_items.extend(data)
                        elif isinstance(data, dict):
                            all_items.append(data)
                except Exception as e:
                    print(f"Error reading {filepath}: {e}")
    
    return all_items


def count_website_total_records(website_name: str) -> int:
    """
    全站文章条数，与 load_website_data(website_name) 无 category 时一致：
    所有 jsonl 中非空行 + joongang 站点根目录下 .json 数组长度（或单对象计 1）。
    """
    data_root = get_website_data_root(website_name)
    if not data_root:
        return 0
    total = 0
    for filepath in glob.glob(os.path.join(data_root, '**', '*.jsonl'), recursive=True):
        try:
            with open(filepath, 'r', encoding='utf-8', errors='replace') as f:
                for line in f:
                    if line.strip():
                        total += 1
        except OSError:
            continue
    if website_name == 'joongang':
        site_dir = os.path.join(BASE_DIR, website_name)
        for filepath in glob.glob(os.path.join(site_dir, '*.json')):
            try:
                with open(filepath, 'r', encoding='utf-8', errors='replace') as f:
                    data = json.load(f)
                if isinstance(data, list):
                    total += len(data)
                elif isinstance(data, dict):
                    total += 1
            except (OSError, json.JSONDecodeError, TypeError):
                continue
    return total


# 搜索功能
def search_items(items, query):
    if not query:
        return items
    
    query = query.lower()
    results = []
    
    for item in items:
        title = item.get('title', '').lower()
        content = item.get('content', '').lower()
        title_zh = item.get('title_zh', '').lower()
        content_zh = item.get('content_zh', '').lower()
        
        if query in title or query in content or query in title_zh or query in content_zh:
            results.append(item)
    
    return results

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/website/<website_name>')
def website_page(website_name):
    """显示类别选择页面，如果有搜索则显示文章列表"""
    categories = get_website_categories(website_name)
    
    # 搜索功能 - 如果有搜索词，直接显示文章列表
    search_query = request.args.get('q', '')
    if search_query:
        # 加载该网站的所有文章数据
        all_items = load_website_data(website_name)
        
        # 搜索文章
        filtered_items = search_items(all_items, search_query)
        
        # 分页功能
        page = request.args.get('page', 1, type=int)
        total_items = len(filtered_items)
        total_pages = math.ceil(total_items / ITEMS_PER_PAGE) if total_items > 0 else 1
        
        # 确保 page 在有效范围内
        page = max(1, min(page, total_pages))
        
        # 获取当前页的数据
        start_idx = (page - 1) * ITEMS_PER_PAGE
        end_idx = start_idx + ITEMS_PER_PAGE
        paginated_items = filtered_items[start_idx:end_idx]
        
        # 构建URL到类别的映射，并缓存每个类别的文章数据
        url_to_category = {}
        category_items_cache = {}  # 缓存每个类别的文章数据
        for cat in categories:
            cat_items = load_website_data(website_name, cat['name'])
            category_items_cache[cat['name']] = cat_items  # 缓存数据
            for cat_item in cat_items:
                url = cat_item.get('url')
                if url and url not in url_to_category:
                    url_to_category[url] = cat['name']
        
        # 为每个item添加原始索引和类别信息，用于跳转到详情页
        # 需要找到文章在其所属类别中的索引，而不是在所有文章中的索引
        items_with_index = []
        for item in paginated_items:
            item_category = url_to_category.get(item.get('url'))
            if item_category:
                # 使用缓存的类别文章数据
                category_items = category_items_cache.get(item_category, [])
                # 在该类别中查找文章的索引
                for idx, cat_item in enumerate(category_items):
                    if cat_item.get('url') == item.get('url'):
                        item_with_index = item.copy()
                        item_with_index['_original_index'] = idx
                        item_with_index['_category'] = item_category
                        items_with_index.append(item_with_index)
                        break
            else:
                # 如果没有找到类别，使用URL作为备用方案
                item_with_index = item.copy()
                item_with_index['_original_index'] = 0
                item_with_index['_category'] = None
                items_with_index.append(item_with_index)
        
        # 如果有搜索结果，使用文章列表模板
        return render_template(
            "website_list.html",
            website=website_name,
            category=None,
            items=items_with_index,
            page=page,
            total_pages=total_pages,
            search_query=search_query,
            total_items=total_items,
            **corpus_template_vars(website_name),
        )
    
    # 没有搜索词时，显示类别列表
    total_records = count_website_total_records(website_name)
    return render_template(
        "category_list.html",
        website=website_name,
        categories=categories,
        search_query=search_query,
        total_records=total_records,
        **corpus_template_vars(website_name),
    )

@app.route('/website/<website_name>/category/<path:category_name>')
def category_page(website_name, category_name):
    """显示特定类别的文章列表"""
    all_items = load_website_data(website_name, category_name)
    
    # 搜索功能
    search_query = request.args.get('q', '')
    filtered_items = search_items(all_items, search_query) if search_query else all_items
    
    # 分页功能
    page = request.args.get('page', 1, type=int)
    total_items = len(filtered_items)
    total_pages = math.ceil(total_items / ITEMS_PER_PAGE) if total_items > 0 else 1
    
    # 确保 page 在有效范围内
    page = max(1, min(page, total_pages))
    
    # 获取当前页的数据
    start_idx = (page - 1) * ITEMS_PER_PAGE
    end_idx = start_idx + ITEMS_PER_PAGE
    paginated_items = filtered_items[start_idx:end_idx]
    
    # 为每个item添加原始索引，用于跳转到详情页
    items_with_index = []
    for item in paginated_items:
        # 在全量数据中查找这个item的索引
        for idx, all_item in enumerate(all_items):
            # 使用URL作为唯一标识
            if all_item.get('url') == item.get('url'):
                item_with_index = item.copy()
                item_with_index['_original_index'] = idx
                items_with_index.append(item_with_index)
                break
    
    return render_template(
        "website_list.html",
        website=website_name,
        category=category_name,
        items=items_with_index,
        page=page,
        total_pages=total_pages,
        search_query=search_query,
        total_items=total_items,
        **corpus_template_vars(website_name),
    )

@app.route('/website/<website_name>/category/<path:category_name>/article/<int:article_id>')
def article_detail(website_name, category_name, article_id):
    items = load_website_data(website_name, category_name)
    
    if 0 <= article_id < len(items):
        article = items[article_id]
        return render_template(
            "article_detail.html",
            website=website_name,
            category=category_name,
            article=article,
            article_id=article_id,
            **corpus_template_vars(website_name),
        )
    
    return "文章不存在", 404

if __name__ == '__main__':
    port = int(os.environ.get("PORT", 5000))
    app.run(debug=False, host='0.0.0.0', port=port, threaded=True)
