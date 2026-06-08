from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text as text_sql, Interval
from sqlalchemy.types import Enum
from sqlalchemy.ext.declarative import declarative_base


@as_declarative()
class Base:
    id: int
    __name__: str

    # Auto-generate table name if not provided
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    # Generic to_dict() method
    def to_dict(self):
        """
        Converts the SQLAlchemy model instance to a dictionary, ensuring UUID fields are converted to strings.
        """
        result = {}
        for column in class_mapper(self.__class__).columns:
            value = getattr(self, column.key)
                # Handle UUID fields
            if isinstance(value, uuid.UUID):
                value = str(value)
            # Handle datetime fields
            elif isinstance(value, datetime):
                value = value.isoformat()  # Convert to ISO 8601 string
            # Handle Decimal fields
            elif isinstance(value, Decimal):
                value = float(value)

            result[column.key] = value
        return result




class Branches(Base):
    __tablename__ = "branches"

    id = Column(Integer, primary_key=True, autoincrement=True)
    universe_id = Column(Integer)
    parent_branch_id = Column(Integer, nullable=True)
    origin_snapshot_id = Column(Integer, nullable=True)
    name = Column(String)
    status = Column(String)
    divergence_tick = Column(Integer, nullable=True)
    summary = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class SimEntities(Base):
    __tablename__ = "sim_entities"

    id = Column(Integer, primary_key=True, autoincrement=True)
    universe_id = Column(Integer)
    branch_id = Column(Integer)
    entity_type = Column(String)
    name = Column(String, nullable=True)
    status = Column(String, nullable=True)
    tick_created = Column(Integer, nullable=True)
    tick_modified = Column(Integer, nullable=True)
    tick_destroyed = Column(Integer, nullable=True)
    properties = Column(String, nullable=True)
    parent_entity_id = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Snapshots(Base):
    __tablename__ = "snapshots"

    id = Column(Integer, primary_key=True, autoincrement=True)
    universe_id = Column(Integer)
    branch_id = Column(Integer)
    name = Column(String)
    tick = Column(Integer)
    age_in_years = Column(Integer, nullable=True)
    state_blob = Column(String, nullable=True)
    is_branch_origin = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class TimelineEvents(Base):
    __tablename__ = "timeline_events"

    id = Column(Integer, primary_key=True, autoincrement=True)
    universe_id = Column(Integer)
    branch_id = Column(Integer)
    tick = Column(Integer)
    event_type = Column(String)
    severity = Column(Integer, nullable=True)
    title = Column(String, nullable=True)
    summary = Column(String, nullable=True)
    affected_entity_ids = Column(String, nullable=True)
    cause = Column(String)
    is_milestone = Column(Integer, nullable=True)
    metadata = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Universes(Base):
    __tablename__ = "universes"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    name = Column(String)
    seed = Column(String, nullable=True)
    starting_condition = Column(String, nullable=True)
    current_tick = Column(Integer)
    age_in_years = Column(Integer, nullable=True)
    status = Column(String)
    is_public = Column(Integer, nullable=True)
    public_slug = Column(String, nullable=True)
    physics_laws = Column(String, nullable=True)
    active_branch_id = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    username = Column(String, nullable=True)
    is_verified = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


