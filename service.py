from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse
import models, schemas
import boto3
import jwt
from datetime import datetime
import requests
import math
import os
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from pathlib import Path
from jinja2 import Template, Environment, FileSystemLoader, select_autoescape
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from pathlib import Path
from jinja2 import Template, Environment, FileSystemLoader, select_autoescape
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from pathlib import Path
from jinja2 import Template, Environment, FileSystemLoader, select_autoescape
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText


load_dotenv()


def convert_to_datetime(date_string):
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


async def get_parking_lots(request: Request, db: Session):

    query = db.query(models.ParkingLots)

    parking_lots_all = query.all()
    parking_lots_all = (
        [new_data.to_dict() for new_data in parking_lots_all]
        if parking_lots_all
        else parking_lots_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"parking_lots_all": parking_lots_all},
    }
    return res


async def get_parking_lots_lot_id(
    request: Request, db: Session, lot_id: Union[int, float]
):

    query = db.query(models.ParkingLots)
    query = query.filter(and_(models.ParkingLots.lot_id == lot_id))

    parking_lots_one = query.first()

    parking_lots_one = (
        (
            parking_lots_one.to_dict()
            if hasattr(parking_lots_one, "to_dict")
            else vars(parking_lots_one)
        )
        if parking_lots_one
        else parking_lots_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"parking_lots_one": parking_lots_one},
    }
    return res


async def post_parking_lots(
    request: Request,
    db: Session,
    raw_data: schemas.PostParkingLots,
):
    lot_name: str = raw_data.lot_name
    location: str = raw_data.location

    record_to_be_added = {"location": location, "lot_name": lot_name}
    new_parking_lots = models.ParkingLots(**record_to_be_added)
    db.add(new_parking_lots)
    db.commit()
    db.refresh(new_parking_lots)
    parking_lots_inserted_record = new_parking_lots.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"parking_lots_inserted_record": parking_lots_inserted_record},
    }
    return res


async def put_parking_lots_lot_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutParkingLotsLotId,
):
    lot_id: Union[int, float] = raw_data.lot_id
    lot_name: str = raw_data.lot_name
    location: str = raw_data.location

    query = db.query(models.ParkingLots)
    query = query.filter(and_(models.ParkingLots.lot_id == lot_id))
    parking_lots_edited_record = query.first()

    if parking_lots_edited_record:
        for key, value in {
            "lot_id": lot_id,
            "location": location,
            "lot_name": lot_name,
        }.items():
            setattr(parking_lots_edited_record, key, value)

        db.commit()

        db.refresh(parking_lots_edited_record)

        parking_lots_edited_record = (
            parking_lots_edited_record.to_dict()
            if hasattr(parking_lots_edited_record, "to_dict")
            else vars(parking_lots_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"parking_lots_edited_record": parking_lots_edited_record},
    }
    return res


async def post_platform_auth_package_mayson_auth_2fa_email_verify(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuth2faEmailVerify,
):
    email: str = raw_data.email
    otp: str = raw_data.otp

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    latest_user = {}  # Creating new dict

    # update latest user

    try:
        latest_user = (
            db.query(models.MaysonPlatformAuthOtp)
            .order_by(models.MaysonPlatformAuthOtp.created_at.desc())
            .limit(1)
            .first()
        )

        latest_user = latest_user.to_dict() if latest_user else None
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    # http exception if otp not match

    try:
        if latest_user["otp"] != otp:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail=f"Unauthorized. OTP Verification failed for user.",
            )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_otp = query.first()

    user_otp = (
        (user_otp.to_dict() if hasattr(user_otp, "to_dict") else vars(user_otp))
        if user_otp
        else user_otp
    )

    import jwt
    from datetime import timezone

    secret_key = """asdfghjkl;jhgfytretdyfghjkmfghjgjfhg"""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 604800),
        "data": latest_user,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    res = {"status": 200, "message": "Login successful", "data": {"jwt": generated_jwt}}
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request, db: Session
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

    record_to_be_added = {
        "email": user_identity,
        "password": encrypt_pass,
        "username": username,
        "last_name": last_name,
        "first_name": first_name,
    }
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

    secret_key = """asdfghjkl;jhgfytretdyfghjkmfghjgjfhg"""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 604800),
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


