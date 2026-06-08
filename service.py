from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if isinstance(date_string, datetime):
        return date_string
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_branches(
    request: Request,
    db: Session,
):

    query = db.query(models.Branches)

    branches_all = query.all()
    branches_all = (
        [new_data.to_dict() for new_data in branches_all]
        if branches_all
        else branches_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"branches_all": branches_all},
    }
    return res


async def get_universes(
    request: Request,
    db: Session,
):

    query = db.query(models.Universes)

    universes_all = query.all()
    universes_all = (
        [new_data.to_dict() for new_data in universes_all]
        if universes_all
        else universes_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"universes_all": universes_all},
    }
    return res


async def get_timeline_events(
    request: Request,
    db: Session,
):

    query = db.query(models.TimelineEvents)

    timeline_events_all = query.all()
    timeline_events_all = (
        [new_data.to_dict() for new_data in timeline_events_all]
        if timeline_events_all
        else timeline_events_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"timeline_events_all": timeline_events_all},
    }
    return res


async def get_sim_entities(
    request: Request,
    db: Session,
):

    query = db.query(models.SimEntities)

    sim_entities_all = query.all()
    sim_entities_all = (
        [new_data.to_dict() for new_data in sim_entities_all]
        if sim_entities_all
        else sim_entities_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sim_entities_all": sim_entities_all},
    }
    return res


async def get_sim_entities_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SimEntities)
    query = query.filter(and_(models.SimEntities.id == id))

    sim_entities_one = query.first()

    sim_entities_one = (
        (
            sim_entities_one.to_dict()
            if hasattr(sim_entities_one, "to_dict")
            else vars(sim_entities_one)
        )
        if sim_entities_one
        else sim_entities_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sim_entities_one": sim_entities_one},
    }
    return res


async def post_sim_entities(
    request: Request,
    db: Session,
    raw_data: schemas.PostSimEntities,
):
    universe_id: Union[int, float] = raw_data.universe_id
    branch_id: Union[int, float] = raw_data.branch_id
    entity_type: str = raw_data.entity_type
    name: str = raw_data.name
    status: str = raw_data.status
    tick_created: Union[int, float] = raw_data.tick_created
    tick_modified: Union[int, float] = raw_data.tick_modified
    tick_destroyed: Union[int, float] = raw_data.tick_destroyed
    properties: str = raw_data.properties
    parent_entity_id: Union[int, float] = raw_data.parent_entity_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "name": name,
        "status": status,
        "branch_id": branch_id,
        "properties": properties,
        "entity_type": entity_type,
        "universe_id": universe_id,
        "tick_created": tick_created,
        "created_at_dt": created_at_dt,
        "tick_modified": tick_modified,
        "updated_at_dt": updated_at_dt,
        "tick_destroyed": tick_destroyed,
        "parent_entity_id": parent_entity_id,
    }
    new_sim_entities = models.SimEntities(**record_to_be_added)
    db.add(new_sim_entities)
    db.commit()
    db.refresh(new_sim_entities)
    sim_entities_inserted_record = new_sim_entities.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sim_entities_inserted_record": sim_entities_inserted_record},
    }
    return res


async def put_sim_entities_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSimEntitiesId,
):
    id: str = raw_data.id
    universe_id: Union[int, float] = raw_data.universe_id
    branch_id: Union[int, float] = raw_data.branch_id
    entity_type: str = raw_data.entity_type
    name: str = raw_data.name
    status: str = raw_data.status
    tick_created: Union[int, float] = raw_data.tick_created
    tick_modified: Union[int, float] = raw_data.tick_modified
    tick_destroyed: Union[int, float] = raw_data.tick_destroyed
    properties: str = raw_data.properties
    parent_entity_id: Union[int, float] = raw_data.parent_entity_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.SimEntities)
    query = query.filter(and_(models.SimEntities.id == id))
    sim_entities_edited_record = query.first()

    if sim_entities_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "status": status,
            "branch_id": branch_id,
            "properties": properties,
            "entity_type": entity_type,
            "universe_id": universe_id,
            "tick_created": tick_created,
            "created_at_dt": created_at_dt,
            "tick_modified": tick_modified,
            "updated_at_dt": updated_at_dt,
            "tick_destroyed": tick_destroyed,
            "parent_entity_id": parent_entity_id,
        }.items():
            setattr(sim_entities_edited_record, key, value)

        db.commit()

        db.refresh(sim_entities_edited_record)

        sim_entities_edited_record = (
            sim_entities_edited_record.to_dict()
            if hasattr(sim_entities_edited_record, "to_dict")
            else vars(sim_entities_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sim_entities_edited_record": sim_entities_edited_record},
    }
    return res


async def delete_sim_entities_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SimEntities)
    query = query.filter(and_(models.SimEntities.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        sim_entities_deleted = record_to_delete.to_dict()
    else:
        sim_entities_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sim_entities_deleted": sim_entities_deleted},
    }
    return res


async def get_snapshots(
    request: Request,
    db: Session,
):

    query = db.query(models.Snapshots)

    snapshots_all = query.all()
    snapshots_all = (
        [new_data.to_dict() for new_data in snapshots_all]
        if snapshots_all
        else snapshots_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"snapshots_all": snapshots_all},
    }
    return res


