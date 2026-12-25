import re
import webbrowser
from html import escape
from pathlib import Path
from urllib.parse import parse_qs, urlsplit


main_page = '''<!doctype html>
<html lang="en">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Fresh Tomatoes | Favourite films</title>
    <style>
        :root { --ink: #23201e; --muted: #625c53; --accent: #a73222; --rule: #cec7b9; }
        * { box-sizing: border-box; }
        [hidden] { display: none !important; }
        body { margin: 0; background: #f9f6ef; color: var(--ink); font: 1rem/1.55 system-ui, sans-serif; }
        main { max-width: 76rem; margin: auto; padding: 2rem clamp(1.2rem, 4vw, 3rem); }
        header { display: flex; flex-wrap: wrap; align-items: end; justify-content: space-between; gap: 1rem; border-bottom: 1px solid var(--ink); padding-bottom: 1.5rem; }
        .brand, .number { font: bold .85rem ui-monospace, monospace; color: var(--accent); }
        h1, h2 { font-family: Georgia, serif; line-height: 1.1; font-weight: normal; overflow-wrap: anywhere; }
        h1 { margin: .4rem 0 0; font-size: clamp(2.4rem, 6vw, 4.5rem); }
        h2 { font-size: 1.75rem; margin: .75rem 0 0; }
        p { color: var(--muted); margin: .65rem 0 1.5rem; overflow-wrap: anywhere; }
        label { display: block; font-size: .9rem; margin-bottom: .35rem; }
        #filter { width: min(100%, 20rem); }
        input { width: 100%; padding: .7rem; border: 1px solid var(--muted); border-radius: .3rem; background: white; font: inherit; }
        button, a { cursor: pointer; color: var(--accent); font: inherit; font-weight: 600; text-underline-offset: .25em; }
        button { padding: .6rem 1rem; border-radius: .3rem; border: 1px solid currentColor; background: transparent; }
        :focus-visible { outline: 3px solid #134f75; outline-offset: 4px; }
        #count { font-size: .9rem; font-variant-numeric: tabular-nums; }
        .films { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 14rem), 1fr)); gap: 2rem 1.5rem; margin-top: 1.5rem; }
        .movie-tile { display: flex; flex-direction: column; min-width: 0; max-width: 23rem; }
        .poster { display: grid; place-items: center; position: relative; aspect-ratio: 2/3; background: #e8e2d6; border-radius: .35rem; overflow: hidden; }
        .poster img { position: absolute; width: 100%; height: 100%; object-fit: cover; }
        .poster span { color: var(--muted); font: italic 4rem Georgia, serif; }
        .number { border-top: 1px solid var(--rule); padding-top: 1rem; margin-top: 1rem; }
        .watch { margin-top: auto; padding: .7rem 1rem; text-decoration: none; background: var(--accent); color: white; border-radius: .3rem; text-align: center; }
        .watch:hover { background: #852819; }
        dialog { width: min(94vw, 56rem); border: none; padding: 1rem; border-radius: .5rem; color: var(--ink); }
        dialog::backdrop { background: rgb(0 0 0 / 80%); }
        dialog form { display: flex; align-items: center; justify-content: space-between; gap: .75rem; }
        dialog h2 { margin: 0; min-width: 0; }
        iframe { display: block; border: 0; width: 100%; aspect-ratio: 16/9; margin: 1rem 0; background: black; }
        @media (max-width: 34rem) {
            .films { justify-items: center; }
            .movie-tile { width: 100%; }
            #filter { width: 100%; }
        }
    </style>
</head>
<body>
    <main>
        <header>
            <div><span class="brand">FRESH TOMATOES</span><h1>Favourite films</h1></div>
            <div id="filter" hidden>
                <label for="query">Search titles and storylines</label>
                <input type="search" id="query" aria-controls="films">
            </div>
        </header>
        <p id="count" role="status"></p>
        <div class="films" id="films">
{movie_tiles}
        </div>
        <button id="clear" hidden>Clear search</button>
    </main>
    <dialog aria-labelledby="trailer-title">
        <form method="dialog">
            <h2 id="trailer-title">Trailer</h2>
            <button autofocus>Close</button>
        </form>
        <iframe title="Film trailer" allowfullscreen></iframe>
        <a target="_blank" rel="noopener">Open on YouTube</a>
    </dialog>
    <script>
        const films = Array.from(document.querySelectorAll('.movie-tile'));
        const query = document.getElementById('query');
        const clear = document.getElementById('clear');
        const count = document.getElementById('count');
        document.getElementById('filter').hidden = !films.length;

        function filterFilms() {
            const term = query.value.trim().toLowerCase();
            let matches = 0;
            for (const film of films) {
                const text = film.querySelector('h2').textContent + ' ' + film.querySelector('p').textContent;
                film.hidden = !text.toLowerCase().includes(term);
                if (!film.hidden) matches++;
            }
            clear.hidden = !term;
            count.textContent = matches ? matches + ' of ' + films.length + (films.length === 1 ? ' film' : ' films')
                : films.length ? 'No films match your search.' : 'No films in this collection.';
        }

        query.addEventListener('input', filterFilms);
        clear.addEventListener('click', () => {
            query.value = '';
            filterFilms();
            query.focus();
        });
        filterFilms();

        for (const image of document.querySelectorAll('.poster img')) {
            if (image.complete && !image.naturalWidth) image.remove();
            else image.addEventListener('error', () => image.remove(), { once: true });
        }

        const dialog = document.querySelector('dialog');
        const player = dialog.querySelector('iframe');
        if (typeof dialog.showModal === 'function') {
            for (const link of document.querySelectorAll('.watch')) {
                link.setAttribute('aria-haspopup', 'dialog');
                link.addEventListener('click', event => {
                    if (event.ctrlKey || event.shiftKey || event.altKey || event.metaKey) return;
                    event.preventDefault();
                    const title = link.closest('article').querySelector('h2').textContent;
                    dialog.querySelector('h2').textContent = title;
                    dialog.querySelector('a').href = link.href;
                    player.title = title + ' trailer';
                    player.src = 'https://www.youtube-nocookie.com/embed/' + link.dataset.video;
                    dialog.showModal();
                });
            }
            dialog.addEventListener('close', () => player.removeAttribute('src'));
        }
    </script>
</body>
</html>
'''


