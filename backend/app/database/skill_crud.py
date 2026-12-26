from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database.models import Skill


def get_all_skills(db: Session) -> list[Skill]:
    return list(db.scalars(select(Skill)).all())


def get_skill_by_id(db: Session, skill_id: int) -> Skill | None:
    return db.get(Skill, skill_id)


#  Search Skills by name: using part of a skill's name to search for it
def get_skills_by_name(db: Session, name: str) -> list[Skill]:
    normalized_name = name.strip().casefold()
    if not normalized_name:
         return []
    query = (select(Skill).where(Skill.normalized_name.contains(normalized_name, autoescape=True))
             .order_by(Skill.name.asc()))
    return list(db.scalars(query).all())


# assume that the skill does not exist
def create_skill(db: Session, name: str) -> Skill:
        normalized_name = name.strip().casefold()
        skill = Skill(name=name, normalized_name=normalized_name)
        db.add(skill)
        db.flush()
        return skill


# get multiple skills by their names
def get_skills_by_names(db: Session, names: list[str]) -> list[Skill]:
    normalized_names = {normalized for name in names
                        if (normalized := name.strip().casefold())}

    if not normalized_names:
         return []
    
    query = (select(Skill).where(Skill.normalized_name.in_(normalized_names)).order_by(Skill.name.asc()))
    return list(db.scalars(query).all())


def update_skill(db: Session, skill_id: int, new_name: str) -> Skill | None:
    skill = get_skill_by_id(db, skill_id)
    if skill is None:
        return None
    normalized_name = new_name.strip().casefold()
    setattr(skill, "name", new_name)
    setattr(skill, "normalized_name", normalized_name)
    db.commit()
    db.refresh(skill)
    return skill
