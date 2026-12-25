import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import fresh_tomatoes
from enterainment_center import movies
from media import Movie


class FilmPageTests(unittest.TestCase):
    def test_trailer_urls(self):
        for url in (
            'https://youtu.be/abcd1234_-w?t=20',
            'https://www.youtube.com/watch?list=demo&v=abcd1234_-w',
            'https://youtube.com/embed/abcd1234_-w',
            'https://m.youtube.com/shorts/abcd1234_-w',
        ):
            with self.subTest(url=url):
                self.assertEqual(fresh_tomatoes.youtube_id(url), 'abcd1234_-w')

    def test_unavailable_trailers(self):
        for url in (
            'https://example.com/watch?v=abcd1234_-w',
            'https://youtu.be/too-short',
            'https://[broken',
            '',
        ):
            with self.subTest(url=url):
                self.assertIsNone(fresh_tomatoes.youtube_id(url))

    def test_movie_text_and_missing_assets(self):
        film = Movie('Bread & "Butter"', '<story>', 'file:///poster.jpg', '')
        tile = fresh_tomatoes.create_movie_tiles_content([film])
        self.assertIn('Bread &amp; &quot;Butter&quot;', tile)
        self.assertIn('&lt;story&gt;', tile)
        self.assertNotIn('<img', tile)
        self.assertIn('Trailer unavailable', tile)

    def test_checked_in_page_matches_generator(self):
        with TemporaryDirectory() as folder:
            result = fresh_tomatoes.build_movies_page(movies, Path(folder) / 'page.html')
            expected = Path(__file__).with_name('fresh_tomatoes.html')
            self.assertEqual(result.read_text(encoding='utf-8'), expected.read_text(encoding='utf-8'))


if __name__ == '__main__':
    unittest.main()
