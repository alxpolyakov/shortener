from shortener.config import settings
from shortener.db import engine
from sqlmodel import Session, select
from shortener.models.url import URL


urls = [
    'https://ya.ru/',
    'https://www.google.com/',
    'https://mail.ru/',
    'http://stackoverflow.com/',
    'https://habr.com/'
]


def test_url_create(api_client):
    for url in urls:
        response = api_client.post(
            "/shorten",
            json={
                "destination": url
            },
        )
        assert response.status_code == 200
        result = response.json()
        assert result["short_url"] is not None


bad_slug_list = [
    'aaaaaaaaaaaaaaa',
    'bbbbbbbbbb',
    'ccccccccccccc'
]

def test_redirect(api_client):
    session = Session(engine)
    hits = {}
    for el in session.exec(select(URL)).all():
        hits[el.id] = el.hits
        resp = api_client.get('/%s' % (el.generate_slug(),))
        assert resp.url == el.destination

    for el in bad_slug_list:
        resp = api_client.get('/%s' % (el,))
        assert resp.status_code == 404