async def post_platform_auth_package_mayson_auth_2fa_email_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuth2faEmailRegister,
):
    username: str = raw_data.username
    first_name: str = raw_data.first_name
    last_name: str = raw_data.last_name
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

    record_to_be_added = {
        "email": email,
        "password": encrypt_pass,
        "username": username,
        "last_name": last_name,
        "first_name": first_name,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    random_otp = random.randint(int(100000), int(999999))

    record_to_be_added = {"otp": random_otp, "email": email}
    new_mayson_platform_auth_otp = models.MaysonPlatformAuthOtp(**record_to_be_added)
    db.add(new_mayson_platform_auth_otp)
    db.commit()
    db.refresh(new_mayson_platform_auth_otp)
    post_user_otp = new_mayson_platform_auth_otp.to_dict()

    random_string = str(random_otp)

    email_body = "dear_user_code" + " " + random_string + " " + "end_user_code"

    msg = MIMEMultipart()
    msg["From"] = "abhigyan.pal@backstract.io"
    msg["To"] = raw_data.email
    msg["Subject"] = "Mayson User Registeration"
    jinja_env = Environment(
        loader=FileSystemLoader("templates"),
        autoescape=select_autoescape(["html", "xml"]),
    )
    template = jinja_env.get_template("otp.html")
    body = template.render(otp=random_string)
    msg.attach(MIMEText(body, "html"))
    server = smtplib.SMTP("smtp.gmail.com", "587")
    server.starttls()
    server.login("abhigyan.pal@backstract.io", "oxwdkgqzafxcxmuw")
    server.sendmail("abhigyan.pal@backstract.io", raw_data.email, msg.as_string())
    server.quit()

    res = {
        "status": 200,
        "message": "User registered successfully",
        "data": {
            "message": "OTP sent to email. Please visit /verify to confirm your login."
        },
    }
    return res


async def get_parking_records(request: Request, db: Session):

    query = db.query(models.ParkingRecords)

    parking_records_all = query.all()
    parking_records_all = (
        [new_data.to_dict() for new_data in parking_records_all]
        if parking_records_all
        else parking_records_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"parking_records_all": parking_records_all},
    }
    return res


async def get_parking_records_record_id(
    request: Request, db: Session, record_id: Union[int, float]
):

    query = db.query(models.ParkingRecords)
    query = query.filter(and_(models.ParkingRecords.record_id == record_id))

    parking_records_one = query.first()

    parking_records_one = (
        (
            parking_records_one.to_dict()
            if hasattr(parking_records_one, "to_dict")
            else vars(parking_records_one)
        )
        if parking_records_one
        else parking_records_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"parking_records_one": parking_records_one},
    }
    return res


async def post_parking_records(
    request: Request,
    db: Session,
    raw_data: schemas.PostParkingRecords,
):
    vehicle_id: Union[int, float] = raw_data.vehicle_id
    slot_id: Union[int, float] = raw_data.slot_id
    entry_time: datetime.datetime = raw_data.entry_time
    exit_time: datetime.datetime = raw_data.exit_time

    record_to_be_added = {
        "slot_id": slot_id,
        "exit_time": exit_time,
        "entry_time": entry_time,
        "vehicle_id": vehicle_id,
    }
    new_parking_records = models.ParkingRecords(**record_to_be_added)
    db.add(new_parking_records)
    db.commit()
    db.refresh(new_parking_records)
    parking_records_inserted_record = new_parking_records.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"parking_records_inserted_record": parking_records_inserted_record},
    }
    return res


async def put_parking_records_record_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutParkingRecordsRecordId,
):
    record_id: Union[int, float] = raw_data.record_id
    vehicle_id: Union[int, float] = raw_data.vehicle_id
    slot_id: Union[int, float] = raw_data.slot_id
    entry_time: datetime.datetime = raw_data.entry_time
    exit_time: datetime.datetime = raw_data.exit_time

    query = db.query(models.ParkingRecords)
    query = query.filter(and_(models.ParkingRecords.record_id == record_id))
    parking_records_edited_record = query.first()

    if parking_records_edited_record:
        for key, value in {
            "slot_id": slot_id,
            "exit_time": exit_time,
            "record_id": record_id,
            "entry_time": entry_time,
            "vehicle_id": vehicle_id,
        }.items():
            setattr(parking_records_edited_record, key, value)

        db.commit()

        db.refresh(parking_records_edited_record)

        parking_records_edited_record = (
            parking_records_edited_record.to_dict()
            if hasattr(parking_records_edited_record, "to_dict")
            else vars(parking_records_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"parking_records_edited_record": parking_records_edited_record},
    }
    return res


async def delete_parking_lots_lot_id(
    request: Request, db: Session, lot_id: Union[int, float]
):

    query = db.query(models.ParkingLots)
    query = query.filter(and_(models.ParkingLots.lot_id == lot_id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        parking_lots_deleted = record_to_delete.to_dict()
    else:
        parking_lots_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"parking_lots_deleted": parking_lots_deleted},
    }
    return res


