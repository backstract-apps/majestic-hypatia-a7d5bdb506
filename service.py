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


async def get_stream_tag_links(
    request: Request,
    db: Session,
):

    query = db.query(models.StreamTagLinks)

    stream_tag_links_all = query.all()
    stream_tag_links_all = (
        [new_data.to_dict() for new_data in stream_tag_links_all]
        if stream_tag_links_all
        else stream_tag_links_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"stream_tag_links_all": stream_tag_links_all},
    }
    return res


async def get_stream_tag_links_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.StreamTagLinks)
    query = query.filter(and_(models.StreamTagLinks.id == id))

    stream_tag_links_one = query.first()

    stream_tag_links_one = (
        (
            stream_tag_links_one.to_dict()
            if hasattr(stream_tag_links_one, "to_dict")
            else vars(stream_tag_links_one)
        )
        if stream_tag_links_one
        else stream_tag_links_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"stream_tag_links_one": stream_tag_links_one},
    }
    return res


async def get_subscriptions(
    request: Request,
    db: Session,
):

    query = db.query(models.Subscriptions)

    subscriptions_all = query.all()
    subscriptions_all = (
        [new_data.to_dict() for new_data in subscriptions_all]
        if subscriptions_all
        else subscriptions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"subscriptions_all": subscriptions_all},
    }
    return res


async def get_subscriptions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Subscriptions)
    query = query.filter(and_(models.Subscriptions.id == id))

    subscriptions_one = query.first()

    subscriptions_one = (
        (
            subscriptions_one.to_dict()
            if hasattr(subscriptions_one, "to_dict")
            else vars(subscriptions_one)
        )
        if subscriptions_one
        else subscriptions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"subscriptions_one": subscriptions_one},
    }
    return res


async def post_subscriptions(
    request: Request,
    db: Session,
    raw_data: schemas.PostSubscriptions,
):
    user_id: Union[int, float] = raw_data.user_id
    channel_id: Union[int, float] = raw_data.channel_id
    tier: Union[int, float] = raw_data.tier
    is_active: Union[int, float] = raw_data.is_active
    started_at_dt: str = convert_to_datetime(raw_data.started_at_dt)
    ended_at_dt: str = convert_to_datetime(raw_data.ended_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "tier": tier,
        "user_id": user_id,
        "is_active": is_active,
        "channel_id": channel_id,
        "ended_at_dt": ended_at_dt,
        "created_at_dt": created_at_dt,
        "started_at_dt": started_at_dt,
    }
    new_subscriptions = models.Subscriptions(**record_to_be_added)
    db.add(new_subscriptions)
    db.commit()
    db.refresh(new_subscriptions)
    subscriptions_inserted_record = new_subscriptions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"subscriptions_inserted_record": subscriptions_inserted_record},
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

    secret_key = """eDqLWWUY-3cKVq6CJPOmdeP-Y0YwnyU0wvQSnO1XEh4="""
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


async def get_clips(
    request: Request,
    db: Session,
):

    query = db.query(models.Clips)

    clips_all = query.all()
    clips_all = (
        [new_data.to_dict() for new_data in clips_all] if clips_all else clips_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"clips_all": clips_all},
    }
    return res


async def get_clips_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Clips)
    query = query.filter(and_(models.Clips.id == id))

    clips_one = query.first()

    clips_one = (
        (clips_one.to_dict() if hasattr(clips_one, "to_dict") else vars(clips_one))
        if clips_one
        else clips_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"clips_one": clips_one},
    }
    return res


async def post_clips(
    request: Request,
    db: Session,
    raw_data: schemas.PostClips,
):
    stream_id: Union[int, float] = raw_data.stream_id
    creator_user_id: Union[int, float] = raw_data.creator_user_id
    title: str = raw_data.title
    video_url: str = raw_data.video_url
    thumbnail_url: str = raw_data.thumbnail_url
    duration_seconds: Union[int, float] = raw_data.duration_seconds
    view_count: Union[int, float] = raw_data.view_count
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "title": title,
        "stream_id": stream_id,
        "video_url": video_url,
        "view_count": view_count,
        "created_at_dt": created_at_dt,
        "thumbnail_url": thumbnail_url,
        "creator_user_id": creator_user_id,
        "duration_seconds": duration_seconds,
    }
    new_clips = models.Clips(**record_to_be_added)
    db.add(new_clips)
    db.commit()
    db.refresh(new_clips)
    clips_inserted_record = new_clips.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"clips_inserted_record": clips_inserted_record},
    }
    return res


