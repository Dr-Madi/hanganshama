#!/usr/bin/env python3
"""从已配齐图的公众号文章生成小红书 / 抖音图文草稿，不调用模型或发布接口。

python tools/generate_social.py [文章目录 ...]
不传目录时扫描本仓库已配齐图的文章。需要 Pillow；原图只读，不裁切。
"""
import argparse
import hashlib
import html
import io
import json
import re
import sys
import zipfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps

REPO = Path(__file__).resolve().parent.parent
SUBDIR = Path('data') / '干眼公众号'
VERSION = '3'
BODY_LIMIT = 1000  # 小红书正文上限；抖音图文描述沿用同一上限
PLATFORMS = {'xiaohongshu': ('小红书', (1080, 1440)), 'douyin': ('抖音', (1080, 1920))}
IMAGE = re.compile(r'!\[([^\]]*)\]\((imgs/[A-Za-z0-9._-]+\.(?:png|jpg|jpeg|webp))\)', re.I)
REF = re.compile(r'\[(\d+)\]')
DISCLAIMER = '健康科普不能替代诊疗；眼部不适请咨询眼科，眼痛、视力变化或明显怕光时请尽快就医。'
REVIEW = '待人工审读。发布前核对医学表述、来源和图中文字，补充本人判断，并按平台要求开启 AI 内容声明。'


def plain(text):
    text = re.sub(r'!\[[^\]]*\]\([^)]*\)', '', text)
    text = re.sub(r'\[([^\]]+)\]\((https?://[^)]+)\)', r'\1（\2）', text)
    text = text.replace('**', '').replace('*', '')
    return re.sub(r'\s+', ' ', text).strip(' >')


def article_file(folder):
    files = [p for p in folder.glob('*.md') if p.name != '配图需求.md']
    if len(files) != 1:
        raise ValueError('%s：正文必须恰好一份' % folder.name)
    return files[0]


def read_article(folder):
    md = article_file(folder)
    text = md.read_text(encoding='utf-8')
    title = next((l[2:].strip() for l in text.splitlines() if l.startswith('# ')), md.stem)
    parts = re.split(r'^## 参考文献\s*$', text, maxsplit=1, flags=re.M)
    if len(parts) != 2:
        raise ValueError('%s：缺少参考文献，不能生成医学图文稿' % folder.name)
    body, refs = parts
    references = {}
    for paragraph in re.split(r'\n\s*\n', refs):
        m = re.match(r'\[(\d+)\]\s*(.+)', paragraph.strip(), re.S)
        if m:
            references[m.group(1)] = plain(m.group(2))
    if not references or set(REF.findall(body)) - set(references):
        raise ValueError('%s：正文与参考文献不闭环' % folder.name)
    # 逐段保留完整句子和限定语；不按字数截断医疗建议。
    points = []
    answers = list(re.finditer(r'^\*\*[^*\n]{0,12}答：\*\*\s*(.+?)(?=^\*\*[^*\n]{0,12}问：\*\*|\Z)', body, re.M | re.S))
    if answers:
        for answer in answers:
            block = answer.group(1).strip()
            first = re.split(r'\n\s*\n', block, maxsplit=1)[0]
            ids = list(dict.fromkeys(REF.findall(block)))
            if not ids:
                raise ValueError('%s：回答缺少可追溯引用' % folder.name)
            point = plain(first)
            # 首段结论的引用有时位于后续解释段，一并带上相应来源。
            missing = [n for n in ids if n not in REF.findall(first)]
            points.append(point + ''.join(' [%s]' % n for n in missing))
    else:
        for section in re.split(r'^## \d+[^\n]*\n', body, flags=re.M)[1:]:
            paragraphs = [p.strip() for p in re.split(r'\n\s*\n', section) if p.strip()]
            for paragraph in paragraphs:
                if paragraph.startswith(('!', '>', '|', '-', '#')) or not REF.search(paragraph):
                    continue
                points.append(re.sub(r'。[^。]*[：:]$', '。', plain(paragraph)))
                break
    if not points:
        raise ValueError('%s：没有可安全提取的带来源段落，请人工整理原稿' % folder.name)
    images = [('imgs/cover.png', title)]
    for alt, path in IMAGE.findall(body):
        if path not in [p for p, _ in images]:
            images.append((path, alt))
    req = folder / '配图需求.md'
    if not req.is_file():
        raise ValueError('%s：缺少配图需求' % folder.name)
    needed = set(re.findall(r'imgs/[A-Za-z0-9._-]+\.(?:png|jpg|jpeg|webp)', req.read_text(encoding='utf-8'), re.I))
    for path in needed | {p for p, _ in images}:
        image_path = folder / path
        if not image_path.is_file() or image_path.stat().st_size == 0:
            raise ValueError('%s：配图尚未齐全（%s）' % (folder.name, path))
        with Image.open(image_path) as im:
            im.verify()
    return {'title': title, 'points': points, 'references': references, 'images': images, 'md': md.name}


