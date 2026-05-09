# File: auth/crud_email_settings.py
"""
MongoDB CRUD operations for Email Settings using Beanie ODM
"""
from typing import Optional, Dict, Any
from .models_mongodb import EmailSettings, Admin

class EmailSettingsCRUD:
    async def get_setting(self, setting_name: str) -> Optional[EmailSettings]:
        """Get a specific email setting by name"""
        return await EmailSettings.find_one(
            EmailSettings.setting_name == setting_name,
            EmailSettings.is_active == True
        )
    
    async def get_setting_value(self, setting_name: str, default_value: Any = None) -> Any:
        """Get setting value with type conversion"""
        setting = await self.get_setting(setting_name)
        if not setting:
            return default_value
        
        # Convert string value to appropriate type
        value = setting.setting_value
        if value.lower() in ['true', 'false']:
            return value.lower() == 'true'
        elif value.isdigit():
            return int(value)
        else:
            return value
    
    async def set_setting(self, setting_name: str, setting_value: Any, 
                   description: str = None, updated_by: str = None) -> EmailSettings:
        """Set or update an email setting"""
        setting = await self.get_setting(setting_name)
        
        if setting:
            # Update existing setting
            setting.setting_value = str(setting_value)
            if description:
                setting.description = description
            if updated_by:
                setting.updated_by = updated_by
            await setting.save()
        else:
            # Create new setting
            setting = EmailSettings(
                setting_name=setting_name,
                setting_value=str(setting_value),
                description=description,
                updated_by=updated_by
            )
            await setting.insert()
        
        return setting
    
    async def get_all_settings(self) -> Dict[str, Any]:
        """Get all email settings as a dictionary"""
        settings = await EmailSettings.find(EmailSettings.is_active == True).to_list()
        result = {}
        for setting in settings:
            result[setting.setting_name] = await self.get_setting_value(setting.setting_name)
        return result
    
    async def initialize_default_settings(self) -> None:
        """Initialize default email settings if they don't exist"""
        default_settings = [
            {
                "name": "requireEmailVerification",
                "value": "true",
                "description": "Require email verification for new user signups"
            },
            {
                "name": "emailVerificationExpiry",
                "value": "24",
                "description": "Email verification link expiry in hours"
            },
            {
                "name": "smtpEnabled",
                "value": "true",
                "description": "Enable SMTP email sending"
            }
        ]
        
        for setting_data in default_settings:
            existing = await self.get_setting(setting_data["name"])
            if not existing:
                await self.set_setting(
                    setting_name=setting_data["name"],
                    setting_value=setting_data["value"],
                    description=setting_data["description"]
                )

# Create global instance
email_settings_crud = EmailSettingsCRUD()
