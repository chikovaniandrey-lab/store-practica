from fastapi import FastAPI, HTTPException, Response, status, Depends, Request
from fastapi.responses import RedirectResponse
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import uvicorn
from starlette.templating import Jinja2Templates
from starlette.staticfiles import StaticFiles
from sqlalchemy import select
from sqlalchemy.orm import joinedload
from database import session, Product, User, Category
from models import UserRegister, UserLoginRequest, TokenResponse
from authx import AuthX, AuthXConfig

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
def catalog(request: Request):
    with session() as sess:
        result = sess.execute(
            select(Product).options(joinedload(Product.category))
        )
        products = result.scalars().unique().all()
        data = [
            [p.id, p.category_id, p.category.name if p.category else None, p.name, p.description, p.price, p.photo]
            for p in products
        ]
    return templates.TemplateResponse(request=request, name="catalog.html", context={"data": data})



@app.get("/login")
def login_page(request: Request):
    return templates.TemplateResponse(request=request, name="login.html")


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



