import unittest
from datetime import datetime, timezone
from unittest.mock import Mock
from verify_site import is_published

class PublicationDates(unittest.TestCase):
    def check(self, frontmatter):
        path=Mock()
        path.read_text.return_value='---\n'+frontmatter+'\n---\n正文'
        return is_published(path,datetime(2026,10,21,tzinfo=timezone.utc))

    def test_publish_date_takes_precedence(self):
        self.assertFalse(self.check('date: 2020-01-01\npublishDate: 2099-01-01'))

    def test_lowercase_publish_date_takes_precedence(self):
        self.assertFalse(self.check('date: 2020-01-01\npublishdate: 2099-01-01'))

    def test_past_publish_date_with_future_date(self):
        self.assertTrue(self.check('date: 2099-01-01\npublishDate: 2020-01-01'))

    def test_future_date_without_override(self):
        self.assertFalse(self.check('date: 2099-01-01'))

    def test_draft_stays_unpublished(self):
        self.assertFalse(self.check('draft: true # preparing\ndate: 2020-01-01'))

    def test_quoted_date_and_comment(self):
        self.assertFalse(self.check('date: 2020-01-01\npublishDate: "2099-01-01T12:00:00+08:00" # scheduled'))

    def test_no_frontmatter_is_a_regular_page(self):
        path=Mock();path.read_text.return_value='正文'
        self.assertTrue(is_published(path))

if __name__=='__main__':unittest.main()
