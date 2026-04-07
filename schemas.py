from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class ParkingLots(BaseModel):
    lot_name: str
    location: Optional[str]=None


class ReadParkingLots(BaseModel):
    lot_name: str
    location: Optional[str]=None
    class Config:
        from_attributes = True


class ParkingSlots(BaseModel):
    lot_id: Optional[Union[int, float]]=None
    slot_number: str
    vehicle_type: Optional[str]=None
    is_available: Optional[bool]=None


class ReadParkingSlots(BaseModel):
    lot_id: Optional[Union[int, float]]=None
    slot_number: str
    vehicle_type: Optional[str]=None
    is_available: Optional[bool]=None
    class Config:
        from_attributes = True


class Vehicles(BaseModel):
    vehicle_number: str
    vehicle_type: Optional[str]=None
    owner_name: Optional[str]=None


class ReadVehicles(BaseModel):
    vehicle_number: str
    vehicle_type: Optional[str]=None
    owner_name: Optional[str]=None
    class Config:
        from_attributes = True


class ParkingRecords(BaseModel):
    vehicle_id: Optional[Union[int, float]]=None
    slot_id: Optional[Union[int, float]]=None
    entry_time: Optional[datetime.time]=None
    exit_time: Optional[datetime.time]=None


class ReadParkingRecords(BaseModel):
    vehicle_id: Optional[Union[int, float]]=None
    slot_id: Optional[Union[int, float]]=None
    entry_time: Optional[datetime.time]=None
    exit_time: Optional[datetime.time]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    username: str
    email: str
    password: str
    first_name: Optional[str]=None
    last_name: Optional[str]=None
    updated_at: Optional[datetime.time]=None


class ReadUsers(BaseModel):
    username: str
    email: str
    password: str
    first_name: Optional[str]=None
    last_name: Optional[str]=None
    updated_at: Optional[datetime.time]=None
    class Config:
        from_attributes = True


class MaysonPlatformAuthOtp(BaseModel):
    email: str
    otp: str
    validity: Optional[str]=None
    created_at: datetime.time


class ReadMaysonPlatformAuthOtp(BaseModel):
    email: str
    otp: str
    validity: Optional[str]=None
    created_at: datetime.time
    class Config:
        from_attributes = True


class MaysonPlatformAuth(BaseModel):
    email: str
    password: str
    is_verified: Optional[str]=None
    created_at: datetime.time


class ReadMaysonPlatformAuth(BaseModel):
    email: str
    password: str
    is_verified: Optional[str]=None
    created_at: datetime.time
    class Config:
        from_attributes = True




class PostParkingLots(BaseModel):
    lot_name: str = Field(..., max_length=100)
    location: Optional[str]=None

    class Config:
        from_attributes = True



class PutParkingLotsLotId(BaseModel):
    lot_id: Union[int, float] = Field(...)
    lot_name: str = Field(..., max_length=100)
    location: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuth2faEmailVerify(BaseModel):
    email: str = Field(..., max_length=100)
    otp: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuth2faEmailRegister(BaseModel):
    username: str = Field(..., max_length=100)
    first_name: str = Field(..., max_length=100)
    last_name: str = Field(..., max_length=100)
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostParkingRecords(BaseModel):
    vehicle_id: Optional[int]=None
    slot_id: Optional[int]=None
    entry_time: Optional[Any]=None
    exit_time: Optional[Any]=None

    class Config:
        from_attributes = True



class PutParkingRecordsRecordId(BaseModel):
    record_id: int = Field(...)
    vehicle_id: Optional[int]=None
    slot_id: Optional[int]=None
    entry_time: Optional[Any]=None
    exit_time: Optional[Any]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthOtpEmailLogin(BaseModel):
    email: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostParkingSlots(BaseModel):
    lot_id: Optional[Union[int, float]]=None
    slot_number: str = Field(..., max_length=20)
    vehicle_type: Optional[str]=None
    is_available: Optional[bool]=None

    class Config:
        from_attributes = True



class PutParkingSlotsSlotId(BaseModel):
    slot_id: Union[int, float] = Field(...)
    lot_id: Optional[Union[int, float]]=None
    slot_number: str = Field(..., max_length=20)
    vehicle_type: Optional[str]=None
    is_available: Optional[bool]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthOtpEmailVerify(BaseModel):
    email: str = Field(..., max_length=100)
    otp: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    username: str = Field(..., max_length=50)
    email: str = Field(..., max_length=150)
    password: str = Field(..., max_length=100)
    first_name: Optional[str]=None
    last_name: Optional[str]=None
    updated_at: Optional[Any]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: Union[int, float] = Field(...)
    username: str = Field(..., max_length=50)
    email: str = Field(..., max_length=150)
    password: str = Field(..., max_length=100)
    first_name: Optional[str]=None
    last_name: Optional[str]=None
    updated_at: Optional[Any]=None

    class Config:
        from_attributes = True



class PostVehicles(BaseModel):
    vehicle_number: str = Field(..., max_length=20)
    vehicle_type: Optional[str]=None
    owner_name: Optional[str]=None

    class Config:
        from_attributes = True



class PutVehiclesVehicleId(BaseModel):
    vehicle_id: Union[int, float] = Field(...)
    vehicle_number: str = Field(..., max_length=20)
    vehicle_type: Optional[str]=None
    owner_name: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuth2faEmailLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetParkingLotsLotIdQueryParams(BaseModel):
    """Query parameter validation for get_parking_lots_lot_id"""
    lot_id: Optional[Union[int, float]] = Field(None)

    class Config:
        populate_by_name = True


class GetParkingRecordsRecordIdQueryParams(BaseModel):
    """Query parameter validation for get_parking_records_record_id"""
    record_id: Optional[Union[int, float]] = Field(None)

    class Config:
        populate_by_name = True


class DeleteParkingLotsLotIdQueryParams(BaseModel):
    """Query parameter validation for delete_parking_lots_lot_id"""
    lot_id: Optional[Union[int, float]] = Field(None)

    class Config:
        populate_by_name = True


class DeleteParkingRecordsRecordIdQueryParams(BaseModel):
    """Query parameter validation for delete_parking_records_record_id"""
    record_id: Optional[Union[int, float]] = Field(None)

    class Config:
        populate_by_name = True


class GetParkingSlotsSlotIdQueryParams(BaseModel):
    """Query parameter validation for get_parking_slots_slot_id"""
    slot_id: Optional[Union[int, float]] = Field(None)

    class Config:
        populate_by_name = True


class DeleteParkingSlotsSlotIdQueryParams(BaseModel):
    """Query parameter validation for delete_parking_slots_slot_id"""
    slot_id: Optional[Union[int, float]] = Field(None)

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


class GetVehiclesVehicleIdQueryParams(BaseModel):
    """Query parameter validation for get_vehicles_vehicle_id"""
    vehicle_id: Optional[Union[int, float]] = Field(None)

    class Config:
        populate_by_name = True


class DeleteVehiclesVehicleIdQueryParams(BaseModel):
    """Query parameter validation for delete_vehicles_vehicle_id"""
    vehicle_id: Optional[Union[int, float]] = Field(None)

    class Config:
        populate_by_name = True
