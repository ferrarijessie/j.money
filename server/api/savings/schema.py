from marshmallow import Schema, fields


class SavingTypeSchema(Schema):
    name = fields.String(attribute="name")
    active = fields.Boolean(attribute="active")
    recurrent = fields.Boolean(attribute="recurrent", required=False)
    baseValue = fields.Float(attribute="base_value", required=False)
    endDate = fields.Date(attribute="end_date", required=False, allow_none=True)


class SavingValueReturnSchema(Schema):
    id = fields.Integer(attribute="id")
    typeId = fields.Integer(attribute="type_id")
    typeName = fields.String(attribute="type_name")
    value = fields.Float(attribute="value")
    month = fields.Integer(attribute="month")
    year = fields.Integer(attribute="year")
    used = fields.Boolean(attribute="used")


class SavingTypeReturnSchema(Schema):
    id = fields.Integer(attribute="id")
    name = fields.String(attribute="name")
    active = fields.Boolean(attribute="active")
    recurrent = fields.Boolean(attribute="recurrent")
    baseValue = fields.Float(attribute="base_value")
    endDate = fields.Date(attribute="end_date", required=False, allow_none=True)
    savingValues = fields.List(fields.Nested(SavingValueReturnSchema), required=False, attribute="saving_values")


class SavingValueCreateSchema(Schema):
    typeId = fields.Integer(attribute="type_id")
    value = fields.Float(attribute="value")
    month = fields.Integer(attribute="month")
    year = fields.Integer(attribute="year")
    used = fields.Boolean(attribute="used")


class SavingValueUpdateSchema(Schema):
    typeId = fields.Integer(attribute="type_id")
    value = fields.Float(attribute="value")
    used = fields.Boolean(attribute="used")
    month = fields.Integer(attribute="month")
    year = fields.Integer(attribute="year")


class SavingsSummarySchema(Schema):
    typeId = fields.Integer(attribute="saving_type_id")
    name = fields.String(attribute="name")
    balance = fields.Float(attribute="balance")
    currentMonthValue = fields.Float(attribute="current_month_value")
