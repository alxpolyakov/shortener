from fastapi import APIRouter, Request, HTTPException
from fastapi.responses import RedirectResponse
from ..models.url import URLIncoming, URL, URLResponse
from ..db import ActiveSession
from sqlmodel import Session
from shortener.config import settings
from typing import Any


router = APIRouter()


@router.post('/shorten', response_model=URLResponse)
def shorten(request: Request, data: URLIncoming,
            session: Session = ActiveSession):
    _url = data.destination.unicode_string()
    db_item = session.query(URL)\
        .where(URL.destination == _url).first()   # type: ignore
    if db_item is None:
        db_item = URL.from_orm({
            'destination': data.destination.unicode_string()
        })
        session.add(db_item)
        session.commit()
        session.refresh(db_item)
    _data = dict(db_item)
    _data['short_url'] = '%s%s' % (request.base_url, db_item.generate_slug(),)
    resp = URLResponse(**_data)
    return resp


@router.get('/stats/{id_or_slug}', response_model=URLResponse)
def stats(id_or_slug: str, request: Request, session: Session = ActiveSession):
    if id_or_slug.isdecimal():
        _id = int(id_or_slug)
    else:
        _id = URL.slug_to_id(id_or_slug)
    db_item = session.query(URL).where(URL.id == _id).first()  # type: ignore
    if db_item is None:
        raise HTTPException(404, 'Short URL not found')
    data = dict(db_item)
    data['short_url'] = '%s%s' % (request.base_url, db_item.generate_slug(),)
    resp = URLResponse(**data)
    return resp


@router.get('/{slug}')
def redirect(slug: str, session: Session = ActiveSession) -> Any:
    _id = URL.slug_to_id(slug)
    print('ID is: %s' % (_id,))
    db_item = session.query(URL).where(URL.id == _id).first()  # type: ignore
    if db_item is None:
        HTTPException(404, 'Short URL not found')
    assert db_item is not None
    db_item.hits += 1
    session.commit()
    return RedirectResponse(db_item.destination,
                            status_code=settings.get(
                                'REDIRECT_STATUS_CODE', 302
                                )
                            )
