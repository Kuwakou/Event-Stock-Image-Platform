from dataclasses import dataclass, field
from datetime import datetime, date
from typing import List
from enum import Enum
from uuid import uuid4
from . import mysql
from flask import session

@dataclass
class User:
    id: str
    name: str
    email: str
    password_hash: str
    role: str
    created_at: datetime
    updated_at: datetime

@dataclass
class UserInfo:
    id: str
    name: str
    email: str
    #phone: str
    created_at: datetime
    updated_at: datetime

@dataclass 
class Images:
    id: int
    title: str
    description: str
    resolution: str
    format: str
    uploaded_at: date
    price: float
    event_id: int
    uploadr_id: int
    url: str

@dataclass
class License:
    id: int
    type: str
    terms: str

@dataclass
class Category:
    license_id: int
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
class Cart_items:
    cart_id: int
    image_id: int

    def total_price(self):
        return self.images.price
    
    


@dataclass
class Carts:
    cart_id: int
    user_id: int
    items: List[Cart_items] = field(default_factory=lambda: [])
        #field(default_factory=...) 來確保每個 Carts 物件都有 自己的獨立 list
        #lambda: [] 就是建立一個新的空列表 []


    def add_item(self, item: Cart_items):
        self.items.append(item)

    def remove_item(self,item_id: int):
        self.items = [item for item in self.items if item.id != item_id]
       

    def get_item(self, item_id: int):
        for item in self.items:
            if item.id == item_id:
                return item
        return None
    
    def empty(self):
        self.items = []

@dataclass
class Order:
    order_id: str
    status: str
    user_id: str
    users: UserInfo
    total_amount: float = 0.0
    created_at: datetime = field(default_factory=lambda: datetime.now())


@dataclass
class OrderItem:
    order_id: str
    image_id: str
    license_id: str
    price: float
    quantity: int  #TBC

class OrderStatus(Enum):
    PENDING = 'Pending'
    CONFIRMED = 'paid'
    CANCELLED = 'Cancelled'



@dataclass
class Payment:
    payment_id: str
    order_id: str
    total_amount: float
    method: str  #TBC
    status: str
    paid_at: datetime


def get_user():
    user_dict = session.get('users')
    if user_dict:
        return UserInfo(
            id=str(user_dict['id']),
            username=user_dict['username'],
            email=user_dict['email'],
            phonenumber=user_dict['phonenumber']
        )
    return None

def convert_basket_to_order(basket):
    return Order(
        id=None,
        status=OrderStatus.PENDING,
        user=get_user(),
        total_cost=Carts.total_cost(),
        items=Carts.items
    )


