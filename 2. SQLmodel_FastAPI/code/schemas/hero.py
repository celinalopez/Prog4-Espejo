from typing import Optional
from sqlmodel import SQLModel

class HeroBase(SQLModel):
    name: str
    secret_name: str
    age: Optional[int] = None

class HeroCreate(HeroBase):
    pass



class HeroResponse(HeroBase):
    id: int
    
    
class HeroUpdate(SQLModel):
    # Todos opcionales para permitir updates parciales
    name: Optional[str] = None
    secret_name: Optional[str] = None
    age: Optional[int] = None