async def put_clips_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutClipsId,
):
    id: str = raw_data.id
    stream_id: Union[int, float] = raw_data.stream_id
    creator_user_id: Union[int, float] = raw_data.creator_user_id
    title: str = raw_data.title
    video_url: str = raw_data.video_url
    thumbnail_url: str = raw_data.thumbnail_url
    duration_seconds: Union[int, float] = raw_data.duration_seconds
    view_count: Union[int, float] = raw_data.view_count
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Clips)
    query = query.filter(and_(models.Clips.id == id))
    clips_edited_record = query.first()

    if clips_edited_record:
        for key, value in {
            "id": id,
            "title": title,
            "stream_id": stream_id,
            "video_url": video_url,
            "view_count": view_count,
            "created_at_dt": created_at_dt,
            "thumbnail_url": thumbnail_url,
            "creator_user_id": creator_user_id,
            "duration_seconds": duration_seconds,
        }.items():
            setattr(clips_edited_record, key, value)

        db.commit()

        db.refresh(clips_edited_record)

        clips_edited_record = (
            clips_edited_record.to_dict()
            if hasattr(clips_edited_record, "to_dict")
            else vars(clips_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"clips_edited_record": clips_edited_record},
    }
    return res


async def delete_clips_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Clips)
    query = query.filter(and_(models.Clips.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        clips_deleted = record_to_delete.to_dict()
    else:
        clips_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"clips_deleted": clips_deleted},
    }
    return res


async def get_follows(
    request: Request,
    db: Session,
):

    query = db.query(models.Follows)

    follows_all = query.all()
    follows_all = (
        [new_data.to_dict() for new_data in follows_all] if follows_all else follows_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"follows_all": follows_all},
    }
    return res


async def get_follows_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Follows)
    query = query.filter(and_(models.Follows.id == id))

    follows_one = query.first()

    follows_one = (
        (
            follows_one.to_dict()
            if hasattr(follows_one, "to_dict")
            else vars(follows_one)
        )
        if follows_one
        else follows_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"follows_one": follows_one},
    }
    return res


async def post_follows(
    request: Request,
    db: Session,
    raw_data: schemas.PostFollows,
):
    follower_id: Union[int, float] = raw_data.follower_id
    following_id: Union[int, float] = raw_data.following_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "follower_id": follower_id,
        "following_id": following_id,
        "created_at_dt": created_at_dt,
    }
    new_follows = models.Follows(**record_to_be_added)
    db.add(new_follows)
    db.commit()
    db.refresh(new_follows)
    follows_inserted_record = new_follows.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"follows_inserted_record": follows_inserted_record},
    }
    return res


async def put_follows_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutFollowsId,
):
    id: str = raw_data.id
    follower_id: Union[int, float] = raw_data.follower_id
    following_id: Union[int, float] = raw_data.following_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Follows)
    query = query.filter(and_(models.Follows.id == id))
    follows_edited_record = query.first()

    if follows_edited_record:
        for key, value in {
            "id": id,
            "follower_id": follower_id,
            "following_id": following_id,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(follows_edited_record, key, value)

        db.commit()

        db.refresh(follows_edited_record)

        follows_edited_record = (
            follows_edited_record.to_dict()
            if hasattr(follows_edited_record, "to_dict")
            else vars(follows_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"follows_edited_record": follows_edited_record},
    }
    return res


async def delete_follows_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Follows)
    query = query.filter(and_(models.Follows.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        follows_deleted = record_to_delete.to_dict()
    else:
        follows_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"follows_deleted": follows_deleted},
    }
    return res


async def get_chat_messages(
    request: Request,
    db: Session,
):

    query = db.query(models.ChatMessages)

    chat_messages_all = query.all()
    chat_messages_all = (
        [new_data.to_dict() for new_data in chat_messages_all]
        if chat_messages_all
        else chat_messages_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"chat_messages_all": chat_messages_all},
    }
    return res


