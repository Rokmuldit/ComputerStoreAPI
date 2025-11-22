import enum
from typing import Optional

class RoleModel(int, enum.Enum):
    ADMIN = 10
    SALES_CONSULTANT = 20
    CASHIER = 30

class RoleString(str, enum.Enum):
    ADMIN = "admin"
    SALES_CONSULTANT = "sales_consultant"
    CASHIER = "cashier"

class Role:
    RoleMap = {
        RoleModel.ADMIN: RoleString.ADMIN,
        RoleModel.SALES_CONSULTANT: RoleString.SALES_CONSULTANT,
        RoleModel.CASHIER: RoleString.CASHIER
    }

    @classmethod
    def to_string(cls, role: RoleModel) -> Optional[str]:
        if isinstance(role, int) and not isinstance(role, RoleModel):
            try:
                role = RoleModel(role)
            except ValueError:
                return None
        result = cls.RoleMap.get(role)
        return result.value if result else None