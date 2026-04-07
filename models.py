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




class ParkingLots(Base):
    __tablename__ = "parking_lots"

    lot_id = Column(Integer, primary_key=True, autoincrement=True)
    lot_name = Column(String)
    location = Column(String, nullable=True)


class ParkingSlots(Base):
    __tablename__ = "parking_slots"

    slot_id = Column(Integer, primary_key=True, autoincrement=True)
    lot_id = Column(Integer, nullable=True)
    slot_number = Column(String)
    vehicle_type = Column(String, nullable=True)
    is_available = Column(Boolean, nullable=True)


class Vehicles(Base):
    __tablename__ = "vehicles"

    vehicle_id = Column(Integer, primary_key=True, autoincrement=True)
    vehicle_number = Column(String)
    vehicle_type = Column(String, nullable=True)
    owner_name = Column(String, nullable=True)


class ParkingRecords(Base):
    __tablename__ = "parking_records"

    record_id = Column(Integer, primary_key=True, autoincrement=True)
    vehicle_id = Column(Integer, nullable=True)
    slot_id = Column(Integer, nullable=True)
    entry_time = Column(Time, nullable=True, server_default=text_sql("now()"))
    exit_time = Column(Time, nullable=True, server_default=text_sql("now()"))


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    username = Column(String)
    email = Column(String)
    password = Column(String)
    first_name = Column(String, nullable=True)
    last_name = Column(String, nullable=True)
    updated_at = Column(Time, nullable=True, server_default=text_sql("now()"))


class MaysonPlatformAuthOtp(Base):
    __tablename__ = "mayson_platform_auth_otp"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    otp = Column(String)
    validity = Column(String, nullable=True)
    created_at = Column(Time, server_default=text_sql("now()"))


class MaysonPlatformAuth(Base):
    __tablename__ = "mayson_platform_auth"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    is_verified = Column(String, nullable=True)
    created_at = Column(Time, server_default=text_sql("now()"))