async def get_chat_messages_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ChatMessages)
    query = query.filter(and_(models.ChatMessages.id == id))

    chat_messages_one = query.first()

    chat_messages_one = (
        (
            chat_messages_one.to_dict()
            if hasattr(chat_messages_one, "to_dict")
            else vars(chat_messages_one)
        )
        if chat_messages_one
        else chat_messages_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"chat_messages_one": chat_messages_one},
    }
    return res


async def post_chat_messages(
    request: Request,
    db: Session,
    raw_data: schemas.PostChatMessages,
):
    stream_id: Union[int, float] = raw_data.stream_id
    user_id: Union[int, float] = raw_data.user_id
    content: str = raw_data.content
    emotes_used: str = raw_data.emotes_used
    is_deleted: Union[int, float] = raw_data.is_deleted
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "content": content,
        "user_id": user_id,
        "stream_id": stream_id,
        "is_deleted": is_deleted,
        "emotes_used": emotes_used,
        "created_at_dt": created_at_dt,
    }
    new_chat_messages = models.ChatMessages(**record_to_be_added)
    db.add(new_chat_messages)
    db.commit()
    db.refresh(new_chat_messages)
    chat_messages_inserted_record = new_chat_messages.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"chat_messages_inserted_record": chat_messages_inserted_record},
    }
    return res


async def put_chat_messages_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutChatMessagesId,
):
    id: str = raw_data.id
    stream_id: Union[int, float] = raw_data.stream_id
    user_id: Union[int, float] = raw_data.user_id
    content: str = raw_data.content
    emotes_used: str = raw_data.emotes_used
    is_deleted: Union[int, float] = raw_data.is_deleted
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.ChatMessages)
    query = query.filter(and_(models.ChatMessages.id == id))
    chat_messages_edited_record = query.first()

    if chat_messages_edited_record:
        for key, value in {
            "id": id,
            "content": content,
            "user_id": user_id,
            "stream_id": stream_id,
            "is_deleted": is_deleted,
            "emotes_used": emotes_used,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(chat_messages_edited_record, key, value)

        db.commit()

        db.refresh(chat_messages_edited_record)

        chat_messages_edited_record = (
            chat_messages_edited_record.to_dict()
            if hasattr(chat_messages_edited_record, "to_dict")
            else vars(chat_messages_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"chat_messages_edited_record": chat_messages_edited_record},
    }
    return res


async def get_stream_tags(
    request: Request,
    db: Session,
):

    query = db.query(models.StreamTags)

    stream_tags_all = query.all()
    stream_tags_all = (
        [new_data.to_dict() for new_data in stream_tags_all]
        if stream_tags_all
        else stream_tags_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"stream_tags_all": stream_tags_all},
    }
    return res


async def get_stream_tags_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.StreamTags)
    query = query.filter(and_(models.StreamTags.id == id))

    stream_tags_one = query.first()

    stream_tags_one = (
        (
            stream_tags_one.to_dict()
            if hasattr(stream_tags_one, "to_dict")
            else vars(stream_tags_one)
        )
        if stream_tags_one
        else stream_tags_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"stream_tags_one": stream_tags_one},
    }
    return res


async def post_stream_tags(
    request: Request,
    db: Session,
    raw_data: schemas.PostStreamTags,
):
    name: str = raw_data.name
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {"name": name, "created_at_dt": created_at_dt}
    new_stream_tags = models.StreamTags(**record_to_be_added)
    db.add(new_stream_tags)
    db.commit()
    db.refresh(new_stream_tags)
    stream_tags_inserted_record = new_stream_tags.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"stream_tags_inserted_record": stream_tags_inserted_record},
    }
    return res


async def put_stream_tags_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutStreamTagsId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.StreamTags)
    query = query.filter(and_(models.StreamTags.id == id))
    stream_tags_edited_record = query.first()

    if stream_tags_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(stream_tags_edited_record, key, value)

        db.commit()

        db.refresh(stream_tags_edited_record)

        stream_tags_edited_record = (
            stream_tags_edited_record.to_dict()
            if hasattr(stream_tags_edited_record, "to_dict")
            else vars(stream_tags_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"stream_tags_edited_record": stream_tags_edited_record},
    }
    return res