async def get_snapshots_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Snapshots)
    query = query.filter(and_(models.Snapshots.id == id))

    snapshots_one = query.first()

    snapshots_one = (
        (
            snapshots_one.to_dict()
            if hasattr(snapshots_one, "to_dict")
            else vars(snapshots_one)
        )
        if snapshots_one
        else snapshots_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"snapshots_one": snapshots_one},
    }
    return res


async def get_universes_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Universes)
    query = query.filter(and_(models.Universes.id == id))

    universes_one = query.first()

    universes_one = (
        (
            universes_one.to_dict()
            if hasattr(universes_one, "to_dict")
            else vars(universes_one)
        )
        if universes_one
        else universes_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"universes_one": universes_one},
    }
    return res


async def get_branches_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Branches)
    query = query.filter(and_(models.Branches.id == id))

    branches_one = query.first()

    branches_one = (
        (
            branches_one.to_dict()
            if hasattr(branches_one, "to_dict")
            else vars(branches_one)
        )
        if branches_one
        else branches_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"branches_one": branches_one},
    }
    return res


async def post_snapshots(
    request: Request,
    db: Session,
    raw_data: schemas.PostSnapshots,
):
    universe_id: Union[int, float] = raw_data.universe_id
    branch_id: Union[int, float] = raw_data.branch_id
    name: str = raw_data.name
    tick: Union[int, float] = raw_data.tick
    age_in_years: Union[int, float] = raw_data.age_in_years
    state_blob: str = raw_data.state_blob
    is_branch_origin: Union[int, float] = raw_data.is_branch_origin
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "name": name,
        "tick": tick,
        "branch_id": branch_id,
        "state_blob": state_blob,
        "universe_id": universe_id,
        "age_in_years": age_in_years,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "is_branch_origin": is_branch_origin,
    }
    new_snapshots = models.Snapshots(**record_to_be_added)
    db.add(new_snapshots)
    db.commit()
    db.refresh(new_snapshots)
    snapshots_inserted_record = new_snapshots.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"snapshots_inserted_record": snapshots_inserted_record},
    }
    return res


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def post_branches(
    request: Request,
    db: Session,
    raw_data: schemas.PostBranches,
):
    universe_id: Union[int, float] = raw_data.universe_id
    parent_branch_id: Union[int, float] = raw_data.parent_branch_id
    origin_snapshot_id: Union[int, float] = raw_data.origin_snapshot_id
    name: str = raw_data.name
    status: str = raw_data.status
    divergence_tick: Union[int, float] = raw_data.divergence_tick
    summary: str = raw_data.summary
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "name": name,
        "status": status,
        "summary": summary,
        "universe_id": universe_id,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "divergence_tick": divergence_tick,
        "parent_branch_id": parent_branch_id,
        "origin_snapshot_id": origin_snapshot_id,
    }
    new_branches = models.Branches(**record_to_be_added)
    db.add(new_branches)
    db.commit()
    db.refresh(new_branches)
    branches_inserted_record = new_branches.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"branches_inserted_record": branches_inserted_record},
    }
    return res


async def put_snapshots_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSnapshotsId,
):
    id: str = raw_data.id
    universe_id: Union[int, float] = raw_data.universe_id
    branch_id: Union[int, float] = raw_data.branch_id
    name: str = raw_data.name
    tick: Union[int, float] = raw_data.tick
    age_in_years: Union[int, float] = raw_data.age_in_years
    state_blob: str = raw_data.state_blob
    is_branch_origin: Union[int, float] = raw_data.is_branch_origin
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Snapshots)
    query = query.filter(and_(models.Snapshots.id == id))
    snapshots_edited_record = query.first()

    if snapshots_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "tick": tick,
            "branch_id": branch_id,
            "state_blob": state_blob,
            "universe_id": universe_id,
            "age_in_years": age_in_years,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "is_branch_origin": is_branch_origin,
        }.items():
            setattr(snapshots_edited_record, key, value)

        db.commit()

        db.refresh(snapshots_edited_record)

        snapshots_edited_record = (
            snapshots_edited_record.to_dict()
            if hasattr(snapshots_edited_record, "to_dict")
            else vars(snapshots_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"snapshots_edited_record": snapshots_edited_record},
    }
    return res