async def post_platform_auth_package_mayson_auth_otp_email_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthOtpEmailLogin,
):
    email: str = raw_data.email

    login_status: str = "Login initiated"

    random_otp = random.randint(int(100000), int(999999))

    record_to_be_added = {"otp": random_otp, "email": email}
    new_mayson_platform_auth_otp = models.MaysonPlatformAuthOtp(**record_to_be_added)
    db.add(new_mayson_platform_auth_otp)
    db.commit()
    db.refresh(new_mayson_platform_auth_otp)
    post_user_otp = new_mayson_platform_auth_otp.to_dict()

    random_string = str(random_otp)

    email_body = "dear_user_code" + " " + random_string + " " + "end_user_code"

    msg = MIMEMultipart()
    msg["From"] = "abhigyan.pal@backstract.io"
    msg["To"] = raw_data.email
    msg["Subject"] = "Mayson User Registeration"
    jinja_env = Environment(
        loader=FileSystemLoader("templates"),
        autoescape=select_autoescape(["html", "xml"]),
    )
    template = jinja_env.get_template("otp.html")
    body = template.render(otp=random_string)
    msg.attach(MIMEText(body, "html"))
    server = smtplib.SMTP("smtp.gmail.com", "587")
    server.starttls()
    server.login("abhigyan.pal@backstract.io", "oxwdkgqzafxcxmuw")
    server.sendmail("abhigyan.pal@backstract.io", raw_data.email, msg.as_string())
    server.quit()

    login_status = "OTP sent to email. Please verify login by going to /verify"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"login_status": login_status},
    }
    return res


async def delete_parking_records_record_id(
    request: Request, db: Session, record_id: Union[int, float]
):

    query = db.query(models.ParkingRecords)
    query = query.filter(and_(models.ParkingRecords.record_id == record_id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        parking_records_deleted = record_to_delete.to_dict()
    else:
        parking_records_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"parking_records_deleted": parking_records_deleted},
    }
    return res


async def get_parking_slots(request: Request, db: Session):

    query = db.query(models.ParkingSlots)

    parking_slots_all = query.all()
    parking_slots_all = (
        [new_data.to_dict() for new_data in parking_slots_all]
        if parking_slots_all
        else parking_slots_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"parking_slots_all": parking_slots_all},
    }
    return res


async def get_parking_slots_slot_id(
    request: Request, db: Session, slot_id: Union[int, float]
):

    query = db.query(models.ParkingSlots)
    query = query.filter(and_(models.ParkingSlots.slot_id == slot_id))

    parking_slots_one = query.first()

    parking_slots_one = (
        (
            parking_slots_one.to_dict()
            if hasattr(parking_slots_one, "to_dict")
            else vars(parking_slots_one)
        )
        if parking_slots_one
        else parking_slots_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"parking_slots_one": parking_slots_one},
    }
    return res


async def post_parking_slots(
    request: Request,
    db: Session,
    raw_data: schemas.PostParkingSlots,
):
    lot_id: Union[int, float] = raw_data.lot_id
    slot_number: str = raw_data.slot_number
    vehicle_type: str = raw_data.vehicle_type
    is_available: bool = raw_data.is_available

    record_to_be_added = {
        "lot_id": lot_id,
        "slot_number": slot_number,
        "is_available": is_available,
        "vehicle_type": vehicle_type,
    }
    new_parking_slots = models.ParkingSlots(**record_to_be_added)
    db.add(new_parking_slots)
    db.commit()
    db.refresh(new_parking_slots)
    parking_slots_inserted_record = new_parking_slots.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"parking_slots_inserted_record": parking_slots_inserted_record},
    }
    return res


async def put_parking_slots_slot_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutParkingSlotsSlotId,
):
    slot_id: Union[int, float] = raw_data.slot_id
    lot_id: Union[int, float] = raw_data.lot_id
    slot_number: str = raw_data.slot_number
    vehicle_type: str = raw_data.vehicle_type
    is_available: bool = raw_data.is_available

    query = db.query(models.ParkingSlots)
    query = query.filter(and_(models.ParkingSlots.slot_id == slot_id))
    parking_slots_edited_record = query.first()

    if parking_slots_edited_record:
        for key, value in {
            "lot_id": lot_id,
            "slot_id": slot_id,
            "slot_number": slot_number,
            "is_available": is_available,
            "vehicle_type": vehicle_type,
        }.items():
            setattr(parking_slots_edited_record, key, value)

        db.commit()

        db.refresh(parking_slots_edited_record)

        parking_slots_edited_record = (
            parking_slots_edited_record.to_dict()
            if hasattr(parking_slots_edited_record, "to_dict")
            else vars(parking_slots_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"parking_slots_edited_record": parking_slots_edited_record},
    }
    return res


