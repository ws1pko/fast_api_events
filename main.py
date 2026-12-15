
from pathlib import Path

from fastapi import Depends, FastAPI, HTTPException, Request,status ,Form
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from auth.dependencies import (
    authenticate_user,
    get_current_user,
    get_db,
    get_user,
    get_user_by_email,
)
from auth.routes import router as auth_router
from users.routes import router as users_router
from users.models import User
from events.models import Event

from sqlalchemy.exc import IntegrityError
from auth.utils import (
    ACCESS_TOKEN_EXPIRE_MINUTES,
    create_access_token,
    get_password_hash,
)



from users.models import User

BASE_DIR = Path(__file__).resolve().parent

app = FastAPI(title="Кулиса")
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")
templates = Jinja2Templates(directory=BASE_DIR / "templates")


def rub(value: int) -> str:
    """1800 -> '1 800 ₽' (с неразрывными пробелами)."""
    return f"{value:,}".replace(",", "\u00a0") + "\u00a0₽"


templates.env.filters["rub"] = rub


def render(request: Request, template: str, active: str = "", **context):
    """Общая обёртка: active — пункт меню, который подсвечивается в шапке."""
    context["active"] = active
    return templates.TemplateResponse(request, template, context)




_SEAT = {"v": "vip", "n": "", "x": "x", "s": "sel"}


def _row(label, left, right):
    return {
        "label": label,
        "left": [_SEAT[c] for c in left],
        "right": [_SEAT[c] for c in right],
    }


HALL = [
    _row("А", "vvvvvv", "vvvvvv"),
    _row("Б", "vvxxvv", "vvvvvv"),
    _row("В", "nnnnnn", "nxxnnn"),
    _row("Г", "nnnnxn", "ssnnnn"),
    _row("Д", "xxnnnn", "nnnnnn"),
    _row("Е", "nnnnnn", "nnnxxx"),
    _row("Ж", "nnnnnx", "nnnnnn"),
    _row("З", "nnnnnn", "nnnnnn"),
]

SELECTED_SEATS = [
    {"row": "Г", "seat": 7, "price": 900},
    {"row": "Г", "seat": 8, "price": 900},
]

CART_ITEMS = [
    {"cover": "c1", "title": "Вечер джаза в филармонии",
     "meta": "12 декабря · ряд Г, места 7–8", "price": 1800},
    {"cover": "c2", "title": "«Ревизор»",
     "meta": "14 декабря · ряд 2, место 8", "price": 700},
]

TICKETS = [
    {"category": "Концерт", "title": "Вечер джаза в филармонии", "day": 12,
     "when": "12 декабря, 19:00 · Дворец книги", "seats": "Ряд Г, места 7–8"},
    {"category": "Театр", "title": "«Ревизор»", "day": 14,
     "when": "14 декабря, 18:30 · Драмтеатр", "seats": "Ряд 2, место 8"},
]

ORDERS = [
    {"number": 10482, "date": "28.11.2026", "what": "Вечер джаза, 2 билета", "total": 1800, "paid": True},
    {"number": 10475, "date": "25.11.2026", "what": "«Ревизор», 1 билет", "total": 700, "paid": True},
    {"number": 10391, "date": "14.11.2026", "what": "Стендап, 2 билета", "total": 1200, "paid": False},
    {"number": 10360, "date": "02.11.2026", "what": "Рок-фест, 1 билет", "total": 1200, "paid": True},
]

FAVORITE_IDS = [1, 2, 3, 6]


@app.get("/", response_class=HTMLResponse)
def index(request: Request, db: Session = Depends(get_db)):
    events = db.query(Event).order_by(Event.id).all()

    return render(
        request,
        "index.html",
        "home",
        featured=events[0] if events else None,
        events=events[:3],
    )


# --- Каталог событий ---

@app.get("/events", response_class=HTMLResponse)
def events(request: Request, db: Session = Depends(get_db)):
    events = db.query(Event).order_by(Event.id).all()

    return render(
        request,
        "events.html",
        "catalog",
        events=events,
    )


# --- Страница события ---

@app.get("/events/{event_id}", response_class=HTMLResponse)
def event_page(
    request: Request,
    event_id: int,
    db: Session = Depends(get_db),
):
    event = db.query(Event).filter(Event.id == event_id).first()

    if event is None:
        raise HTTPException(status_code=404, detail="Событие не найдено")

    total = sum(s["price"] for s in SELECTED_SEATS)

    return render(
        request,
        "event.html",
        "catalog",
        event=event,
        hall=HALL,
        seats=SELECTED_SEATS,
        total=total,
    )


# --- Корзина ---

@app.get("/cart", response_class=HTMLResponse)
def cart(request: Request, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == "anna@mail.ru").first()

    if user is None:
        raise HTTPException(status_code=404, detail="Пользователь не найден")

    total = sum(i["price"] for i in CART_ITEMS)

    form = {
        "name": f"{user.first_name} {user.last_name}",
        "email": "anna@mail",
        "phone": "",
    }

    errors = {
        "email": "Введите e-mail полностью, например anna@mail.ru"
    }

    return render(
        request,
        "cart.html",
        "cart",
        items=CART_ITEMS,
        total=total,
        form=form,
        errors=errors,
    )




@app.get("/login", response_class=HTMLResponse)
def login(request: Request):
    return render(request, "auth.html", "", mode="login")


@app.get("/register", response_class=HTMLResponse)
def register(request: Request):
    return render(request, "auth.html", "", mode="register")


@app.get("/logout")
def logout():
    return RedirectResponse("/login")



@app.get("/account", response_class=HTMLResponse)
def account_tickets(request: Request, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == "anna@mail.ru").first()

    if user is None:
        raise HTTPException(status_code=404, detail="Пользователь не найден")

    return render(
        request,
        "account/tickets.html",
        "account",
        section="tickets",
        user=user,
        tickets=TICKETS,
    )


@app.get("/account/orders", response_class=HTMLResponse)
def account_orders(request: Request, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == "anna@mail.ru").first()

    if user is None:
        raise HTTPException(status_code=404, detail="Пользователь не найден")

    return render(
        request,
        "account/orders.html",
        "account",
        section="orders",
        user=user,
        orders=ORDERS,
    )


@app.get("/account/favorites", response_class=HTMLResponse)
def account_favorites(request: Request, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == "anna@mail.ru").first()

    if user is None:
        raise HTTPException(status_code=404, detail="Пользователь не найден")

    events = (
        db.query(Event)
        .filter(Event.id.in_(FAVORITE_IDS))
        .order_by(Event.id)
        .all()
    )

    return render(
        request,
        "account/favorites.html",
        "account",
        section="favorites",
        user=user,
        events=events,
    )


@app.get("/account/profile", response_class=HTMLResponse)
def account_profile(request: Request, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == "anna@mail.ru").first()

    if user is None:
        raise HTTPException(status_code=404, detail="Пользователь не найден")

    return render(
        request,
        "account/profile.html",
        "account",
        section="profile",
        user=user,
    )




app.include_router(auth_router)
app.include_router(users_router)