def youtube_id(url):
    try:
        parts = urlsplit(url)
    except ValueError:
        return None
    if parts.scheme not in ('http', 'https'):
        return None
    if parts.hostname == 'youtu.be':
        video = parts.path.lstrip('/')
    elif parts.hostname in ('youtube.com', 'www.youtube.com', 'm.youtube.com'):
        if parts.path == '/watch':
            video = parse_qs(parts.query).get('v', [''])[0]
        elif parts.path.startswith(('/embed/', '/shorts/')):
            video = parts.path.split('/', 2)[2]
        else:
            return None
    else:
        return None
    return video if re.fullmatch(r'[A-Za-z0-9_-]{11}', video) else None


def create_movie_tiles_content(movies):
    tiles = []
    for index, movie in enumerate(movies, 1):
        title = escape(movie.title)
        storyline = escape(movie.storyline)
        image = ''
        if movie.poster_image_url.startswith('https://'):
            image = f'<img src="{escape(movie.poster_image_url)}" alt="" loading="lazy">'
        video = youtube_id(movie.trailer_youtube_url)
        if video:
            action = (
                f'<a class="watch" data-video="{video}" href="https://www.youtube.com/watch?v={video}" '
                f'aria-label="Watch trailer for {title}">Watch trailer</a>'
            )
        else:
            action = '<span>Trailer unavailable</span>'
        tiles.append(f'''            <article class="movie-tile">
                <div class="poster" aria-hidden="true"><span>{index:02}</span>{image}</div>
                <span class="number">FILM {index:02}</span>
                <h2>{title}</h2>
                <p>{storyline}</p>
                {action}
            </article>''')
    return '\n'.join(tiles)


def build_movies_page(movies, output='fresh_tomatoes.html'):
    path = Path(output)
    page = main_page.replace('{movie_tiles}', create_movie_tiles_content(movies))
    path.write_text(page, encoding='utf-8')
    return path.resolve()


def open_movies_page(movies):
    path = build_movies_page(movies)
    webbrowser.open(path.as_uri(), new=2)
