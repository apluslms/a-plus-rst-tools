from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

import yaml
from sphinx.cmd.build import main


class SubmitTests(TestCase):
    def test_override_by_category(self) -> None:
        with TemporaryDirectory() as directory:
            course = Path(directory)
            (course / 'conf.py').write_text("""\
extensions = ['aplus_setup']
override = {
    'submit': {'max_submissions': 9},
    'lab': {'max_submissions': 3},
}
""", encoding='utf-8')
            (course / 'index.rst').write_text("""\
Course
======

.. submit:: default 10

.. submit:: custom 10
   :category: lab

.. submit:: unmatched 10
   :category: homework
   :submissions: 4

.. submit:: unchanged 10
   :category: lab
   :submissions: 5
   :no-override:
""", encoding='utf-8')

            output = course / '_build'
            args = ['-q', '-W', directory, str(output / 'html')]
            self.assertEqual(main(args), 0)
            for key, category, limit in [
                ('default', 'submit', 9),
                ('custom', 'lab', 3),
                ('unmatched', 'homework', 4),
                ('unchanged', 'lab', 5),
            ]:
                with self.subTest(key=key):
                    path = output / 'yaml' / f'index_{key}.yaml'
                    data = yaml.safe_load(path.read_text(encoding='utf-8'))
                    self.assertEqual(data['category'], category)
                    self.assertEqual(data['max_submissions'], limit)
