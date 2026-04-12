from sqlmodel import Session, select
from models.hero import Hero
from schemas.hero import HeroCreate, HeroUpdate

def create_hero(session: Session, data: HeroCreate) -> Hero:
    # El servicio recibe la sesión y los datos ya validados
    hero = Hero.model_validate(data)

    # La transacción se controla acá
    session.add(hero)
    session.commit()
    session.refresh(hero)

    return hero


def get_hero_by_id(session: Session, hero_id: int) -> Hero:
    # session.get genera un SELECT ... LIMIT 1
    hero = session.get(Hero, hero_id)

    if not hero:
        raise ValueError("Hero not found")

    return hero




def list_heroes(session: Session) -> list[Hero]:
    # Construimos una consulta explícita usando SQLModel / SQLAlchemy.
    # select(Hero) indica:
    # "Quiero seleccionar todas las filas de la tabla asociada al modelo Hero".
    statement = select(Hero)

    # session.exec(statement) envía la consulta a la base de datos.
    result = session.exec(statement)

    # Cada fila de la base se convierte en un objeto Hero.
    heroes = result.all()

    return heroes

def update_hero(session: Session, hero_id: int, data: HeroUpdate) -> Hero:

    hero = session.get(Hero, hero_id)
    if not hero:
        raise ValueError("Hero not found")

    # Solo se actualizan los campos enviados
    update_data = data.model_dump(exclude_unset=True)

    # Recorremos los datos que llegaron para la actualización.
    # update_data es un diccionario con pares {nombre_del_campo: nuevo_valor}
    for field, value in update_data.items():

        # setattr es una función built-in de Python que permite
        # asignar dinámicamente un atributo a un objeto.
        #
        # Equivale exactamente a hacer:
        # hero.name = "Nuevo nombre"
        # hero.age = 35
        # pero sin hardcodear los campos.
        #
        # Esto nos permite:
        # - actualizar solo los campos enviados
        # - evitar sobrescribir valores que no cambiaron
        # - reutilizar el código para cualquier modelo similar
        setattr(hero, field, value)

    session.add(hero)
    session.commit()
    session.refresh(hero)

    return hero


def delete_hero(session: Session, hero_id: int) -> None:
    hero = session.get(Hero, hero_id)
    if not hero:
        raise ValueError("Hero not found")

    # El servicio decide que el borrado es válido
    session.delete(hero)
    session.commit()