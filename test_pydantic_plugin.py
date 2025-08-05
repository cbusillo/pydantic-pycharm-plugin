"""
Test file to verify Pydantic PyCharm plugin functionality
"""

from typing import Optional, List
from datetime import datetime
from pydantic import BaseModel, Field, validator, field_validator


class Address(BaseModel):
    """Test nested model"""
    street: str
    city: str
    zip_code: str = Field(..., regex=r"^\d{5}$")
    country: str = "USA"


class User(BaseModel):
    """Test main model with various field types"""
    # Required fields
    id: int
    username: str = Field(..., min_length=3, max_length=20)
    email: str = Field(..., regex=r"^[\w\.-]+@[\w\.-]+\.\w+$")
    
    # Optional fields
    full_name: Optional[str] = None
    age: Optional[int] = Field(None, ge=0, le=120)
    
    # Fields with defaults
    is_active: bool = True
    created_at: datetime = Field(default_factory=datetime.now)
    
    # Complex types
    tags: List[str] = []
    address: Optional[Address] = None
    
    # Pydantic v2 field validator
    @field_validator('username')
    @classmethod
    def username_alphanumeric(cls, v: str) -> str:
        assert v.isalnum(), 'must be alphanumeric'
        return v
    
    # Pydantic v1 validator (for compatibility)
    @validator('email')
    def email_must_contain_at(cls, v):
        if '@' not in v:
            raise ValueError('must contain @')
        return v.lower()
    
    class Config:
        # Test Config class recognition
        validate_assignment = True
        use_enum_values = True


# Test instantiation with auto-completion
# When typing below, the plugin should provide:
# 1. Auto-completion for field names
# 2. Type hints for field values
# 3. Validation warnings for incorrect types

user1 = User(
    id=1,
    username="john_doe",  # Should show type hint: str
    email="john@example.com",  # Should validate email format
)

# Test field access - should show field completions
print(user1.username)
print(user1.email)
print(user1.created_at)

# Test with nested model
user2 = User(
    id=2,
    username="jane_doe",
    email="jane@example.com",
    address=Address(
        street="123 Main St",
        city="New York",
        zip_code="12345",  # Should validate regex
    )
)

# Test validation errors (uncomment to test):
# This should show type errors in the IDE
# bad_user = User(
#     id="not_an_int",  # Type error: should be int
#     username="ab",  # Validation error: too short
#     email="invalid-email",  # Validation error: invalid format
# )

# Test model update with validation
user1.email = "newemail@example.com"  # Should validate due to Config.validate_assignment

# Test dict/json methods
user_dict = user1.dict()
user_json = user1.json()

print(f"User dict: {user_dict}")
print(f"User JSON: {user_json}")

# Pydantic v2 specific features (if using Pydantic v2)
try:
    from pydantic import ConfigDict
    
    class V2Model(BaseModel):
        model_config = ConfigDict(
            validate_assignment=True,
            use_enum_values=True,
        )
        
        name: str
        value: int = Field(gt=0)
    
    v2_instance = V2Model(name="test", value=10)
    print(f"V2 Model: {v2_instance}")
except ImportError:
    print("Pydantic v2 features not available")


# Test: Check if the following features work in PyCharm:
# 1. ✅ Auto-completion when creating model instances
# 2. ✅ Type checking for field assignments  
# 3. ✅ Field name suggestions with Ctrl+Space
# 4. ✅ Go to definition (Cmd+Click) on field names
# 5. ✅ Quick documentation (F1) on fields
# 6. ✅ Refactoring support (rename fields)
# 7. ✅ Validation error highlighting
# 8. ✅ Config class recognition
# 9. ✅ Validator/field_validator recognition
# 10. ✅ Support for nested models