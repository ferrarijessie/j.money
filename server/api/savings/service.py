from datetime import datetime

from database import db

from .model import (
    SavingValue, 
    SavingType
)
from .exceptions import (
    SavingTypeNotFoundException,
    SavingValueNotFoundException
)
from .interface import (
    SavingTypeInterface,
    SavingValueInterface,
    SavingValueUpdateInterface
)


class SavingTypeService:
    @staticmethod
    def get_all(user_id: int):
        return SavingType.query.filter(SavingType.user_id == user_id).all()

    @staticmethod
    def get_active(user_id: int):
        return SavingType.query.filter(
            SavingType.active == True, 
            SavingType.user_id == user_id
        ).all()

    @staticmethod
    def get_one(id: int, user_id: int):
        saving_type = SavingType.query.filter(
            SavingType.user_id == user_id,
            SavingType.id == id
        ).first()

        if not saving_type:
            raise SavingTypeNotFoundException()
        return saving_type

    @staticmethod
    def create(data: SavingTypeInterface):
        obj = SavingType(**data)
        db.session.add(obj)
        db.session.commit()

        return obj
    
    @staticmethod
    def update(id: int, data: SavingTypeInterface, user_id: int):
        obj = SavingTypeService.get_one(id, user_id=user_id)
        current_base_value = obj.base_value

        for key, value in data.items():
            setattr(obj, key, value)

        if current_base_value != data.get('base_value', 0):
            today = datetime.today()
            savings = SavingValue.query.filter(
                SavingValue.type_id == id,
                SavingValue.year >= today.year,
                SavingValue.used != True
            ).all()
            for saving in savings:
                if (saving.year == today.year and saving.month >= today.month) or saving.month > today.month:
                    SavingValueService.update(saving.id, {'value': data['base_value']}, user_id=user_id)

        db.session.add(obj)
        db.session.commit()

        return obj

    @staticmethod
    def delete(id: int, user_id: int):
        obj = SavingTypeService.get_one(id, user_id=user_id)

        db.session.delete(obj)
        db.session.commit()


class SavingValueService:
    @staticmethod
    def get_all(user_id: int):
        return db.session.query(SavingValue).join(SavingType).filter(SavingType.user_id == user_id).all()

    @staticmethod
    def get_one(id: int, user_id: int):
        saving_type =  db.session.query(SavingValue).join(SavingType).filter(
            SavingType.user_id == user_id,
            SavingValue.id == id
        ).first()

        if not saving_type:
            raise SavingValueNotFoundException()
        return saving_type

    @staticmethod
    def get_savings_summary_list(year: int, month: int, user_id: int):
        SavingValueService._ensure_recurrent_values(year, month, user_id)
        savings_summary = []
        saving_types = SavingTypeService.get_active(user_id=user_id)

        for saving_type in saving_types:
            balance = SavingValueService._get_balance_by_type_and_date(saving_type.id, year, month)
            current_value = 0

            current_month_savings = SavingValue.query.filter(
                SavingValue.type_id == saving_type.id, 
                SavingValue.year == year, 
                SavingValue.month == month,
                SavingValue.used == False
            ).all()
            current_value = sum(saving.value for saving in current_month_savings)

            savings_summary.append({
                'saving_type_id': saving_type.id,
                'name': saving_type.name,
                'balance': balance,
                'current_month_value': current_value
            })

        return savings_summary

    @staticmethod
    def get_all_by_date(year: int, month: int, user_id: int):
        SavingValueService._ensure_recurrent_values(year, month, user_id)
        return db.session.query(SavingValue).join(SavingType).filter(
            SavingType.user_id == user_id,
            SavingValue.year == year,
            SavingValue.month == month
        ).all()

    @staticmethod
    def get_unused_by_date(year: int, month: int, user_id: int):
        SavingValueService._ensure_recurrent_values(year, month, user_id)
        return db.session.query(SavingValue).join(SavingType).filter(
            SavingValue.used == False,
            SavingValue.year == year,
            SavingValue.month == month,
            SavingType.user_id == user_id
        ).all()

    @staticmethod
    def get_unused_by_year(year: int, user_id: int):
        return db.session.query(SavingValue).join(SavingType).filter(
            SavingValue.used == False,
            SavingValue.year == year,
            SavingType.user_id == user_id
        ).all()

    @staticmethod
    def create(data: SavingValueInterface):
        obj = SavingValue(**data)
        db.session.add(obj)
        db.session.commit()

        return obj
    
    @staticmethod
    def update(id: int, data: SavingValueUpdateInterface, user_id: int):
        obj = SavingValueService.get_one(id, user_id=user_id)

        for key, value in data.items():
            setattr(obj, key, value)

        db.session.add(obj)
        db.session.commit()

        return obj

    @staticmethod
    def delete(id: int, user_id: int):
        obj = SavingValueService.get_one(id, user_id=user_id)

        db.session.delete(obj)
        db.session.commit()

    @staticmethod
    def _get_unused_by_type_and_date(type_id: int, year: int, month: int):
        selected_year = SavingValue.query.filter(
            SavingValue.type_id == type_id,
            SavingValue.used == False,
            SavingValue.year == year,
            SavingValue.month < month
        ).all()
        previous_year = SavingValue.query.filter(
            SavingValue.type_id == type_id,
            SavingValue.used == False,
            SavingValue.year < year,
        ).all()
        return selected_year + previous_year

    @staticmethod
    def _get_used_by_type_and_date(type_id: int, year: int, month: int):
        selected_year = SavingValue.query.filter(
            SavingValue.type_id == type_id,
            SavingValue.used == True,
            SavingValue.year == year,
            SavingValue.month <= month
        ).all()
        previous_year = SavingValue.query.filter(
            SavingValue.type_id == type_id,
            SavingValue.used == True,
            SavingValue.year < year,
        ).all()
        return selected_year + previous_year

    @staticmethod
    def _ensure_recurrent_values(year: int, month: int, user_id: int):
        saving_types = SavingTypeService.get_active(user_id=user_id)

        for saving_type in saving_types:
            if saving_type.recurrent:
                SavingValueService._get_or_create(saving_type, year, month)

    @staticmethod
    def _get_or_create(saving_type: SavingType, year: int, month: int):
        saving = SavingValue.query.filter(
            SavingValue.type_id == saving_type.id,
            SavingValue.month == month,
            SavingValue.year == year
        ).first()

        if not saving:
            if saving_type.end_date and datetime(year, month, 1).date() > saving_type.end_date:
                return None

            data = SavingValueInterface({
                "type_id": saving_type.id,
                "value": saving_type.base_value or 0,
                "month": month,
                "year": year,
                "used": False,
            })
            saving = SavingValueService.create(data)

        return saving

    @staticmethod
    def _get_balance_by_type_and_date(type_id: int, year: int, month: int):
        used_savings = SavingValueService._get_used_by_type_and_date(type_id, year, month)
        unused_savings = SavingValueService._get_unused_by_type_and_date(type_id, year, month)

        used_value = sum(saving.value for saving in used_savings)
        unused_value = sum(saving.value for saving in unused_savings)

        return unused_value - used_value