def short_reference(ref):
    """「作者. 标题. 期刊, 年份…. 类型，访问日期」精简为「第一作者等. 标题. 期刊, 年份.」。"""
    ref = re.sub(r'（https?://[^）]*）|https?://\S+', '', ref).strip()
    parts = ref.rstrip('.').split('. ')
    if len(parts) < 3 or '访问日期' not in parts[-1]:
        # 格式不规范时只去掉网址和访问日期，其余原样保留。
        return re.sub(r'[，,]?\s*访问日期：[\d-]+[。.]?', '', ref).strip()
    kind = parts.pop()
    authors, title, rest = parts[0], parts[1], parts[2:]
    names = authors.split(', ')
    if len(names) > 1:
        cjk = re.search(r'[一-鿿]', names[0])
        authors = names[0] + ('等' if cjk else ', et al')
    venue = ''
    if rest:
        m = re.match(r'(.+?, \d{4})', rest[0])
        venue = m.group(1) if m else rest[0]
    else:
        year = re.search(r'(\d{4}) ?年', kind)
        venue = year.group(1) if year else ''
    return '. '.join(p for p in [authors, title, venue] if p) + '.'


def make_copy(article, platform):
    # 标题限制采用保守上限；完整原题仍保存在来源说明和页面上。
    limit = 20 if platform == 'xiaohongshu' else 30
    title = article['title']
    if title == '眼睛干涩、发红、像进了沙子，是不是得了干眼':
        title = '眼睛干涩发红，就是干眼吗？'
    if len(title) > limit:
        first = re.split('[，、：:？?]', title)[0]
        title = first if len(first) <= limit and len(first) >= 5 else title[:limit - 1] + '…'
    count = 4 if platform == 'xiaohongshu' else 3
    selected = article['points'][:count]
    # 沿用公众号原文末尾的全部文献，保留原编号和顺序；文案里用精简格式，
    # 带链接的完整版保留在来源文件里。
    ids = list(article['references'])
    sources = '\n\n'.join('[%s] %s' % (n, article['references'][n]) for n in ids)
    tail = ('\n\n' + DISCLAIMER + '\n\n整理：函哥\n\n#干眼 #眼健康 #健康科普\n\n参考文献：\n\n'
            + '\n\n'.join('[%s] %s' % (n, short_reference(article['references'][n])) for n in ids))
    intro = '把这几个常见问题摆清楚：\n\n' if platform == 'xiaohongshu' else '这一组图，带你看懂：\n\n'
    body = intro + '\n\n'.join('%s. %s' % (i + 1, p) for i, p in enumerate(selected)) + tail
    # 控制在平台字数上限内时只去掉整段，绝不把「可能」「但」后的限制截掉。
    while len(body) >= BODY_LIMIT and len(selected) > 1:
        selected.pop()
        body = '这篇先记住：\n\n' + '\n\n'.join('%s. %s' % (i + 1, p) for i, p in enumerate(selected)) + tail
    return {'title': title, 'body': body, 'sources': sources, 'reference_ids': ids,
            'ai_label': 'yes', 'human_input': '待本人补充判断并审读', 'status': 'draft'}


def font_path():
    candidates = [Path('C:/Windows/Fonts/msyh.ttc'), Path('C:/Windows/Fonts/simhei.ttf'),
                  Path('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'),
                  Path('/System/Library/Fonts/PingFang.ttc')]
    font = next((p for p in candidates if p.is_file()), None)
    if font is None:
        raise RuntimeError('未找到中文字体，请安装微软雅黑或 Noto Sans CJK')
    return str(font)


def wrap(draw, text, font, width):
    lines, current = [], ''
    for char in text:
        if char == '\n' or (current and draw.textlength(current + char, font=font) > width):
            lines.append(current)
            current = '' if char == '\n' else char
        else:
            current += char
    if current:
        lines.append(current)
    return lines


