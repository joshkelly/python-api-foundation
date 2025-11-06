import random
from typing import Annotated

from fastapi import FastAPI, Path, Query
from pydantic import AfterValidator, BaseModel

app = FastAPI()


class Item(BaseModel):
    name: str
    price: float
    tax: float | None = None
    is_offer: bool | None = None


data = {
    "isbn-9781529046137": "The Hitchhiker's Guide to the Galaxy",
    "imdb-tt0371724": "The Hitchhiker's Guide to the Galaxy",
    "isbn-9781439512982": "Isaac Asimov: The Complete Stories, Vol. 2",
}


def check_valid_id(id: str):
    if not id.startswith(("isbn-", "imdb-")):
        raise ValueError('Invalid ID format, it must start with "isbn-" or "imdb-"')
    return id


@app.get("/")
def read_root():
    return {"Hello": "World"}


@app.get("/items/")
async def read_items(
    id: Annotated[str | None, AfterValidator(check_valid_id)] = None,
):
    if id:
        item = data.get(id)
    else:
        id, item = random.choice(list(data.items()))
    return {"id": id, "name": item}


@app.get("/items/{item_id}")
def read_item(
    item_id: Annotated[int, Path(title="The ID of the item to get.")],
    q: Annotated[
        list[str] | None,
        Query(
            alias="item-string",
            title="Query String",
            description="Query string for the items ....",
            max_length=50,
            deprecated=True,
        ),
    ] = None,
    short: bool = False,
):
    item = {"item_id": item_id}
    if q:
        item.update({"q": q})
    if not short:
        item.update({"description": "This is an amazing item that a long description"})
    return item


@app.put("/items/{item_id}")
def update_item(
    item_id: int, item_price: float, item: Item, item_tax: float | None = None
):
    item_dict = item.model_dump()
    if item_tax is not None:
        price_with_tax = item_price + item_tax
        item_dict.update({"price_with_tax": price_with_tax})
    return item_dict
