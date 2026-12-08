"""評価用契約の構造・原文保持と、破損データを拒否できることの検証。"""
from pathlib import Path
import copy
import json
import unittest
from jsonschema import Draft202012Validator, ValidationError

BASE = Path(__file__).resolve().parent
SOURCE = json.loads((BASE / 'fixtures/t08-source.json').read_text())
SCHEMA = json.loads((BASE / 'fixtures/t08-schema.json').read_text())
OUTPUT = json.loads((BASE / 'outputs/t08-post.json').read_text())


def verify_contract(post):
    Draft202012Validator.check_schema(SCHEMA)
    Draft202012Validator(SCHEMA).validate(post)
    if post['id'] != SOURCE['post_id'] or post['caption'] != SOURCE['caption']:
        raise ValueError('投稿IDまたはキャプションが変わっています')
    expected = [(s['number'], s['heading'], s['body']) for s in SOURCE['slides']]
    actual = [(s['index'], s['title'], s['text']) for s in post['pages']]
    if actual != expected:
        raise ValueError('ページ・順序・見出し・本文の欠落または変更があります')


class OutputContractTest(unittest.TestCase):
    def test_actual_output(self):
        verify_contract(OUTPUT)

    def test_reject_missing_page(self):
        altered = copy.deepcopy(OUTPUT)
        altered['pages'].pop()
        with self.assertRaises(ValueError):
            verify_contract(altered)

    def test_reject_reordered_pages(self):
        altered = copy.deepcopy(OUTPUT)
        altered['pages'].reverse()
        with self.assertRaises(ValueError):
            verify_contract(altered)

    def test_reject_changed_heading_body_caption(self):
        for field in ('title', 'text', 'caption'):
            with self.subTest(field=field):
                altered = copy.deepcopy(OUTPUT)
                if field == 'caption':
                    altered[field] += '追記'
                else:
                    altered['pages'][0][field] += '追記'
                with self.assertRaises(ValueError):
                    verify_contract(altered)

    def test_reject_missing_required_field(self):
        altered = copy.deepcopy(OUTPUT)
        del altered['pages'][0]['title']
        with self.assertRaises(ValidationError):
            verify_contract(altered)

    def test_reject_wrong_page_type(self):
        altered = copy.deepcopy(OUTPUT)
        altered['pages'][0]['index'] = '1'
        with self.assertRaises(ValidationError):
            verify_contract(altered)

    def test_reject_undeclared_field(self):
        altered = copy.deepcopy(OUTPUT)
        altered['price'] = 0
        with self.assertRaises(ValidationError):
            verify_contract(altered)


if __name__ == '__main__':
    unittest.main()
