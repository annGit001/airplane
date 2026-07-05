import enum


class Sections(enum.Enum):
    a = "A"
    b = "B"
    c = "C"
    d = "D"

class UserRole(enum.Enum):
    customer = "customer"
    operator = "operator"
    dispatcher = "dispatcher"
    superadmin = "superadmin"
