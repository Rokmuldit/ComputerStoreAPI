import enum
from typing import Optional

class CategoryModel(int, enum.Enum):
    COMPONENTS = 10
    COMPUTERS = 20

class CategoryString(str, enum.Enum):
    COMPONENTS = "components"
    COMPUTERS = "computers"

class Category:
    CategoryMap = {
        CategoryModel.COMPONENTS: CategoryString.COMPONENTS,
        CategoryModel.COMPUTERS: CategoryString.COMPUTERS
    }
    @classmethod
    def to_string(cls, category: CategoryModel) -> Optional[str]:
        if isinstance(category, int) and not isinstance(category, CategoryModel):
            try:
                category = CategoryModel(category)
            except ValueError:
                return None
        result = cls.CategoryMap.get(category)
        return result.value if result else None