from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class Channels(BaseModel):
    user_id: Optional[Union[int, float]]=None
    name: str
    description: Optional[str]=None
    category_id: Optional[Union[int, float]]=None
    stream_key: Optional[str]=None
    is_live: Optional[Union[int, float]]=None
    viewer_count: Optional[Union[int, float]]=None
    follower_count: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadChannels(BaseModel):
    user_id: Optional[Union[int, float]]=None
    name: str
    description: Optional[str]=None
    category_id: Optional[Union[int, float]]=None
    stream_key: Optional[str]=None
    is_live: Optional[Union[int, float]]=None
    viewer_count: Optional[Union[int, float]]=None
    follower_count: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ChatMessages(BaseModel):
    stream_id: Optional[Union[int, float]]=None
    user_id: Optional[Union[int, float]]=None
    content: str
    emotes_used: Optional[str]=None
    is_deleted: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadChatMessages(BaseModel):
    stream_id: Optional[Union[int, float]]=None
    user_id: Optional[Union[int, float]]=None
    content: str
    emotes_used: Optional[str]=None
    is_deleted: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Clips(BaseModel):
    stream_id: Optional[Union[int, float]]=None
    creator_user_id: Optional[Union[int, float]]=None
    title: str
    video_url: str
    thumbnail_url: Optional[str]=None
    duration_seconds: Optional[Union[int, float]]=None
    view_count: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadClips(BaseModel):
    stream_id: Optional[Union[int, float]]=None
    creator_user_id: Optional[Union[int, float]]=None
    title: str
    video_url: str
    thumbnail_url: Optional[str]=None
    duration_seconds: Optional[Union[int, float]]=None
    view_count: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Follows(BaseModel):
    follower_id: Optional[Union[int, float]]=None
    following_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadFollows(BaseModel):
    follower_id: Optional[Union[int, float]]=None
    following_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class StreamCategories(BaseModel):
    name: str
    slug: Optional[str]=None
    box_art_url: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadStreamCategories(BaseModel):
    name: str
    slug: Optional[str]=None
    box_art_url: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class StreamTagLinks(BaseModel):
    stream_id: Optional[Union[int, float]]=None
    tag_id: Optional[Union[int, float]]=None


class ReadStreamTagLinks(BaseModel):
    stream_id: Optional[Union[int, float]]=None
    tag_id: Optional[Union[int, float]]=None
    class Config:
        from_attributes = True


class StreamTags(BaseModel):
    name: str
    created_at_dt: Optional[Any]=None


class ReadStreamTags(BaseModel):
    name: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Streams(BaseModel):
    channel_id: Optional[Union[int, float]]=None
    title: str
    category_id: Optional[Union[int, float]]=None
    tags: Optional[str]=None
    is_live: Optional[Union[int, float]]=None
    started_at_dt: Optional[Any]=None
    ended_at_dt: Optional[Any]=None
    peak_viewers: Optional[Union[int, float]]=None
    vod_url: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadStreams(BaseModel):
    channel_id: Optional[Union[int, float]]=None
    title: str
    category_id: Optional[Union[int, float]]=None
    tags: Optional[str]=None
    is_live: Optional[Union[int, float]]=None
    started_at_dt: Optional[Any]=None
    ended_at_dt: Optional[Any]=None
    peak_viewers: Optional[Union[int, float]]=None
    vod_url: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Subscriptions(BaseModel):
    user_id: Optional[Union[int, float]]=None
    channel_id: Optional[Union[int, float]]=None
    tier: int
    is_active: Optional[Union[int, float]]=None
    started_at_dt: Optional[Any]=None
    ended_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadSubscriptions(BaseModel):
    user_id: Optional[Union[int, float]]=None
    channel_id: Optional[Union[int, float]]=None
    tier: int
    is_active: Optional[Union[int, float]]=None
    started_at_dt: Optional[Any]=None
    ended_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UserProfiles(BaseModel):
    user_id: Optional[Union[int, float]]=None
    username: str
    avatar_url: Optional[str]=None
    bio: Optional[str]=None
    role: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadUserProfiles(BaseModel):
    user_id: Optional[Union[int, float]]=None
    username: str
    avatar_url: Optional[str]=None
    bio: Optional[str]=None
    role: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostSubscriptions(BaseModel):
    user_id: Optional[Union[int, float]]=None
    channel_id: Optional[Union[int, float]]=None
    tier: Union[int, float] = Field(...)
    is_active: Optional[Union[int, float]]=None
    started_at_dt: Optional[str]=None
    ended_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostClips(BaseModel):
    stream_id: Optional[int]=None
    creator_user_id: Optional[int]=None
    title: str = Field(..., max_length=255)
    video_url: str = Field(..., max_length=100)
    thumbnail_url: Optional[str]=None
    duration_seconds: Optional[int]=None
    view_count: Optional[int]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutClipsId(BaseModel):
    id: str = Field(..., max_length=100)
    stream_id: Optional[Union[int, float]]=None
    creator_user_id: Optional[Union[int, float]]=None
    title: str = Field(..., max_length=255)
    video_url: str = Field(..., max_length=100)
    thumbnail_url: Optional[str]=None
    duration_seconds: Optional[Union[int, float]]=None
    view_count: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostFollows(BaseModel):
    follower_id: Optional[Union[int, float]]=None
    following_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutFollowsId(BaseModel):
    id: str = Field(..., max_length=100)
    follower_id: Optional[Union[int, float]]=None
    following_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostChatMessages(BaseModel):
    stream_id: Optional[Union[int, float]]=None
    user_id: Optional[Union[int, float]]=None
    content: str = Field(..., max_length=100)
    emotes_used: Optional[str]=None
    is_deleted: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutChatMessagesId(BaseModel):
    id: str = Field(..., max_length=100)
    stream_id: Optional[Union[int, float]]=None
    user_id: Optional[Union[int, float]]=None
    content: str = Field(..., max_length=100)
    emotes_used: Optional[str]=None
    is_deleted: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostStreamTags(BaseModel):
    name: str = Field(..., max_length=100)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutStreamTagsId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=100)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostStreams(BaseModel):
    channel_id: Optional[Union[int, float]]=None
    title: str = Field(..., max_length=255)
    category_id: Optional[Union[int, float]]=None
    tags: Optional[str]=None
    is_live: Optional[Union[int, float]]=None
    started_at_dt: Optional[str]=None
    ended_at_dt: Optional[str]=None
    peak_viewers: Optional[Union[int, float]]=None
    vod_url: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutStreamsId(BaseModel):
    id: str = Field(..., max_length=100)
    channel_id: Optional[Union[int, float]]=None
    title: str = Field(..., max_length=255)
    category_id: Optional[Union[int, float]]=None
    tags: Optional[str]=None
    is_live: Optional[Union[int, float]]=None
    started_at_dt: Optional[str]=None
    ended_at_dt: Optional[str]=None
    peak_viewers: Optional[Union[int, float]]=None
    vod_url: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUserProfiles(BaseModel):
    user_id: Optional[Union[int, float]]=None
    username: str = Field(..., max_length=255)
    avatar_url: Optional[str]=None
    bio: Optional[str]=None
    role: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUserProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    username: str = Field(..., max_length=255)
    avatar_url: Optional[str]=None
    bio: Optional[str]=None
    role: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostStreamTagLinks(BaseModel):
    stream_id: Optional[Union[int, float]]=None
    tag_id: Optional[Union[int, float]]=None

    class Config:
        from_attributes = True



