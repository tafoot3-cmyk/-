"""テスト共通のヘルパー"""

import shutil
import tempfile
import unittest
from pathlib import Path

from portfolio import db


class TempDBTestCase(unittest.TestCase):
    """一時ディレクトリ上の DB を使うテストの基底クラス。

    portfolio.db.DB_PATH を差し替えることで、実データ（~/.portfolio.db）に
    一切触れずにテストする。get_conn() は呼び出しのたびに DB_PATH を参照するため、
    init_db() より前に差し替えておけば全モジュールに反映される。
    """

    def setUp(self):
        self._tmpdir = tempfile.mkdtemp(prefix="portfolio-test-")
        self._orig_db_path = db.DB_PATH
        db.DB_PATH = Path(self._tmpdir) / "test.db"
        db.init_db()

    def tearDown(self):
        db.DB_PATH = self._orig_db_path
        shutil.rmtree(self._tmpdir, ignore_errors=True)