async def delete_parking_slots_slot_id(
    request: Request, db: Session, slot_id: Union[int, float]
):

    query = db.query(models.ParkingSlots)
    query = query.filter(and_(models.ParkingSlots.slot_id == slot_id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        parking_slots_deleted = record_to_delete.to_dict()
    else:
        parking_slots_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"parking_slots_deleted": parking_slots_deleted},
    }
    return res


async def post_platform_auth_package_mayson_auth_otp_email_verify(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthOtpEmailVerify,
):
    email: str = raw_data.email
    otp: str = raw_data.otp

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    latest_user = {}  # Creating new dict

    # update latest user

    try:
        latest_user = (
            db.query(models.MaysonPlatformAuthOtp)
            .order_by(models.MaysonPlatformAuthOtp.created_at.desc())
            .limit(1)
            .first()
        )

        latest_user = latest_user.to_dict() if latest_user else None
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    # http exception if otp not match

    try:
        if latest_user["otp"] != otp:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail=f"Unauthorized. OTP Verification failed for user.",
            )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_otp = query.first()

    user_otp = (
        (user_otp.to_dict() if hasattr(user_otp, "to_dict") else vars(user_otp))
        if user_otp
        else user_otp
    )

    import jwt
    from datetime import timezone

    secret_key = """asdfghjkl;jhgfytretdyfghjkmfghjgjfhg"""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 604800),
        "data": latest_user,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    res = {"status": 200, "message": "Login successful", "data": {"jwt": generated_jwt}}
    return res


async def get_users(request: Request, db: Session):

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


async def get_users_id(request: Request, db: Session, id: Union[int, float]):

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
    username: str = raw_data.username
    email: str = raw_data.email
    password: str = raw_data.password
    first_name: str = raw_data.first_name
    last_name: str = raw_data.last_name
    updated_at: datetime.datetime = raw_data.updated_at

    record_to_be_added = {
        "email": email,
        "password": password,
        "username": username,
        "last_name": last_name,
        "first_name": first_name,
        "updated_at": updated_at,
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
    id: Union[int, float] = raw_data.id
    username: str = raw_data.username
    email: str = raw_data.email
    password: str = raw_data.password
    first_name: str = raw_data.first_name
    last_name: str = raw_data.last_name
    updated_at: datetime.datetime = raw_data.updated_at

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "username": username,
            "last_name": last_name,
            "first_name": first_name,
            "updated_at": updated_at,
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


async def delete_users_id(request: Request, db: Session, id: Union[int, float]):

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


async def get_vehicles(request: Request, db: Session):

    query = db.query(models.Vehicles)

    vehicles_all = query.all()
    vehicles_all = (
        [new_data.to_dict() for new_data in vehicles_all]
        if vehicles_all
        else vehicles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"vehicles_all": vehicles_all},
    }
    return res


async def get_vehicles_vehicle_id(
    request: Request, db: Session, vehicle_id: Union[int, float]
):

    query = db.query(models.Vehicles)
    query = query.filter(and_(models.Vehicles.vehicle_id == vehicle_id))

    vehicles_one = query.first()

    vehicles_one = (
        (
            vehicles_one.to_dict()
            if hasattr(vehicles_one, "to_dict")
            else vars(vehicles_one)
        )
        if vehicles_one
        else vehicles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"vehicles_one": vehicles_one},
    }
    return res


async def post_vehicles(
    request: Request,
    db: Session,
    raw_data: schemas.PostVehicles,
):
    vehicle_number: str = raw_data.vehicle_number
    vehicle_type: str = raw_data.vehicle_type
    owner_name: str = raw_data.owner_name

    record_to_be_added = {
        "owner_name": owner_name,
        "vehicle_type": vehicle_type,
        "vehicle_number": vehicle_number,
    }
    new_vehicles = models.Vehicles(**record_to_be_added)
    db.add(new_vehicles)
    db.commit()
    db.refresh(new_vehicles)
    vehicles_inserted_record = new_vehicles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"vehicles_inserted_record": vehicles_inserted_record},
    }
    return res


