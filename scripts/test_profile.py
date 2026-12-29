import unittest
from unittest.mock import patch
from xml.etree import ElementTree

import refresh


class ProfileTests(unittest.TestCase):
    def test_shared_fix_appears_once(self):
        latest = ("2026-02-03", "one", "a", "Check startup")
        duplicate = ("2026-02-02", "two", "b", "Check  startup")
        earlier = ("2026-02-01", "one", "c", "Add tests")
        self.assertEqual(
            refresh.distinct_updates([earlier, duplicate, latest]), [latest, earlier]
        )

    def test_only_owned_public_projects(self):
        project = {
            "owner": {"login": refresh.OWNER},
            "name": "demo",
            "private": False,
            "visibility": "public",
            "archived": False,
            "fork": False,
            "disabled": False,
            "size": 12,
        }
        excluded = [
            {"private": True},
            {"visibility": "private"},
            {"archived": True},
            {"disabled": True},
            {"fork": True},
            {"name": refresh.OWNER},
            {"owner": {"login": "someone-else"}},
            {"size": 0},
        ]
        repos = [project | overrides for overrides in excluded] + [project]
        with patch.object(refresh, "github", return_value=repos):
            self.assertEqual(list(refresh.projects()), ["demo"])

    def test_fetches_next_page_and_only_own_commits(self):
        project = {
            "owner": {"login": refresh.OWNER},
            "name": "demo",
            "private": False,
            "visibility": "public",
            "archived": False,
            "fork": False,
            "disabled": False,
            "size": 12,
        }
        commit = {
            "author": {"login": refresh.OWNER},
            "sha": "a" * 40,
            "commit": {
                "committer": {"date": "2026-01-02T07:00:00Z"},
                "message": "Subject\nBody",
            },
        }
        data = [
            [project | {"fork": True}] * 100,
            [project],
            {"Python": 12},
            [commit, commit | {"author": None}],
        ]
        with patch.object(refresh, "github", side_effect=data):
            languages, changes = refresh.snapshot()
        self.assertEqual(languages, {"Python": 12})
        self.assertEqual(
            changes, [("2026-01-02T07:00:00Z", "demo", "a" * 40, "Subject")]
        )

    def test_untrusted_subjects_are_plain_text(self):
        subject = "<img src=x> @user ![link](url) <!-- activity:end -->"
        text = refresh.activity([("2026-01-01", "demo", "1" * 40, subject)], "test")
        for special in ("<img src=x>", "@user", "![link]", refresh.END):
            self.assertNotIn(special, text)
        self.assertIn("&lt;img", text)

    def test_preserves_manual_copy_and_is_idempotent(self):
        before = f"Intro\n{refresh.START}\nOld\n{refresh.END}\nLinks"
        after = refresh.update(before, "New")
        self.assertEqual(after, before.replace("Old", "New"))
        self.assertEqual(refresh.update(after, "New"), after)
        for broken in ("missing", refresh.END + refresh.START, before + refresh.START):
            with self.assertRaises(ValueError):
                refresh.update(broken, "New")

    def test_chart_uses_bytes_and_groups_small_languages(self):
        summary, svg = refresh.chart(
            {"A&B": 10, "B": 3, "C": 3, "D": 2, "E": 1, "F": 1}
        )
        self.assertIn("A&B 50.0%", summary)
        self.assertIn("Other 10.0%", summary)
        self.assertEqual(summary, ElementTree.fromstring(svg)[0].text)
        with self.assertRaises(ValueError):
            refresh.chart({})
