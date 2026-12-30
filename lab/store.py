from datetime import datetime, timezone
from uuid import uuid4
from sqlalchemy import Column, MetaData, String, Table, JSON, create_engine, select
from sqlalchemy.dialects.sqlite import insert
from fastapi import HTTPException

meta = MetaData()
docs = Table(
    "documents",
    meta,
    Column("kind", String, primary_key=True),
    Column("id", String, primary_key=True),
    Column("created", String, index=True),
    Column("body", JSON, nullable=False),
)


def now():
    return datetime.now(timezone.utc).isoformat()


class Store:
    def __init__(self, root):
        root.mkdir(exist_ok=True, parents=True)
        self.db = create_engine(f"sqlite:///{root.resolve().as_posix()}/lab.sqlite3")
        meta.create_all(self.db)

    def put(self, kind, data):
        row = {"id": uuid4().hex, "created": now(), **data}
        stmt = insert(docs).values(kind=kind, id=row["id"], created=row["created"], body=row)
        with self.db.begin() as conn:
            conn.execute(
                stmt.on_conflict_do_update(index_elements=["kind", "id"], set_={"body": row})
            )
        return row

    def get(self, kind, id):
        with self.db.connect() as conn:
            value = conn.scalar(select(docs.c.body).where(docs.c.kind == kind, docs.c.id == id))
        if value is None:
            raise HTTPException(404, f"{kind.capitalize()} not found")
        return value

    def all(self, kind):
        with self.db.connect() as conn:
            return list(
                conn.scalars(
                    select(docs.c.body).where(docs.c.kind == kind).order_by(docs.c.created.desc())
                )
            )

    def remove(self, kind, id):
        self.get(kind, id)
        with self.db.begin() as conn:
            conn.execute(docs.delete().where(docs.c.kind == kind, docs.c.id == id))