class PutStreamTagLinksId(BaseModel):
    id: str = Field(..., max_length=100)
    stream_id: Optional[Union[int, float]]=None
    tag_id: Optional[Union[int, float]]=None

    class Config:
        from_attributes = True



class PostChannels(BaseModel):
    user_id: Optional[Union[int, float]]=None
    name: str = Field(..., max_length=255)
    description: Optional[str]=None
    category_id: Optional[Union[int, float]]=None
    stream_key: Optional[str]=None
    is_live: Optional[Union[int, float]]=None
    viewer_count: Optional[Union[int, float]]=None
    follower_count: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutChannelsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    name: str = Field(..., max_length=255)
    description: Optional[str]=None
    category_id: Optional[Union[int, float]]=None
    stream_key: Optional[str]=None
    is_live: Optional[Union[int, float]]=None
    viewer_count: Optional[Union[int, float]]=None
    follower_count: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostStreamCategories(BaseModel):
    name: str = Field(..., max_length=255)
    slug: Optional[str]=None
    box_art_url: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutStreamCategoriesId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=255)
    slug: Optional[str]=None
    box_art_url: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSubscriptionsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    channel_id: Optional[Union[int, float]]=None
    tier: Union[int, float] = Field(...)
    is_active: Optional[Union[int, float]]=None
    started_at_dt: Optional[str]=None
    ended_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetStreamTagLinksIdQueryParams(BaseModel):
    """Query parameter validation for get_stream_tag_links_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSubscriptionsIdQueryParams(BaseModel):
    """Query parameter validation for get_subscriptions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetClipsIdQueryParams(BaseModel):
    """Query parameter validation for get_clips_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteClipsIdQueryParams(BaseModel):
    """Query parameter validation for delete_clips_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetFollowsIdQueryParams(BaseModel):
    """Query parameter validation for get_follows_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteFollowsIdQueryParams(BaseModel):
    """Query parameter validation for delete_follows_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetChatMessagesIdQueryParams(BaseModel):
    """Query parameter validation for get_chat_messages_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetStreamTagsIdQueryParams(BaseModel):
    """Query parameter validation for get_stream_tags_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteStreamTagsIdQueryParams(BaseModel):
    """Query parameter validation for delete_stream_tags_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetStreamsIdQueryParams(BaseModel):
    """Query parameter validation for get_streams_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUserProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_user_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteStreamTagLinksIdQueryParams(BaseModel):
    """Query parameter validation for delete_stream_tag_links_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteChatMessagesIdQueryParams(BaseModel):
    """Query parameter validation for delete_chat_messages_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetChannelsIdQueryParams(BaseModel):
    """Query parameter validation for get_channels_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteChannelsIdQueryParams(BaseModel):
    """Query parameter validation for delete_channels_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetStreamCategoriesIdQueryParams(BaseModel):
    """Query parameter validation for get_stream_categories_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteStreamCategoriesIdQueryParams(BaseModel):
    """Query parameter validation for delete_stream_categories_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSubscriptionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_subscriptions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteStreamsIdQueryParams(BaseModel):
    """Query parameter validation for delete_streams_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
