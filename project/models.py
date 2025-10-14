from dataclasses import dataclass, field
from typing import Optional, List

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