async def delete_stream_tags_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.StreamTags)
    query = query.filter(and_(models.StreamTags.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        stream_tags_deleted = record_to_delete.to_dict()
    else:
        stream_tags_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"stream_tags_deleted": stream_tags_deleted},
    }
    return res


async def get_streams(
    request: Request,
    db: Session,
):

    query = db.query(models.Streams)

    streams_all = query.all()
    streams_all = (
        [new_data.to_dict() for new_data in streams_all] if streams_all else streams_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"streams_all": streams_all},
    }
    return res


async def get_streams_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Streams)
    query = query.filter(and_(models.Streams.id == id))

    streams_one = query.first()

    streams_one = (
        (
            streams_one.to_dict()
            if hasattr(streams_one, "to_dict")
            else vars(streams_one)
        )
        if streams_one
        else streams_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"streams_one": streams_one},
    }
    return res


async def post_streams(
    request: Request,
    db: Session,
    raw_data: schemas.PostStreams,
):
    channel_id: Union[int, float] = raw_data.channel_id
    title: str = raw_data.title
    category_id: Union[int, float] = raw_data.category_id
    tags: str = raw_data.tags
    is_live: Union[int, float] = raw_data.is_live
    started_at_dt: str = convert_to_datetime(raw_data.started_at_dt)
    ended_at_dt: str = convert_to_datetime(raw_data.ended_at_dt)
    peak_viewers: Union[int, float] = raw_data.peak_viewers
    vod_url: str = raw_data.vod_url
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "tags": tags,
        "title": title,
        "is_live": is_live,
        "vod_url": vod_url,
        "channel_id": channel_id,
        "category_id": category_id,
        "ended_at_dt": ended_at_dt,
        "peak_viewers": peak_viewers,
        "created_at_dt": created_at_dt,
        "started_at_dt": started_at_dt,
        "updated_at_dt": updated_at_dt,
    }
    new_streams = models.Streams(**record_to_be_added)
    db.add(new_streams)
    db.commit()
    db.refresh(new_streams)
    streams_inserted_record = new_streams.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"streams_inserted_record": streams_inserted_record},
    }
    return res


async def put_streams_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutStreamsId,
):
    id: str = raw_data.id
    channel_id: Union[int, float] = raw_data.channel_id
    title: str = raw_data.title
    category_id: Union[int, float] = raw_data.category_id
    tags: str = raw_data.tags
    is_live: Union[int, float] = raw_data.is_live
    started_at_dt: str = convert_to_datetime(raw_data.started_at_dt)
    ended_at_dt: str = convert_to_datetime(raw_data.ended_at_dt)
    peak_viewers: Union[int, float] = raw_data.peak_viewers
    vod_url: str = raw_data.vod_url
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Streams)
    query = query.filter(and_(models.Streams.id == id))
    streams_edited_record = query.first()

    if streams_edited_record:
        for key, value in {
            "id": id,
            "tags": tags,
            "title": title,
            "is_live": is_live,
            "vod_url": vod_url,
            "channel_id": channel_id,
            "category_id": category_id,
            "ended_at_dt": ended_at_dt,
            "peak_viewers": peak_viewers,
            "created_at_dt": created_at_dt,
            "started_at_dt": started_at_dt,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(streams_edited_record, key, value)

        db.commit()

        db.refresh(streams_edited_record)

        streams_edited_record = (
            streams_edited_record.to_dict()
            if hasattr(streams_edited_record, "to_dict")
            else vars(streams_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"streams_edited_record": streams_edited_record},
    }
    return res


async def get_user_profiles(
    request: Request,
    db: Session,
):

    query = db.query(models.UserProfiles)

    user_profiles_all = query.all()
    user_profiles_all = (
        [new_data.to_dict() for new_data in user_profiles_all]
        if user_profiles_all
        else user_profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_all": user_profiles_all},
    }
    return res


async def get_user_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))

    user_profiles_one = query.first()

    user_profiles_one = (
        (
            user_profiles_one.to_dict()
            if hasattr(user_profiles_one, "to_dict")
            else vars(user_profiles_one)
        )
        if user_profiles_one
        else user_profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_one": user_profiles_one},
    }
    return res


