from fastapi import FastAPI, HTTPException, Response, status, Depends, Request, Query, Form
from fastapi.responses import RedirectResponse, JSONResponse
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import uvicorn
from starlette.templating import Jinja2Templates
from starlette.staticfiles import StaticFiles
from sqlalchemy import select
from sqlalchemy.orm import joinedload
from database import session, Product, User, Category, Order
from models import UserRegister, UserLoginRequest, TokenResponse
from authx import AuthX, AuthXConfig
from decimal import Decimal

app = FastAPI()
app.mount("/static", StaticFiles(directory="static"), name="static")

config = AuthXConfig()
config.JWT_SECRET_KEY = "SECRET_KEY"
config.JWT_ACCESS_COOKIE_NAME = "access_token"
config.JWT_TOKEN_LOCATION = ["cookies"]
security = AuthX(config)

security_header = HTTPBearer()

templates = Jinja2Templates(directory="templates")


@app.get("/")
def index(request: Request):
    with session() as sess:
        result = sess.execute(
            select(Product).options(joinedload(Product.category))
        )
        products = result.scalars().unique().all()
        data = [
            
            [p.id, p.category_id, p.category.name if p.category else None, p.name, p.description, p.price, p.photo]
            for p in products
        ]
    return templates.TemplateResponse(request=request, name="index.html", context={"data": data})



@app.get("/catalog")
def catalog(request: Request, category: str = Query(None)):
    with session() as sess:
        result = sess.execute(
            select(Product).options(joinedload(Product.category))
        )
        all_products = result.scalars().unique().all()

        categories_result = sess.execute(select(Category))
        categories = categories_result.scalars().all()

        products = all_products
        if category:
            products = [p for p in all_products if p.category and p.category.name == category]

        data = [
            [p.id, p.category_id, p.category.name if p.category else None, p.name, p.description, p.price, p.photo]
            for p in products
        ]
    return templates.TemplateResponse(request=request, name="catalog.html", context={"data": data, "categories": categories, "current_category": category})



@app.get("/login")
def login_page(request: Request):
    return templates.TemplateResponse(request=request, name="login.html")

@app.get("/cart")
def cart_page(request: Request):
    with session() as db:
        result = db.execute(
            select(Order).where(Order.status == "in_cart").options(
                joinedload(Order.product).joinedload(Product.category)
            )
        )
        cart_items = result.unique().scalars().all()
        cart_data = []
        total = Decimal("0")
        for item in cart_items:
            cat_name = item.product.category.name if item.product.category else None
            cart_data.append({
                "id": item.id,
                "product_id": item.product.id,
                "product_name": item.product.name,
                "product_description": item.product.description or "",
                "product_photo": item.product.photo,
                "price": float(item.product.price),
                "category": cat_name,
                "quantity": item.quantity,
                "total": float(item.total_price),
            })
            total += item.total_price
    return templates.TemplateResponse(
        request=request, name="cart.html",
        context={"items": cart_data, "total": float(total)}
    )


@app.post("/cart/add")
def add_to_cart(product_id: int = Form(...)):
    with session() as db:
        product = db.scalars(
            select(Product).where(Product.id == product_id)
        ).first()
        if not product:
            raise HTTPException(status_code=404, detail="Товар не найден")

        existing = db.scalars(
            select(Order).where(
                Order.product_id == product_id,
                Order.status == "in_cart"
            )
        ).first()

        if existing:
            existing.quantity += 1
            existing.total_price = Decimal(str(product.price)) * existing.quantity
        else:
            db.add(Order(
                product_id=product_id,
                status="in_cart",
                quantity=1,
                total_price=product.price
            ))
        db.commit()
    return RedirectResponse(url="/cart", status_code=303)


@app.get("/cart/remove/{order_id}")
def remove_from_cart(order_id: int):
    with session() as db:
        order = db.scalars(
            select(Order).where(Order.id == order_id)
        ).first()
        if order:
            db.delete(order)
            db.commit()
    return RedirectResponse(url="/cart", status_code=303)


@app.get("/cart/quantity/{order_id}/{action}")
def change_quantity(order_id: int, action: str):
    with session() as db:
        order = db.scalars(
            select(Order).where(Order.id == order_id)
        ).first()
        if not order:
            raise HTTPException(status_code=404, detail="Запись не найдена")

        if action == "+1":
            order.quantity += 1
        elif action == "-1":
            if order.quantity > 1:
                order.quantity -= 1
            else:
                db.delete(order)
        order.total_price = Decimal(str(order.product.price)) * order.quantity
        db.commit()
    return RedirectResponse(url="/cart", status_code=303)

@app.get("/register")
def register_page(request: Request):
    return templates.TemplateResponse(request=request, name="register.html")


@app.get("/secret")
def secret_page(request: Request):
    return templates.TemplateResponse(request=request, name="secret.html")



@app.post("/register")
def register_user(user: UserRegister):
    with session() as db:
        exists_email = db.scalars(
            select(User).where(User.email == user.email)
        ).first()
        if exists_email:
            raise HTTPException(status_code=400, detail="Такой email уже зарегистрирован")

        exists_login = db.scalars(
            select(User).where(User.login == user.login)
        ).first()
        if exists_login:
            raise HTTPException(status_code=400, detail="Такой логин уже занят")

        db.add(User(login=user.login, email=user.email, password=user.password))
        db.commit()
    return {"ok": True}



@app.post("/login", response_model=TokenResponse)
def login_user(user: UserLoginRequest, response: Response):
    with session() as db:
        data = db.scalars(
            select(User).where(User.email == user.email)
        ).first()
        if not data or data.password != user.password:
            raise HTTPException(status_code=401, detail="Неверный email или пароль")
        token = security.create_access_token(uid=str(data.id))
        response.set_cookie(config.JWT_ACCESS_COOKIE_NAME, token)\
    
    return {"token": token}



@app.get("/ssecret", dependencies=[Depends(security.access_token_required)])
def get_secret():
    return {"ssecret": "секретик"}