async def put_vehicles_vehicle_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutVehiclesVehicleId,
):
    vehicle_id: Union[int, float] = raw_data.vehicle_id
    vehicle_number: str = raw_data.vehicle_number
    vehicle_type: str = raw_data.vehicle_type
    owner_name: str = raw_data.owner_name

    query = db.query(models.Vehicles)
    query = query.filter(and_(models.Vehicles.vehicle_id == vehicle_id))
    vehicles_edited_record = query.first()

    if vehicles_edited_record:
        for key, value in {
            "owner_name": owner_name,
            "vehicle_id": vehicle_id,
            "vehicle_type": vehicle_type,
            "vehicle_number": vehicle_number,
        }.items():
            setattr(vehicles_edited_record, key, value)

        db.commit()

        db.refresh(vehicles_edited_record)

        vehicles_edited_record = (
            vehicles_edited_record.to_dict()
            if hasattr(vehicles_edited_record, "to_dict")
            else vars(vehicles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"vehicles_edited_record": vehicles_edited_record},
    }
    return res


async def delete_vehicles_vehicle_id(
    request: Request, db: Session, vehicle_id: Union[int, float]
):

    query = db.query(models.Vehicles)
    query = query.filter(and_(models.Vehicles.vehicle_id == vehicle_id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        vehicles_deleted = record_to_delete.to_dict()
    else:
        vehicles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"vehicles_deleted": vehicles_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(request: Request, db: Session):

    # get auth header

    try:
        auth_header = request.headers.get("authorization").replace("Bearer ", "")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """asdfghjkl;jhgfytretdyfghjkmfghjgjfhg""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": user_profile},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request, db: Session
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJ0ZXN0LnRlc3RAeW9tYWlsLmNvbSIsICJ1c2VyX2lkIjogIjVmNmRlNGY2ZTNmOTQzNDk5ZWExMWYzM2MzNTk0MzU3IiwgIm9yZ19pZCI6ICJOQSIsICJzdGF0ZSI6ICJzaWdudXAiLCAicm9sZV9uYW1lIjogIk5BIiwgInJvbGVfaWQiOiAiTkEiLCAicGxhbl9pZCI6ICIxMDEiLCAiYWNjb3VudF92ZXJpZmllZCI6ICIxIiwgImFjY291bnRfc3RhdHVzIjogIjEiLCAidXNlcl9uYW1lIjogInRlc3QyIiwgInNpZ251cF9xdWVzdGlvbiI6IDAsICJ0b2tlbl9saW1pdCI6IG51bGwsICJ0b2tlbl90eXBlIjogImFjY2VzcyIsICJleHAiOiAxNzc2MTYzNjEyLCAiZXhwaXJ5X3RpbWUiOiAxNzc2MTYzNjEyfS82gg74hqAniu_DuqMKWssMe1y50cu_Y_71BaiURK9Q6bv2ouQnAByXnXFDMjB_iV9COS6Qiv_P0AqK9vjXuwg",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://api.beemerbenzbentley.site/sigma/api/v1/sso/auth/google/login?collection_id=coll_00007adfc0084b44a13a47f7bb684716",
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


async def post_platform_auth_package_mayson_auth_2fa_email_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuth2faEmailLogin,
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

        password_hash = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash)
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

    random_otp = random.randint(int(100000), int(999999))

    record_to_be_added = {"otp": random_otp, "email": email}
    new_mayson_platform_auth_otp = models.MaysonPlatformAuthOtp(**record_to_be_added)
    db.add(new_mayson_platform_auth_otp)
    db.commit()
    db.refresh(new_mayson_platform_auth_otp)
    post_user_otp = new_mayson_platform_auth_otp.to_dict()

    random_string = str(random_otp)

    email_body = "dear_user_code" + " " + random_string + " " + "end_user_code"

    msg = MIMEMultipart()
    msg["From"] = "abhigyan.pal@backstract.io"
    msg["To"] = raw_data.email
    msg["Subject"] = "Mayson User Registeration"
    jinja_env = Environment(
        loader=FileSystemLoader("templates"),
        autoescape=select_autoescape(["html", "xml"]),
    )
    template = jinja_env.get_template("otp.html")
    body = template.render(otp=random_string)
    msg.attach(MIMEText(body, "html"))
    server = smtplib.SMTP("smtp.gmail.com", "587")
    server.starttls()
    server.login("abhigyan.pal@backstract.io", "oxwdkgqzafxcxmuw")
    server.sendmail("abhigyan.pal@backstract.io", raw_data.email, msg.as_string())
    server.quit()

    login_status = "OTP sent to email. Please verify login by going to /verify"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"login_status": login_status},
    }
    return res