async def post_user_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserProfiles,
):
    user_id: Union[int, float] = raw_data.user_id
    username: str = raw_data.username
    avatar_url: str = raw_data.avatar_url
    bio: str = raw_data.bio
    role: str = raw_data.role
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "bio": bio,
        "role": role,
        "user_id": user_id,
        "username": username,
        "avatar_url": avatar_url,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
    }
    new_user_profiles = models.UserProfiles(**record_to_be_added)
    db.add(new_user_profiles)
    db.commit()
    db.refresh(new_user_profiles)
    user_profiles_inserted_record = new_user_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_inserted_record": user_profiles_inserted_record},
    }
    return res


async def put_user_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserProfilesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    username: str = raw_data.username
    avatar_url: str = raw_data.avatar_url
    bio: str = raw_data.bio
    role: str = raw_data.role
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))
    user_profiles_edited_record = query.first()

    if user_profiles_edited_record:
        for key, value in {
            "id": id,
            "bio": bio,
            "role": role,
            "user_id": user_id,
            "username": username,
            "avatar_url": avatar_url,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(user_profiles_edited_record, key, value)

        db.commit()

        db.refresh(user_profiles_edited_record)

        user_profiles_edited_record = (
            user_profiles_edited_record.to_dict()
            if hasattr(user_profiles_edited_record, "to_dict")
            else vars(user_profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_edited_record": user_profiles_edited_record},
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
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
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


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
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


async def post_stream_tag_links(
    request: Request,
    db: Session,
    raw_data: schemas.PostStreamTagLinks,
):
    stream_id: Union[int, float] = raw_data.stream_id
    tag_id: Union[int, float] = raw_data.tag_id

    record_to_be_added = {"tag_id": tag_id, "stream_id": stream_id}
    new_stream_tag_links = models.StreamTagLinks(**record_to_be_added)
    db.add(new_stream_tag_links)
    db.commit()
    db.refresh(new_stream_tag_links)
    stream_tag_links_inserted_record = new_stream_tag_links.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"stream_tag_links_inserted_record": stream_tag_links_inserted_record},
    }
    return res


async def put_stream_tag_links_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutStreamTagLinksId,
):
    id: str = raw_data.id
    stream_id: Union[int, float] = raw_data.stream_id
    tag_id: Union[int, float] = raw_data.tag_id

    query = db.query(models.StreamTagLinks)
    query = query.filter(and_(models.StreamTagLinks.id == id))
    stream_tag_links_edited_record = query.first()

    if stream_tag_links_edited_record:
        for key, value in {"id": id, "tag_id": tag_id, "stream_id": stream_id}.items():
            setattr(stream_tag_links_edited_record, key, value)

        db.commit()

        db.refresh(stream_tag_links_edited_record)

        stream_tag_links_edited_record = (
            stream_tag_links_edited_record.to_dict()
            if hasattr(stream_tag_links_edited_record, "to_dict")
            else vars(stream_tag_links_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"stream_tag_links_edited_record": stream_tag_links_edited_record},
    }
    return res


async def delete_stream_tag_links_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.StreamTagLinks)
    query = query.filter(and_(models.StreamTagLinks.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        stream_tag_links_deleted = record_to_delete.to_dict()
    else:
        stream_tag_links_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"stream_tag_links_deleted": stream_tag_links_deleted},
    }
    return res


async def delete_chat_messages_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ChatMessages)
    query = query.filter(and_(models.ChatMessages.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        chat_messages_deleted = record_to_delete.to_dict()
    else:
        chat_messages_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"chat_messages_deleted": chat_messages_deleted},
    }
    return res


async def get_channels(
    request: Request,
    db: Session,
):

    query = db.query(models.Channels)

    channels_all = query.all()
    channels_all = (
        [new_data.to_dict() for new_data in channels_all]
        if channels_all
        else channels_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"channels_all": channels_all},
    }
    return res


