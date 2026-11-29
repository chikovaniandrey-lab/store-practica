from database import session, Product, Category, engine, Base
from sqlalchemy import delete

Base.metadata.create_all(engine)

with session() as db:
    db.execute(delete(Product))
    db.execute(delete(Category))
    db.commit()

    
    cat_fruit = Category(name="фрукт")
    cat_veg = Category(name="овощ")
    cat_snack = Category(name="снэки")
    cat_drink = Category(name="напитки")
    cat_icecream = Category(name="мороженое")
    db.add_all([cat_drink, cat_fruit, cat_veg, cat_snack, cat_icecream,])
    db.flush()  

    products = [
        Product(name="Сникерс", category_id=cat_snack.id, description="1 шт", price=120, photo="/static/assets/nigers.webp"),
        Product(name="Бананы", category_id=cat_fruit.id, description="1кг", price=99, photo="/static/assets/ban.webp"),
        Product(name="Лук", category_id=cat_veg.id, description="1кг", price=30, photo="/static/assets/lyk.webp"),
        Product(name="Капуста брюссельская", category_id=cat_veg.id, description="1 шт", price=200, photo="/static/assets/kat.webp"),
        Product(name="Морская капуста", category_id=cat_snack.id, description="1 шт", price=200, photo="/static/assets/mor_kap.webp"),
        Product(name="Киви", category_id=cat_fruit.id, description="1 кг", price=130, photo="/static/assets/kiwi.webp"),
        Product(name="брусничные палочки", category_id=cat_snack.id, description="1 шт", price=1, photo="/static/assets/pal_brys.webp"),
        Product(name="Ананас", category_id=cat_fruit.id, description="1 кг", price=160, photo="/static/assets/ananas.webp"),
        Product(name="Брокали", category_id=cat_veg.id, description="1 кг", price=10000000, photo="/static/assets/brokaly.webp"),
        Product(name="Кола", category_id=cat_drink.id, description="1 шт", price=1, photo="/static/assets/kola.webp"),
        Product(name="Квас", category_id=cat_drink.id, description="1 шт", price=50, photo="/static/assets/kvas.webp"),
        Product(name="Малина", category_id=cat_fruit.id, description="1 кг", price=300, photo="/static/assets/malina.webp"),
        Product(name="Морс", category_id=cat_drink.id, description="1 шт", price=80, photo="/static/assets/morc.webp"),
        Product(name="Рожок", category_id=cat_icecream.id, description="1 шт", price=70, photo="/static/assets/rohok.webp"),
        Product(name="Сэндвич", category_id=cat_icecream.id, description="1 шт", price=90, photo="/static/assets/send.webp"),
        Product(name="Ведро", category_id=cat_icecream.id, description="1 шт", price=400, photo="/static/assets/vedro.webp"),
        Product(name="гранат", category_id=cat_fruit.id, description="1 кг", price=300, photo="/static/assets/granat.webp"),
        Product(name="Картошка", category_id=cat_veg.id, description="1 кг", price=60, photo="/static/assets/kartoh.webp"),
        Product(name="Желе", category_id=cat_snack.id, description="1 шт", price=50, photo="/static/assets/shele.webp"),
        Product(name="Слива", category_id=cat_fruit.id, description="1 кг", price=70, photo="/static/assets/sliva.webp"),
    ]

    db.add_all(products)
    db.commit()

