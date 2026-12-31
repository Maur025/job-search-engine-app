from sqlalchemy.orm import Mapped, mapped_column

from app_server.database.base import Base


class Source(Base):
    __tablename__ = "sources"

    slug: Mapped[str] = mapped_column(unique=True)
    name: Mapped[str]
    website_url: Mapped[str | None]
