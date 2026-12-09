"""python -m unittest discover -s tools -p 'test_*.py'"""
import hashlib
import io
import json
import re
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch

from PIL import Image

import generate_social as social


class SocialTests(unittest.TestCase):
    def fixture(self, root):
        folder = root / 'test-article'
        (folder / 'imgs').mkdir(parents=True)
        Image.new('RGB', (600, 250), 'white').save(folder / 'imgs/cover.png')
        Image.new('RGB', (600, 420), 'white').save(folder / 'imgs/01-diagram.png')
        (folder / '配图需求.md').write_text('imgs/cover.png\nimgs/01-diagram.png', encoding='utf-8')
        (folder / '正文.md').write_text('''# 眼干一定是干眼吗

**读者问：** 眼干就是干眼吗？

**函哥答：** 有可能，但不能仅凭感觉确诊。

应由眼科结合检查判断 [1]。

![检查概念示意](imgs/01-diagram.png)

## 参考文献

[1] 机构. [眼健康](https://example.org/source). 指南。

[2] 机构. 原文的其他参考文献。
访问日期：2026-11-27。https://example.org/other?lang=zh&year=2020

*本文为健康科普。*
''', encoding='utf-8')
        return folder

    def test_keeps_full_qualified_answer_and_source(self):
        with tempfile.TemporaryDirectory() as tmp:
            article = social.read_article(self.fixture(Path(tmp)))
            post = social.make_copy(article, 'xiaohongshu')
            self.assertIn('有可能，但不能仅凭感觉确诊。 [1]', post['body'])
            self.assertIn('https://example.org/source', post['sources'])
            self.assertEqual(post['ai_label'], 'yes')
            self.assertEqual(post['status'], 'draft')

    def test_both_platforms_append_all_original_references(self):
        with tempfile.TemporaryDirectory() as tmp:
            article = social.read_article(self.fixture(Path(tmp)))
            # 文案里是去掉网址和访问日期的精简文献；来源文件保留带链接的完整版。
            short = '[1] 机构. 眼健康. 指南。\n\n[2] 机构. 原文的其他参考文献。'
            expected = ('[1] 机构. 眼健康（https://example.org/source）. 指南。\n\n'
                        '[2] 机构. 原文的其他参考文献。 访问日期：2026-11-27。'
                        'https://example.org/other?lang=zh&year=2020')
            for key in social.PLATFORMS:
                with self.subTest(platform=key):
                    post = social.make_copy(article, key)
                    self.assertTrue(post['body'].endswith('\n\n参考文献：\n\n' + short))
                    self.assertNotIn('https://', post['body'])
                    self.assertEqual(post['sources'], expected)
                    self.assertEqual(post['reference_ids'], ['1', '2'])
                    self.assertNotIn('本文为健康科普', post['body'])
                    self.assertTrue(post['body'].rstrip().split('\n\n参考文献：')[0].endswith('#干眼 #眼健康 #健康科普'))
                    self.assertIn('整理：函哥\n\n', post['body'])
                    self.assertNotIn('AI 辅助', post['body'])

    def test_short_reference_keeps_first_author_title_venue_year(self):
        cases = {
            '亚洲干眼协会中国分会, 海峡两岸医药卫生交流协会眼科学专业委员会眼表与泪液病学组. 中国干眼专家共识：治疗（2020年）（https://example.org/a）. 中华眼科杂志, 2020, 56(12): 907-913. 专家共识，访问日期：2026-11-18.':
                '亚洲干眼协会中国分会等. 中国干眼专家共识：治疗（2020年）. 中华眼科杂志, 2020.',
            'Jones L, Craig JP, Markoulli M, et al. TFOS DEWS III: Management and Therapy（https://doi.org/x）. American Journal of Ophthalmology, 2025, 279: 289-386. 国际专业报告，访问日期：2026-11-18.':
                'Jones L, et al. TFOS DEWS III: Management and Therapy. American Journal of Ophthalmology, 2025.',
            'American Academy of Ophthalmology. Dry Eye Syndrome Preferred Practice Pattern（https://aao.org/x）. 临床指南（2023 年），访问日期：2026-11-18.':
                'American Academy of Ophthalmology. Dry Eye Syndrome Preferred Practice Pattern. 2023.',
            'NHS. Dry eyes（https://www.nhs.uk/x）. 公共卫生机构科普页面，访问日期：2026-11-18.': 'NHS. Dry eyes.',
        }
        for ref, short in cases.items():
            with self.subTest(ref=ref[:20]):
                self.assertEqual(social.short_reference(ref), short)

    def test_long_body_drops_whole_points_to_fit_limit(self):
        with tempfile.TemporaryDirectory() as tmp:
            article = social.read_article(self.fixture(Path(tmp)))
            point = '有可能，但不能仅凭感觉确诊，' + '需要结合检查综合判断，' * 20 + '。 [1]'
            article['points'] = [point] * 4
            for key in social.PLATFORMS:
                with self.subTest(platform=key):
                    post = social.make_copy(article, key)
                    self.assertLess(len(post['body']), social.BODY_LIMIT)
                    self.assertIn(point, post['body'])
                    # 要点整条保留或整条去掉，不在句中截断。
                    self.assertLess(post['body'].count(point), 4)
                    self.assertEqual(post['body'].count(point), post['body'].count('有可能，但不能'))

    def test_rejects_missing_image(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = self.fixture(Path(tmp))
            (folder / 'imgs/01-diagram.png').unlink()
            with self.assertRaises(ValueError):
                social.read_article(folder)

    def test_rejects_broken_reference(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = self.fixture(Path(tmp))
            path = folder / '正文.md'
            path.write_text(path.read_text(encoding='utf-8').replace('判断 [1]', '判断 [99]'), encoding='utf-8')
            with self.assertRaises(ValueError):
                social.read_article(folder)

    def test_rejects_multiple_articles(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = self.fixture(Path(tmp))
            (folder / '额外正文.md').write_text('test', encoding='utf-8')
            with self.assertRaises(ValueError):
                social.read_article(folder)

    def test_cards_match_platform_dimensions(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = self.fixture(Path(tmp))
            for _, size in social.PLATFORMS.values():
                image = social.card_bytes(folder / 'imgs/cover.png', '原题', '示意图', size, 1, 2, social.font_path())
                with Image.open(io.BytesIO(image)) as im:
                    self.assertEqual(im.size, size)

    def test_zip_is_reproducible(self):
        files = [('文案.txt', '草稿'), ('01.png', b'123')]
        self.assertEqual(social.zip_bytes(files), social.zip_bytes(files))
        with zipfile.ZipFile(io.BytesIO(social.zip_bytes(files))) as archive:
            self.assertIsNone(archive.testzip())
            self.assertEqual(archive.read('文案.txt').decode('utf-8'), '草稿')

    def test_generation_is_idempotent_and_preserves_originals(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = self.fixture(Path(tmp))
            original = (folder / 'imgs/cover.png').read_bytes()
            self.assertTrue(social.generate(folder))
            self.assertFalse(social.generate(folder))
            self.assertEqual(original, (folder / 'imgs/cover.png').read_bytes())
            manifest = json.loads((folder / 'social/manifest.json').read_text(encoding='utf-8'))
            self.assertTrue(all((folder / f).is_file() for f in manifest['files']))
            (folder / 'social/douyin.zip').unlink()
            self.assertTrue(social.generate(folder))

    def test_existing_articles_have_resolved_links_and_valid_images(self):
        for folder in (social.REPO / social.SUBDIR).iterdir():
            if not folder.is_dir():
                continue
            article = social.read_article(folder)
            page = (folder / 'social.html').read_text(encoding='utf-8')
            data = json.loads(re.search(r'<script id="social-data" type="application/json">(.*?)</script>', page, re.S).group(1))
            for key, (_, size) in social.PLATFORMS.items():
                post = data['platforms'][key]
                self.assertLessEqual(len(post['title']), 20 if key == 'xiaohongshu' else 30)
                self.assertLess(len(post['body']), social.BODY_LIMIT)
                expected_sources = '\n\n'.join('[%s] %s' % item for item in article['references'].items())
                short_sources = '\n\n'.join('[%s] %s' % (n, social.short_reference(r)) for n, r in article['references'].items())
                self.assertTrue(post['body'].endswith('\n\n参考文献：\n\n' + short_sources))
                self.assertEqual(post['sources'], expected_sources)
                text = post['title'] + '\n\n' + post['body']
                self.assertEqual((folder / ('social/' + key + '.txt')).read_text(encoding='utf-8'), text)
                self.assertEqual((folder / ('social/' + key + '.sources.txt')).read_text(encoding='utf-8'), expected_sources)
                self.assertEqual(len(post['images']), len(article['images']))
                self.assertTrue(set(social.REF.findall(post['body'])) <= set(article['references']))
                for item in post['images']:
                    self.assertTrue((folder / item['original']).is_file())
                    with Image.open(folder / item['path']) as im:
                        self.assertEqual(im.size, size)
                with zipfile.ZipFile(folder / ('social/' + key + '.zip')) as archive:
                    self.assertIsNone(archive.testzip())
                    self.assertEqual(archive.read('文案.txt').decode('utf-8'), text)
                    self.assertEqual(archive.read('来源.txt').decode('utf-8'), expected_sources)
                    self.assertEqual(sum(name.startswith('originals/') for name in archive.namelist()), len(article['images']))


if __name__ == '__main__':
    unittest.main()
