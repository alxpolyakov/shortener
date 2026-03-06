from pydantic import BaseModel, HttpUrl, ConfigDict
from sqlmodel import Field, SQLModel
from shortener.config import settings
# from sqlalchemy import Column


class URL(SQLModel, table=True):
    """
    """
    id: int | None = Field(default=None, primary_key=True)
    destination: str = Field(unique=True)
    hits: int = Field(default=0)

    model_config = ConfigDict(
        arbitrary_types_allowed=True)  # type: ignore [assignment]

    def generate_slug(self):
        id_addon = len(settings['ALPHABET']) ** int(settings['MIN_LENGTH'])
        _id = self.id + id_addon
        alphabet = settings['ALPHABET']
        length = len(alphabet)
        slug = []
        while _id:
            index = _id % length
            slug.append(alphabet[index])
            _id //= length
        return ''.join(slug[::-1])

    @staticmethod
    def slug_to_id(slug) -> int:
        m = 1
        alphabet = settings['ALPHABET']
        length = len(alphabet)
        res = 0
        for ch in list(slug)[::-1]:
            idx = alphabet.find(ch)
            res += m * idx
            m *= length
        id_addon = len(settings['ALPHABET']) ** int(settings['MIN_LENGTH'])
        res -= id_addon
        return res


class URLResponse(BaseModel):
    """This the serializer exposed on the API"""

    id: int
    destination: HttpUrl
    hits: int
    short_url: str | None

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)


class URLIncoming(BaseModel):
    """This is the serializer used for POST/PATCH requests"""

    destination: HttpUrl
