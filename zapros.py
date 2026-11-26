from database import session, Product, Category, engine, Base

Base.metadata.create_all(engine)

with session() as db:
    db.query(Product).delete()
    db.query(Category).delete()
    db.commit()
    
    cat_human = Category(name="человек")
    cat_fruit = Category(name="фрукт")
    cat_veg = Category(name="овощ")
    cat_snack = Category(name="снэки")
    db.add_all([cat_human, cat_fruit, cat_veg, cat_snack])
    db.flush()  

    products = [
        Product(name="андрей", category_id=cat_human.id, description="65кг", price=12, photo="/static/assets/nigers.webp"),
        Product(name="Бананы", category_id=cat_fruit.id, description="1кг", price=99, photo="/static/assets/ban.webp"),
        Product(name="Лук", category_id=cat_veg.id, description="1кг", price=30, photo="/static/assets/lyk.webp"),
        Product(name="Капуста брюссельская", category_id=cat_veg.id, description="1 шт", price=200, photo="/static/assets/kat.webp"),
        Product(name="Морская капуста", category_id=cat_snack.id, description="1 шт", price=200, photo="/static/assets/mor_kap.webp"),
        Product(name="Киви", category_id=cat_fruit.id, description="1 кг", price=130, photo="/static/assets/kiwi.webp"),
        Product(name="брусничные палочки", category_id=cat_snack.id, description="1 шт", price=1, photo="/static/assets/pal_brys.webp"),
    ]

    db.add_all(products)
    db.commit()