def fit_lines(draw, text, fontfile, size, width, maxlines):
    for px in range(size, 19, -2):
        font = ImageFont.truetype(fontfile, px)
        lines = wrap(draw, text, font, width)
        if len(lines) <= maxlines:
            return font, lines
    raise ValueError('图卡文字过长，请缩短图片说明')


def card_bytes(source, title, caption, size, number, total, fontfile):
    width, height = size
    canvas = Image.new('RGB', size, '#f5f8f7')
    draw = ImageDraw.Draw(canvas)
    small = ImageFont.truetype(fontfile, 26)
    draw.text((64, 50), '函哥 · 干眼科普', font=small, fill='#376951')
    draw.text((width - 170, 50), '%02d / %02d' % (number, total), font=small, fill='#52685e')
    font, lines = fit_lines(draw, title, fontfile, 48, width - 128, 3)
    y = 116
    for line in lines:
        draw.text((64, y), line, font=font, fill='#183e30')
        y += font.size + 18
    # 原图完整嵌入，不拉伸、不裁掉数据或来源；空余高度留作阅读安全区。
    box_top, box_bottom = max(330, y + 35), height - 310
    with Image.open(source) as im:
        im = ImageOps.exif_transpose(im).convert('RGBA')
        bg = Image.new('RGBA', im.size, 'white')
        bg.alpha_composite(im)
        fitted = ImageOps.contain(bg.convert('RGB'), (width - 96, box_bottom - box_top), Image.Resampling.LANCZOS)
    canvas.paste(fitted, ((width - fitted.width) // 2, box_top + (box_bottom - box_top - fitted.height) // 2))
    font, lines = fit_lines(draw, caption, fontfile, 32, width - 128, 3)
    y = height - 256
    for line in lines:
        draw.text((64, y), line, font=font, fill='#183e30')
        y += font.size + 12
    draw.line((64, height - 100, width - 64, height - 100), fill='#cbdad2', width=2)
    draw.text((64, height - 78), '健康科普不替代诊疗 · ', font=small, fill='#52685e')
    out = io.BytesIO()
    canvas.save(out, format='PNG', optimize=True)
    return out.getvalue()


def write_changed(path, data):
    if isinstance(data, str):
        data = data.encode('utf-8')
    if not path.is_file() or path.read_bytes() != data:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)


def zip_bytes(files):
    out = io.BytesIO()
    with zipfile.ZipFile(out, 'w', compression=zipfile.ZIP_DEFLATED) as archive:
        for name, data in files:
            info = zipfile.ZipInfo(name, (2026, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            archive.writestr(info, data if isinstance(data, bytes) else data.encode('utf-8'))
    return out.getvalue()


PAGE = '''<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><meta name="robots" content="noindex"><title>函哥多平台图文</title>
<style>
/* 审稿台：文案在左、原有科学配图在右，小屏按阅读顺序展开。 */
:root{--bg:#f3f7f5;--panel:#fff;--fg:#183e30;--muted:#52685e;--accent:#256547;--line:#cbdad2;--heading:"Microsoft YaHei","PingFang SC",sans-serif;--body:-apple-system,"Microsoft YaHei",sans-serif}
@media(prefers-color-scheme:dark){:root:not([data-theme="light"]){--bg:#14231c;--panel:#1c3025;--fg:#e2eee7;--muted:#b1c8b9;--accent:#8fd3ad;--line:#456151;color-scheme:dark}}
:root[data-theme="dark"]{--bg:#14231c;--panel:#1c3025;--fg:#e2eee7;--muted:#b1c8b9;--accent:#8fd3ad;--line:#456151;color-scheme:dark}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--fg);font:16px/1.8 var(--body);padding-left:max(16px,env(safe-area-inset-left,0px));padding-right:max(16px,env(safe-area-inset-right,0px));padding-block:28px 64px}main{max-width:1160px;margin:auto}h1,h2{font-family:var(--heading);text-wrap:balance;line-height:1.4}h1{font-size:clamp(24px,4vw,34px);margin:14px 0}h2{font-size:20px}p{margin:10px 0}a{color:var(--accent);overflow-wrap:anywhere}button,.download{font:inherit;border:1px solid var(--line);background:var(--panel);color:var(--fg);padding:8px 16px;border-radius:5px;cursor:pointer;text-decoration:none}button[aria-selected="true"]{background:var(--accent);color:var(--bg)}button:focus-visible,a:focus-visible,textarea:focus-visible{outline:3px solid var(--accent);outline-offset:3px}.row{display:flex;gap:10px;flex-wrap:wrap;align-items:center}.notice{max-width:76ch;color:var(--muted);font-size:14px}.workspace{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:32px;margin-top:24px}.workspace>*{min-width:0}label{display:block;font-weight:600;margin:16px 0 6px}textarea{font:inherit;line-height:1.8;width:100%;max-width:100%;resize:vertical;background:var(--panel);color:var(--fg);border:1px solid var(--line);border-radius:5px;padding:14px}#post-title{height:86px}#post-body{height:540px}.gallery{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px}figure{margin:0;min-width:0}figure img{display:block;width:100%;height:auto;border:1px solid var(--line)}figcaption{font-size:13px;color:var(--muted);overflow-wrap:anywhere}#sources{white-space:pre-wrap;overflow-wrap:anywhere;font-size:13px;color:var(--muted)}#message{min-height:1.8em;color:var(--accent)}details{margin-top:24px}summary{cursor:pointer}footer{border-top:1px solid var(--line);margin-top:28px;padding-top:14px;font-size:13px;color:var(--muted)}[hidden]{display:none!important}@media(max-width:760px){.workspace{grid-template-columns:1fr}#post-body{height:430px}}
</style></head><body><main>
<a href="../../../index.html">← 文章列表</a> · <a href="paste.html">公众号原文</a>
<h1>__TITLE__</h1><p class="notice">公众号配图复用 · 两平台图文草稿 · 不含视频</p>
<p class="notice">__REVIEW__ 原文医学来源沿用公众号稿件，本工具没有重新独立核验。图卡保留整张原图，不裁切医学标签。请按编号上传，发布由本人完成。</p>
<div class="row" role="tablist" aria-label="发布平台"><button id="tab-xiaohongshu" role="tab" aria-controls="platform-panel" aria-selected="true">小红书 · 3:4</button><button id="tab-douyin" role="tab" aria-controls="platform-panel" aria-selected="false">抖音 · 9:16</button></div>
<div class="workspace" id="platform-panel" role="tabpanel" aria-labelledby="tab-xiaohongshu"><section><h2 id="platform-name">小红书图文稿</h2><label for="post-title">标题</label><textarea id="post-title" readonly></textarea><button id="copy-title">复制标题</button><label for="post-body">正文、话题与参考文献</label><textarea id="post-body" readonly></textarea><div class="row"><button id="copy-body">复制文案</button><a class="download" id="bundle" download>下载图文包</a></div><p id="message" role="status" aria-live="polite"></p><details><summary>公众号原文参考文献</summary><div id="sources"></div></details><p class="notice">复制文案文末附精简版参考文献（不含网址），带链接的完整版见上方「公众号原文参考文献」和图文包里的「来源.txt」。图文包包含文案、来源、竖版图卡和公众号原图。网页中的复制不会带上图片，请下载后按顺序上传。</p></section>
<section><h2>发布图片 <span id="image-count"></span></h2><div class="gallery" id="gallery"></div><noscript>请开启 JavaScript 以切换平台。也可直接下载 <a href="social/xiaohongshu.zip">小红书图文包</a> 或 <a href="social/douyin.zip">抖音图文包</a>。</noscript></section></div>
<footer>整理：函哥 · AI 辅助整理与配图 · 待人工审读及补充本人判断。标题、描述和卡片均为草稿，不代表已发布。</footer>
</main><script id="social-data" type="application/json">__DATA__</script><script>
const data=JSON.parse(document.getElementById('social-data').textContent);
const platforms=['xiaohongshu','douyin'];
function select(key){const p=data.platforms[key];document.getElementById('platform-name').textContent=p.name+'图文稿';document.getElementById('post-title').value=p.title;document.getElementById('post-body').value=p.body;document.getElementById('sources').textContent=p.sources;document.getElementById('bundle').href='social/'+key+'.zip';document.getElementById('message').textContent='';document.getElementById('image-count').textContent='· '+p.images.length+' 张';document.getElementById('platform-panel').setAttribute('aria-labelledby','tab-'+key);for(const k of platforms)document.getElementById('tab-'+k).setAttribute('aria-selected',String(k===key));const gallery=document.getElementById('gallery');gallery.replaceChildren();p.images.forEach((item,index)=>{const figure=document.createElement('figure'),link=document.createElement('a'),im=document.createElement('img'),caption=document.createElement('figcaption');link.href=item.path;link.download='';im.src=item.path;im.alt=item.caption;im.loading='lazy';im.width=1080;im.height=key==='xiaohongshu'?1440:1920;link.append(im);caption.append(document.createTextNode((index+1)+'. '+item.caption+' '));const original=document.createElement('a');original.href=item.original;original.download='';original.textContent='原图';caption.append(original);figure.append(link,caption);gallery.append(figure);});}
async function copy(id){const el=document.getElementById(id);try{await navigator.clipboard.writeText(el.value);document.getElementById('message').textContent='已复制，请到平台编辑器粘贴';}catch(e){el.focus();el.select();document.getElementById('message').textContent='已选中文字，请按 Ctrl+C 或长按复制';}}
for(const key of platforms)document.getElementById('tab-'+key).onclick=()=>{select(key);history.replaceState(null,'','#'+key)};
document.getElementById('copy-title').onclick=()=>copy('post-title');document.getElementById('copy-body').onclick=()=>copy('post-body');select(location.hash==='#douyin'?'douyin':'xiaohongshu');
</script></body></html>
'''


def generate(folder):
    article = read_article(folder)
    fontfile = font_path()
    output = folder / 'social'
    fingerprint = hashlib.sha256(VERSION.encode())
    for path in [folder / article['md'], folder / '配图需求.md', Path(__file__), Path(fontfile)] + [folder / p for p, _ in article['images']]:
        fingerprint.update(path.read_bytes())
    digest = fingerprint.hexdigest()
    marker = output / 'manifest.json'
    if marker.is_file():
        old = json.loads(marker.read_text(encoding='utf-8'))
        if old.get('fingerprint') == digest and all((folder / path).is_file() for path in old.get('files', [])):
            return False
    platforms, files = {}, []
    for key, (name, size) in PLATFORMS.items():
        post = make_copy(article, key)
        post['name'], post['images'] = name, []
        text = post['title'] + '\n\n' + post['body']
        archive = [('文案.txt', text), ('来源.txt', post['sources']), ('发布前必读.txt', REVIEW + '\n\n' + DISCLAIMER + '\n\n公众号原题：' + article['title'] + '\n\n本包是图文草稿，不含视频。按图片编号上传；originals/ 为未裁切的公众号原图。医学来源沿用原稿，未重新独立核验。')]
        for number, (source, caption) in enumerate(article['images'], 1):
            filename = '%02d-%s.png' % (number, Path(source).stem)
            relative = 'social/%s/%s' % (key, filename)
            img = card_bytes(folder / source, article['title'], caption, size, number, len(article['images']), fontfile)
            write_changed(folder / relative, img)
            files.append(relative)
            archive += [(filename, img), ('originals/' + Path(source).name, (folder / source).read_bytes())]
            post['images'].append({'path': relative, 'caption': caption, 'original': source})
        for suffix, content in [('txt', text), ('sources.txt', post['sources'])]:
            relative = 'social/%s.%s' % (key, suffix)
            write_changed(folder / relative, content)
            files.append(relative)
        relative = 'social/%s.zip' % key
        write_changed(folder / relative, zip_bytes(archive))
        files.append(relative)
        platforms[key] = post
    # 替换用户可控内容最后进行，并转义 script 结束标签，避免原文变成脚本。
    data = json.dumps({'platforms': platforms}, ensure_ascii=False).replace('<', '\\u003c').replace('>', '\\u003e').replace('&', '\\u0026')
    page = PAGE.replace('__DATA__', data).replace('__REVIEW__', html.escape(REVIEW)).replace('__TITLE__', html.escape(article['title']))
    write_changed(folder / 'social.html', page)
    files.append('social.html')
    write_changed(marker, json.dumps({'version': VERSION, 'fingerprint': digest, 'files': files, 'status': 'draft', 'ai_label': 'yes', 'human_input': '待本人补充判断并审读'}, ensure_ascii=False, indent=2) + '\n')
    return True


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('articles', nargs='*', type=Path)
    args = parser.parse_args()
    folders = args.articles or sorted(p for p in (REPO / SUBDIR).iterdir() if p.is_dir())
    errors = []
    for folder in folders:
        try:
            changed = generate(folder)
            print(('%s：' % folder.name) + ('已生成两平台图文包' if changed else '内容未变'))
        except (ValueError, OSError, RuntimeError) as exc:
            errors.append(str(exc))
            print('跳过：%s' % exc, file=sys.stderr)
    return 1 if errors else 0


if __name__ == '__main__':
    raise SystemExit(main())