async def delete_snapshots_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Snapshots)
    query = query.filter(and_(models.Snapshots.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        snapshots_deleted = record_to_delete.to_dict()
    else:
        snapshots_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"snapshots_deleted": snapshots_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """DlHPo2FBFpFqC-Uria-Xgl4PCJ80w3JcYttZstAC_t0=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res


async def post_universes(
    request: Request,
    db: Session,
    raw_data: schemas.PostUniverses,
):
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    seed: str = raw_data.seed
    starting_condition: str = raw_data.starting_condition
    current_tick: Union[int, float] = raw_data.current_tick
    age_in_years: Union[int, float] = raw_data.age_in_years
    status: str = raw_data.status
    is_public: Union[int, float] = raw_data.is_public
    public_slug: str = raw_data.public_slug
    physics_laws: str = raw_data.physics_laws
    active_branch_id: Union[int, float] = raw_data.active_branch_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "name": name,
        "seed": seed,
        "status": status,
        "user_id": user_id,
        "is_public": is_public,
        "public_slug": public_slug,
        "age_in_years": age_in_years,
        "current_tick": current_tick,
        "physics_laws": physics_laws,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "active_branch_id": active_branch_id,
        "starting_condition": starting_condition,
    }
    new_universes = models.Universes(**record_to_be_added)
    db.add(new_universes)
    db.commit()
    db.refresh(new_universes)
    universes_inserted_record = new_universes.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"universes_inserted_record": universes_inserted_record},
    }
    return res


async def put_branches_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutBranchesId,
):
    id: str = raw_data.id
    universe_id: Union[int, float] = raw_data.universe_id
    parent_branch_id: Union[int, float] = raw_data.parent_branch_id
    origin_snapshot_id: Union[int, float] = raw_data.origin_snapshot_id
    name: str = raw_data.name
    status: str = raw_data.status
    divergence_tick: Union[int, float] = raw_data.divergence_tick
    summary: str = raw_data.summary
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Branches)
    query = query.filter(and_(models.Branches.id == id))
    branches_edited_record = query.first()

    if branches_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "status": status,
            "summary": summary,
            "universe_id": universe_id,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "divergence_tick": divergence_tick,
            "parent_branch_id": parent_branch_id,
            "origin_snapshot_id": origin_snapshot_id,
        }.items():
            setattr(branches_edited_record, key, value)

        db.commit()

        db.refresh(branches_edited_record)

        branches_edited_record = (
            branches_edited_record.to_dict()
            if hasattr(branches_edited_record, "to_dict")
            else vars(branches_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"branches_edited_record": branches_edited_record},
    }
    return res


async def delete_branches_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Branches)
    query = query.filter(and_(models.Branches.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        branches_deleted = record_to_delete.to_dict()
    else:
        branches_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"branches_deleted": branches_deleted},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    username: str = raw_data.username
    is_verified: Union[int, float] = raw_data.is_verified
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "username": username,
        "is_verified": is_verified,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_universes_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUniversesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    seed: str = raw_data.seed
    starting_condition: str = raw_data.starting_condition
    current_tick: Union[int, float] = raw_data.current_tick
    age_in_years: Union[int, float] = raw_data.age_in_years
    status: str = raw_data.status
    is_public: Union[int, float] = raw_data.is_public
    public_slug: str = raw_data.public_slug
    physics_laws: str = raw_data.physics_laws
    active_branch_id: Union[int, float] = raw_data.active_branch_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Universes)
    query = query.filter(and_(models.Universes.id == id))
    universes_edited_record = query.first()

    if universes_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "seed": seed,
            "status": status,
            "user_id": user_id,
            "is_public": is_public,
            "public_slug": public_slug,
            "age_in_years": age_in_years,
            "current_tick": current_tick,
            "physics_laws": physics_laws,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "active_branch_id": active_branch_id,
            "starting_condition": starting_condition,
        }.items():
            setattr(universes_edited_record, key, value)

        db.commit()

        db.refresh(universes_edited_record)

        universes_edited_record = (
            universes_edited_record.to_dict()
            if hasattr(universes_edited_record, "to_dict")
            else vars(universes_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"universes_edited_record": universes_edited_record},
    }
    return res


async def delete_universes_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Universes)
    query = query.filter(and_(models.Universes.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        universes_deleted = record_to_delete.to_dict()
    else:
        universes_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"universes_deleted": universes_deleted},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    username: str = raw_data.username
    is_verified: Union[int, float] = raw_data.is_verified
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "username": username,
            "is_verified": is_verified,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """DlHPo2FBFpFqC-Uria-Xgl4PCJ80w3JcYttZstAC_t0="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def get_timeline_events_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.TimelineEvents)
    query = query.filter(and_(models.TimelineEvents.id == id))

    timeline_events_one = query.first()

    timeline_events_one = (
        (
            timeline_events_one.to_dict()
            if hasattr(timeline_events_one, "to_dict")
            else vars(timeline_events_one)
        )
        if timeline_events_one
        else timeline_events_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"timeline_events_one": timeline_events_one},
    }
    return res


async def post_timeline_events(
    request: Request,
    db: Session,
    raw_data: schemas.PostTimelineEvents,
):
    universe_id: Union[int, float] = raw_data.universe_id
    branch_id: Union[int, float] = raw_data.branch_id
    tick: Union[int, float] = raw_data.tick
    event_type: str = raw_data.event_type
    severity: Union[int, float] = raw_data.severity
    title: str = raw_data.title
    summary: str = raw_data.summary
    affected_entity_ids: str = raw_data.affected_entity_ids
    cause: str = raw_data.cause
    is_milestone: Union[int, float] = raw_data.is_milestone
    metadata: str = raw_data.metadata
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "tick": tick,
        "cause": cause,
        "title": title,
        "summary": summary,
        "metadata": metadata,
        "severity": severity,
        "branch_id": branch_id,
        "event_type": event_type,
        "universe_id": universe_id,
        "is_milestone": is_milestone,
        "created_at_dt": created_at_dt,
        "affected_entity_ids": affected_entity_ids,
    }
    new_timeline_events = models.TimelineEvents(**record_to_be_added)
    db.add(new_timeline_events)
    db.commit()
    db.refresh(new_timeline_events)
    timeline_events_inserted_record = new_timeline_events.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"timeline_events_inserted_record": timeline_events_inserted_record},
    }
    return res


