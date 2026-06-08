from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class Branches(BaseModel):
    universe_id: int
    parent_branch_id: Optional[Union[int, float]]=None
    origin_snapshot_id: Optional[Union[int, float]]=None
    name: str
    status: str
    divergence_tick: Optional[Union[int, float]]=None
    summary: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadBranches(BaseModel):
    universe_id: int
    parent_branch_id: Optional[Union[int, float]]=None
    origin_snapshot_id: Optional[Union[int, float]]=None
    name: str
    status: str
    divergence_tick: Optional[Union[int, float]]=None
    summary: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class SimEntities(BaseModel):
    universe_id: int
    branch_id: int
    entity_type: str
    name: Optional[str]=None
    status: Optional[str]=None
    tick_created: Optional[Union[int, float]]=None
    tick_modified: Optional[Union[int, float]]=None
    tick_destroyed: Optional[Union[int, float]]=None
    properties: Optional[str]=None
    parent_entity_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadSimEntities(BaseModel):
    universe_id: int
    branch_id: int
    entity_type: str
    name: Optional[str]=None
    status: Optional[str]=None
    tick_created: Optional[Union[int, float]]=None
    tick_modified: Optional[Union[int, float]]=None
    tick_destroyed: Optional[Union[int, float]]=None
    properties: Optional[str]=None
    parent_entity_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Snapshots(BaseModel):
    universe_id: int
    branch_id: int
    name: str
    tick: int
    age_in_years: Optional[Union[int, float]]=None
    state_blob: Optional[str]=None
    is_branch_origin: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadSnapshots(BaseModel):
    universe_id: int
    branch_id: int
    name: str
    tick: int
    age_in_years: Optional[Union[int, float]]=None
    state_blob: Optional[str]=None
    is_branch_origin: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class TimelineEvents(BaseModel):
    universe_id: int
    branch_id: int
    tick: int
    event_type: str
    severity: Optional[Union[int, float]]=None
    title: Optional[str]=None
    summary: Optional[str]=None
    affected_entity_ids: Optional[str]=None
    cause: str
    is_milestone: Optional[Union[int, float]]=None
    metadata: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadTimelineEvents(BaseModel):
    universe_id: int
    branch_id: int
    tick: int
    event_type: str
    severity: Optional[Union[int, float]]=None
    title: Optional[str]=None
    summary: Optional[str]=None
    affected_entity_ids: Optional[str]=None
    cause: str
    is_milestone: Optional[Union[int, float]]=None
    metadata: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Universes(BaseModel):
    user_id: int
    name: str
    seed: Optional[str]=None
    starting_condition: Optional[str]=None
    current_tick: int
    age_in_years: Optional[Union[int, float]]=None
    status: str
    is_public: Optional[Union[int, float]]=None
    public_slug: Optional[str]=None
    physics_laws: Optional[str]=None
    active_branch_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadUniverses(BaseModel):
    user_id: int
    name: str
    seed: Optional[str]=None
    starting_condition: Optional[str]=None
    current_tick: int
    age_in_years: Optional[Union[int, float]]=None
    status: str
    is_public: Optional[Union[int, float]]=None
    public_slug: Optional[str]=None
    physics_laws: Optional[str]=None
    active_branch_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    username: Optional[str]=None
    is_verified: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    username: Optional[str]=None
    is_verified: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostSimEntities(BaseModel):
    universe_id: Union[int, float] = Field(...)
    branch_id: Union[int, float] = Field(...)
    entity_type: str = Field(..., max_length=30)
    name: Optional[str]=None
    status: Optional[str]=None
    tick_created: Optional[Union[int, float]]=None
    tick_modified: Optional[Union[int, float]]=None
    tick_destroyed: Optional[Union[int, float]]=None
    properties: Optional[str]=None
    parent_entity_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSimEntitiesId(BaseModel):
    id: str = Field(..., max_length=100)
    universe_id: Union[int, float] = Field(...)
    branch_id: Union[int, float] = Field(...)
    entity_type: str = Field(..., max_length=30)
    name: Optional[str]=None
    status: Optional[str]=None
    tick_created: Optional[Union[int, float]]=None
    tick_modified: Optional[Union[int, float]]=None
    tick_destroyed: Optional[Union[int, float]]=None
    properties: Optional[str]=None
    parent_entity_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSnapshots(BaseModel):
    universe_id: Union[int, float] = Field(...)
    branch_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=255)
    tick: Union[int, float] = Field(...)
    age_in_years: Optional[Union[int, float]]=None
    state_blob: Optional[str]=None
    is_branch_origin: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostBranches(BaseModel):
    universe_id: Union[int, float] = Field(...)
    parent_branch_id: Optional[Union[int, float]]=None
    origin_snapshot_id: Optional[Union[int, float]]=None
    name: str = Field(..., max_length=255)
    status: str = Field(..., max_length=20)
    divergence_tick: Optional[Union[int, float]]=None
    summary: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSnapshotsId(BaseModel):
    id: str = Field(..., max_length=100)
    universe_id: Union[int, float] = Field(...)
    branch_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=255)
    tick: Union[int, float] = Field(...)
    age_in_years: Optional[Union[int, float]]=None
    state_blob: Optional[str]=None
    is_branch_origin: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUniverses(BaseModel):
    user_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=100)
    seed: Optional[str]=None
    starting_condition: Optional[str]=None
    current_tick: Union[int, float] = Field(...)
    age_in_years: Optional[Union[int, float]]=None
    status: str = Field(..., max_length=20)
    is_public: Optional[Union[int, float]]=None
    public_slug: Optional[str]=None
    physics_laws: Optional[str]=None
    active_branch_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutBranchesId(BaseModel):
    id: str = Field(..., max_length=100)
    universe_id: Union[int, float] = Field(...)
    parent_branch_id: Optional[Union[int, float]]=None
    origin_snapshot_id: Optional[Union[int, float]]=None
    name: str = Field(..., max_length=255)
    status: str = Field(..., max_length=20)
    divergence_tick: Optional[Union[int, float]]=None
    summary: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    username: Optional[str]=None
    is_verified: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUniversesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=100)
    seed: Optional[str]=None
    starting_condition: Optional[str]=None
    current_tick: Union[int, float] = Field(...)
    age_in_years: Optional[Union[int, float]]=None
    status: str = Field(..., max_length=20)
    is_public: Optional[Union[int, float]]=None
    public_slug: Optional[str]=None
    physics_laws: Optional[str]=None
    active_branch_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    username: Optional[str]=None
    is_verified: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostTimelineEvents(BaseModel):
    universe_id: Union[int, float] = Field(...)
    branch_id: Union[int, float] = Field(...)
    tick: Union[int, float] = Field(...)
    event_type: str = Field(..., max_length=30)
    severity: Optional[Union[int, float]]=None
    title: Optional[str]=None
    summary: Optional[str]=None
    affected_entity_ids: Optional[str]=None
    cause: str = Field(..., max_length=20)
    is_milestone: Optional[Union[int, float]]=None
    metadata: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutTimelineEventsId(BaseModel):
    id: str = Field(..., max_length=100)
    universe_id: Union[int, float] = Field(...)
    branch_id: Union[int, float] = Field(...)
    tick: Union[int, float] = Field(...)
    event_type: str = Field(..., max_length=30)
    severity: Optional[Union[int, float]]=None
    title: Optional[str]=None
    summary: Optional[str]=None
    affected_entity_ids: Optional[str]=None
    cause: str = Field(..., max_length=20)
    is_milestone: Optional[Union[int, float]]=None
    metadata: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetSimEntitiesIdQueryParams(BaseModel):
    """Query parameter validation for get_sim_entities_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSimEntitiesIdQueryParams(BaseModel):
    """Query parameter validation for delete_sim_entities_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSnapshotsIdQueryParams(BaseModel):
    """Query parameter validation for get_snapshots_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUniversesIdQueryParams(BaseModel):
    """Query parameter validation for get_universes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetBranchesIdQueryParams(BaseModel):
    """Query parameter validation for get_branches_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSnapshotsIdQueryParams(BaseModel):
    """Query parameter validation for delete_snapshots_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteBranchesIdQueryParams(BaseModel):
    """Query parameter validation for delete_branches_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUniversesIdQueryParams(BaseModel):
    """Query parameter validation for delete_universes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetTimelineEventsIdQueryParams(BaseModel):
    """Query parameter validation for get_timeline_events_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteTimelineEventsIdQueryParams(BaseModel):
    """Query parameter validation for delete_timeline_events_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
