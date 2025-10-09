from dataclasses import dataclass, field
from datetime import datetime, date
from typing import List
from enum import Enum
from uuid import uuid4


@dataclass 
class Image:
    image_id: str
    title: str
    description: str
    resolution: str
    format: str
    uploaded_at: date
    price: float
    event_id: str
    uploadr_id: str
    url: str

@dataclass
class License:
    id: str
    type: str
    terms: str

@dataclass
class Category:
    license_id: str
    name: str

@dataclass
class Image_category:
    image_id: str
    category_id: str
    added_at: datetime

@dataclass
class Image_license:
    image_id: str
    license_id: str
    price_override: str   #TBC

@dataclass 
class CartItem:
    image: Image
    quantity: int = 1  #TBC
    id: str = field(default_factory=lambda: str(uuid4()))

    def total_price(self):
        return self.images.price * self.quantity
    
    def increment_quantity(self):
        self.quantity += 1

    def decrement_quantity(self):
        if self.quantity > 1:
            self.quantity -= 1

@dataclass
class Cart:
    cart_id: str
    user_id: str
    items: List[CartItem] = field(default_factory=lambda: [])

    def add_item(self, item: CartItem):
        self.items.append(item)

    def remove_item(self, item_id: str):
        self.items = [item for item in self.items if item.id != item_id]

    def get_item(self, item_id: str):
        for item in self.items:
            if item.id == item_id:
                return item
        return None
    
    def empty(self):
        self.items = []
    
    def total_cost(self):
        return sum(item.total_price() for item in self.items)

@dataclass
class Order:
    order_id: str
    status: str
    user_id: str
    total_amount: float = 0.0
    created_at: datetime = field(default_factory=lambda: datetime.now())


@dataclass
class OrderItem:
    order_id: str
    image_id: str
    license_id: str
    price: float
    quantity: int  #TBC


@dataclass
class User:
    user_id: str
    name: str
    email: str
    password_hash: str
    role: str
    created_at: datetime
    updated_at: datetime

@dataclass
class Payment:
    payment_id: str
    order_id: str
    total_amount: float
    method: str  #TBC
    status: str
    paid_at: datetime