async def put_timeline_events_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutTimelineEventsId,
):
    id: str = raw_data.id
    universe_id: Union[int, float] = raw_data.universe_id
    branch_id: Union[int, float] = raw_data.branch_id
    tick: Union[int, float] = raw_data.tick
    event_type: str = raw_data.event_type
    severity: Union[int, float] = raw_data.severity
    title: str = raw_data.title
    summary: str = raw_data.summary
    affected_entity_ids: str = raw_data.affected_entity_ids
    cause: str = raw_data.cause
    is_milestone: Union[int, float] = raw_data.is_milestone
    metadata: str = raw_data.metadata
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.TimelineEvents)
    query = query.filter(and_(models.TimelineEvents.id == id))
    timeline_events_edited_record = query.first()

    if timeline_events_edited_record:
        for key, value in {
            "id": id,
            "tick": tick,
            "cause": cause,
            "title": title,
            "summary": summary,
            "metadata": metadata,
            "severity": severity,
            "branch_id": branch_id,
            "event_type": event_type,
            "universe_id": universe_id,
            "is_milestone": is_milestone,
            "created_at_dt": created_at_dt,
            "affected_entity_ids": affected_entity_ids,
        }.items():
            setattr(timeline_events_edited_record, key, value)

        db.commit()

        db.refresh(timeline_events_edited_record)

        timeline_events_edited_record = (
            timeline_events_edited_record.to_dict()
            if hasattr(timeline_events_edited_record, "to_dict")
            else vars(timeline_events_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"timeline_events_edited_record": timeline_events_edited_record},
    }
    return res


async def delete_timeline_events_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.TimelineEvents)
    query = query.filter(and_(models.TimelineEvents.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        timeline_events_deleted = record_to_delete.to_dict()
    else:
        timeline_events_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"timeline_events_deleted": timeline_events_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """DlHPo2FBFpFqC-Uria-Xgl4PCJ80w3JcYttZstAC_t0="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJheXVzaC5zb3RpQG1heXNvbi5kZXYiLCAidXNlcl9pZCI6ICJkMGI0YTIzOGRhODI0ZDY0YTUxMWZjYjE0OTYxM2UzMSIsICJvcmdfaWQiOiAiTkEiLCAic3RhdGUiOiAic2lnbnVwIiwgInJvbGVfbmFtZSI6ICJOQSIsICJyb2xlX2lkIjogIk5BIiwgInBsYW5faWQiOiAiMTAxIiwgImFjY291bnRfdmVyaWZpZWQiOiAiMSIsICJhY2NvdW50X3N0YXR1cyI6ICIxIiwgInVzZXJfbmFtZSI6ICJheXVzaDEyMzQiLCAic2lnbnVwX3F1ZXN0aW9uIjogMywgInRva2VuX2xpbWl0IjogbnVsbCwgInRva2VuX3R5cGUiOiAiYWNjZXNzIiwgImV4cCI6IDE3ODEzNTA2MDgsICJleHBpcnlfdGltZSI6IDE3ODEzNTA2MDh9etPYI9cU58o3lGk8HTnHlvEwR4snH5InjGyVyvljWBNImBqVy2FGTD5pBuEo27I6R_hlmx78Y5iAang7FUOiDA",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://api-release.beemerbenzbentley.site/sigma/api/v1/sso/auth/google/login?collection_id=coll_3f7ec5c2ca7248eeb0e5d5071c4cb3f3",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res
