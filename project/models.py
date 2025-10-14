from typing import Optional, List
from dataclasses import dataclass, field
from datetime import datetime
from typing import List
from enum import Enum
from uuid import uuid4


@dataclass
class UserInfo:
    id: str
    firstname: str
    surname: str
    email: str


@dataclass
class UserAccount:
    username: str
    password: str
    email: str
    info: UserInfo


@dataclass
class Image:
    id: int
    title: str
    description: Optional[str]
    resolution: Optional[str]
    format: Optional[str]
    file_name: Optional[str]
    uploaded_at: Optional[str]
    price: Optional[float]
    event_id: Optional[int]
    uploader_id: Optional[int]
    url: Optional[str]  

    # Add these new fields with defaults
    views: int = 0
    downloads: int = 0
    tags: List[str] = field(default_factory=list)
    featured_in: List[str] = field(default_factory=list)
    location: Optional[str] = None
    camera: Optional[str] = None
    license: Optional[str] = None
    author: Optional[str] = None
    published: Optional[str] = None