async def get_channels_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Channels)
    query = query.filter(and_(models.Channels.id == id))

    channels_one = query.first()

    channels_one = (
        (
            channels_one.to_dict()
            if hasattr(channels_one, "to_dict")
            else vars(channels_one)
        )
        if channels_one
        else channels_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"channels_one": channels_one},
    }
    return res


async def post_channels(
    request: Request,
    db: Session,
    raw_data: schemas.PostChannels,
):
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    description: str = raw_data.description
    category_id: Union[int, float] = raw_data.category_id
    stream_key: str = raw_data.stream_key
    is_live: Union[int, float] = raw_data.is_live
    viewer_count: Union[int, float] = raw_data.viewer_count
    follower_count: Union[int, float] = raw_data.follower_count
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "name": name,
        "is_live": is_live,
        "user_id": user_id,
        "stream_key": stream_key,
        "category_id": category_id,
        "description": description,
        "viewer_count": viewer_count,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "follower_count": follower_count,
    }
    new_channels = models.Channels(**record_to_be_added)
    db.add(new_channels)
    db.commit()
    db.refresh(new_channels)
    channels_inserted_record = new_channels.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"channels_inserted_record": channels_inserted_record},
    }
    return res


async def put_channels_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutChannelsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    description: str = raw_data.description
    category_id: Union[int, float] = raw_data.category_id
    stream_key: str = raw_data.stream_key
    is_live: Union[int, float] = raw_data.is_live
    viewer_count: Union[int, float] = raw_data.viewer_count
    follower_count: Union[int, float] = raw_data.follower_count
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Channels)
    query = query.filter(and_(models.Channels.id == id))
    channels_edited_record = query.first()

    if channels_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "is_live": is_live,
            "user_id": user_id,
            "stream_key": stream_key,
            "category_id": category_id,
            "description": description,
            "viewer_count": viewer_count,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "follower_count": follower_count,
        }.items():
            setattr(channels_edited_record, key, value)

        db.commit()

        db.refresh(channels_edited_record)

        channels_edited_record = (
            channels_edited_record.to_dict()
            if hasattr(channels_edited_record, "to_dict")
            else vars(channels_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"channels_edited_record": channels_edited_record},
    }
    return res


async def delete_channels_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Channels)
    query = query.filter(and_(models.Channels.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        channels_deleted = record_to_delete.to_dict()
    else:
        channels_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"channels_deleted": channels_deleted},
    }
    return res


async def get_stream_categories(
    request: Request,
    db: Session,
):

    query = db.query(models.StreamCategories)

    stream_categories_all = query.all()
    stream_categories_all = (
        [new_data.to_dict() for new_data in stream_categories_all]
        if stream_categories_all
        else stream_categories_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"stream_categories_all": stream_categories_all},
    }
    return res


async def get_stream_categories_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.StreamCategories)
    query = query.filter(and_(models.StreamCategories.id == id))

    stream_categories_one = query.first()

    stream_categories_one = (
        (
            stream_categories_one.to_dict()
            if hasattr(stream_categories_one, "to_dict")
            else vars(stream_categories_one)
        )
        if stream_categories_one
        else stream_categories_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"stream_categories_one": stream_categories_one},
    }
    return res


async def post_stream_categories(
    request: Request,
    db: Session,
    raw_data: schemas.PostStreamCategories,
):
    name: str = raw_data.name
    slug: str = raw_data.slug
    box_art_url: str = raw_data.box_art_url
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "name": name,
        "slug": slug,
        "box_art_url": box_art_url,
        "created_at_dt": created_at_dt,
    }
    new_stream_categories = models.StreamCategories(**record_to_be_added)
    db.add(new_stream_categories)
    db.commit()
    db.refresh(new_stream_categories)
    stream_categories_inserted_record = new_stream_categories.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "stream_categories_inserted_record": stream_categories_inserted_record
        },
    }
    return res


async def put_stream_categories_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutStreamCategoriesId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    slug: str = raw_data.slug
    box_art_url: str = raw_data.box_art_url
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.StreamCategories)
    query = query.filter(and_(models.StreamCategories.id == id))
    stream_categories_edited_record = query.first()

    if stream_categories_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "slug": slug,
            "box_art_url": box_art_url,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(stream_categories_edited_record, key, value)

        db.commit()

        db.refresh(stream_categories_edited_record)

        stream_categories_edited_record = (
            stream_categories_edited_record.to_dict()
            if hasattr(stream_categories_edited_record, "to_dict")
            else vars(stream_categories_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"stream_categories_edited_record": stream_categories_edited_record},
    }
    return res


