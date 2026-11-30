#!/usr/bin/env python3
"""Focused tests for chapter-list parsing (JSON API and HTML fallback)."""

import unittest

from src.downloader.chapter_fetcher import ChapterFetcher


def _json_payload(*titles):
    return {
        "chapters": [
            {"title": title, "url": f"/chapters/ID{index}"}
            for index, title in enumerate(titles)
        ]
    }


def _html_button(label, chapter_id):
    return (
        '<button type="button">'
        f'<span class="">{label}</span>'
        f'<input type="hidden" name="chapter_id" value="{chapter_id}">'
        "</button>"
    )


class JsonChapterParsingTests(unittest.TestCase):
    """The JSON API path must keep dotted labels such as "No. 431" intact."""

    def test_dotted_no_label_keeps_chapter_number(self):
        """Regression: "No. 431" used to parse as chapter "." and lose the number."""
        self.assertEqual(
            ChapterFetcher._parse_json_response(_json_payload("No. 431")),
            [("No", "431", "ID0")],
        )

    def test_dotted_no_label_never_yields_dot_chapter(self):
        parsed = ChapterFetcher._parse_json_response(_json_payload("No. 431"))
        self.assertNotIn(".", [chapter_num for _, chapter_num, _ in parsed])

    def test_no_label_without_dot_or_space(self):
        self.assertEqual(
            ChapterFetcher._parse_json_response(_json_payload("No.431", "No 12")),
            [("No", "431", "ID0"), ("No", "12", "ID1")],
        )

    def test_decimal_chapter_numbers_are_preserved(self):
        self.assertEqual(
            ChapterFetcher._parse_json_response(_json_payload("Chapter 12.5")),
            [("Chapter", "12.5", "ID0")],
        )

    def test_hash_chapter_numbers_are_preserved(self):
        self.assertEqual(
            ChapterFetcher._parse_json_response(_json_payload("#789")),
            [("#", "789", "ID0")],
        )

    def test_unparseable_titles_are_skipped(self):
        self.assertEqual(
            ChapterFetcher._parse_json_response(_json_payload("Extras", "No. 431")),
            [("No", "431", "ID1")],
        )


class HtmlChapterParsingTests(unittest.TestCase):
    """The HTML fallback must match the same labels as the JSON path."""

    def test_dotted_no_label_is_parsed(self):
        self.assertEqual(
            ChapterFetcher._parse_html_response(_html_button("No. 431", "ABC123")),
            [("No", "431", "ABC123")],
        )

    def test_decimal_chapter_label_is_parsed(self):
        self.assertEqual(
            ChapterFetcher._parse_html_response(_html_button("Chapter 12.5", "DEF456")),
            [("Chapter", "12.5", "DEF456")],
        )

    def test_multiple_buttons_are_parsed_in_order(self):
        html = _html_button("Chapter 1", "AAA111") + _html_button("No. 2", "BBB222")
        self.assertEqual(
            ChapterFetcher._parse_html_response(html),
            [("Chapter", "1", "AAA111"), ("No", "2", "BBB222")],
        )

    def test_unparseable_label_returns_no_chapters(self):
        self.assertEqual(
            ChapterFetcher._parse_html_response(_html_button("Extras", "ABC123")),
            [],
        )


if __name__ == "__main__":
    unittest.main()
