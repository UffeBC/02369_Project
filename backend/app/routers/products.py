#handles requests with stock
from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select

from ..database import get_session
from ..models import Product, ProductAvailability, ProductCreate, Category, ProductUpdate


router = APIRouter(
    prefix="/api/products",
    tags=["Products"]
)


# Get all bakery products
@router.get("")
def get_products(
    session: Session = Depends(get_session)
):
    return session.exec(select(Product)).all()


# Get one bakery product
@router.get("/{product_id}")
def get_product(
    product_id: int,
    session: Session = Depends(get_session)
):
    product = session.get(Product, product_id)
    if product is None:
        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )
    return product


# Add a new bakery product
@router.post("", status_code=status.HTTP_201_CREATED)
def create_product(
    data: ProductCreate,
    session: Session = Depends(get_session)
):
    # Check that the category exists (if one was given)
    if data.category_id is not None and session.get(Category, data.category_id) is None:
        raise HTTPException(
            status_code=400,
            detail="Category does not exist"
        )

    name = data.name.strip()
    if not name:
        raise HTTPException(status_code=422, detail="Enter a product name.")

    existing_names = {product.name.casefold() for product in session.exec(select(Product))}
    if name.casefold() in existing_names:
        raise HTTPException(status_code=409, detail="A product with this name already exists.")


    product = Product(name=name, category_id=data.category_id)
    session.add(product)
    session.commit()
    session.refresh(product)

    return product


# Edit a bakery product (only the fields that are sent)
@router.patch("/{product_id}")
def update_product(
    product_id: int,
    data: ProductUpdate,
    session: Session = Depends(get_session)
):
    product = session.get(Product, product_id)
    if product is None:
        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )

    # A supplied category can be changed or explicitly cleared with null.
    if "category_id" in data.model_fields_set:
        if data.category_id is not None:
            if session.get(Category, data.category_id) is None:
                raise HTTPException(
                    status_code=400,
                    detail="Category does not exist"
                )
        product.category_id = data.category_id

    # New name: trim, reject blank, reject duplicates of other products
    if data.name is not None:
        name = data.name.strip()
        if not name:
            raise HTTPException(status_code=422, detail="Enter a product name.")

        other_names = {
            p.name.casefold()
            for p in session.exec(select(Product))
            if p.id != product_id
        }
        if name.casefold() in other_names:
            raise HTTPException(status_code=409, detail="A product with this name already exists.")

        product.name = name

    session.add(product)
    session.commit()
    session.refresh(product)
    return product


@router.patch("/{product_id}/availability")
def set_product_availability(
    product_id: int,
    data: ProductAvailability,
    session: Session = Depends(get_session)
):
    product = session.get(Product, product_id)
    if product is None:
        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )

    product.active = data.active
    session.add(product)
    session.commit()
    session.refresh(product)
    return product


@router.delete("/{product_id}", status_code=204, deprecated=True)
def disable_product(product_id: int, session: Session = Depends(get_session)):
    # Retain the product ID and history for clients calling the former delete route.
    set_product_availability(product_id, ProductAvailability(active=False), session)