async def delete_stream_categories_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.StreamCategories)
    query = query.filter(and_(models.StreamCategories.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        stream_categories_deleted = record_to_delete.to_dict()
    else:
        stream_categories_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"stream_categories_deleted": stream_categories_deleted},
    }
    return res


async def delete_user_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_profiles_deleted = record_to_delete.to_dict()
    else:
        user_profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_deleted": user_profiles_deleted},
    }
    return res


async def put_subscriptions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSubscriptionsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    channel_id: Union[int, float] = raw_data.channel_id
    tier: Union[int, float] = raw_data.tier
    is_active: Union[int, float] = raw_data.is_active
    started_at_dt: str = convert_to_datetime(raw_data.started_at_dt)
    ended_at_dt: str = convert_to_datetime(raw_data.ended_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Subscriptions)
    query = query.filter(and_(models.Subscriptions.id == id))
    subscriptions_edited_record = query.first()

    if subscriptions_edited_record:
        for key, value in {
            "id": id,
            "tier": tier,
            "user_id": user_id,
            "is_active": is_active,
            "channel_id": channel_id,
            "ended_at_dt": ended_at_dt,
            "created_at_dt": created_at_dt,
            "started_at_dt": started_at_dt,
        }.items():
            setattr(subscriptions_edited_record, key, value)

        db.commit()

        db.refresh(subscriptions_edited_record)

        subscriptions_edited_record = (
            subscriptions_edited_record.to_dict()
            if hasattr(subscriptions_edited_record, "to_dict")
            else vars(subscriptions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"subscriptions_edited_record": subscriptions_edited_record},
    }
    return res


async def delete_subscriptions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Subscriptions)
    query = query.filter(and_(models.Subscriptions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        subscriptions_deleted = record_to_delete.to_dict()
    else:
        subscriptions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"subscriptions_deleted": subscriptions_deleted},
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

    secret_key = """eDqLWWUY-3cKVq6CJPOmdeP-Y0YwnyU0wvQSnO1XEh4="""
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


async def delete_streams_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Streams)
    query = query.filter(and_(models.Streams.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        streams_deleted = record_to_delete.to_dict()
    else:
        streams_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"streams_deleted": streams_deleted},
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
            """eDqLWWUY-3cKVq6CJPOmdeP-Y0YwnyU0wvQSnO1XEh4=""",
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
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJrZXNoYXYuc2hhcm1hQG5vdm9zdGFjay5jb20iLCAidXNlcl9pZCI6ICI0NGFjNTA2NmRiODE0ZWZjYmI2ZDJlZDY1ZDRiYjk2OCIsICJvcmdfaWQiOiAiTkEiLCAic3RhdGUiOiAic2lnbnVwIiwgInJvbGVfbmFtZSI6ICJOQSIsICJyb2xlX2lkIjogIk5BIiwgInBsYW5faWQiOiAiMTAxIiwgImFjY291bnRfdmVyaWZpZWQiOiAiMSIsICJhY2NvdW50X3N0YXR1cyI6ICIwIiwgInVzZXJfbmFtZSI6ICI0NGFjNTA2NmRiODE0ZWZjYmI2ZDJlZDY1ZDRiYjk2OCIsICJzaWdudXBfcXVlc3Rpb24iOiAzLCAidG9rZW5fbGltaXQiOiBudWxsLCAidG9rZW5fdHlwZSI6ICJhY2Nlc3MiLCAiZXhwIjogMTc4MTkzNzg3NCwgImV4cGlyeV90aW1lIjogMTc4MTkzNzg3NH2ryMzip-XnsEsl_3BrQ4z6S5JcXMcTpVTVTyraDTlTQDXU7G7G2D3OnXhdUlt3WLPX4QJw-_FWAKfZduPUbFYP",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://api-release.beemerbenzbentley.site/sigma/api/v1/sso/auth/google/login?collection_id=coll_00faff3436b44524860a1715b618feb9",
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
