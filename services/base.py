"""
Base service class for business logic layer.
"""
from typing import TypeVar, Generic, Type, Optional, List
from django.db import models
from django.core.exceptions import ValidationError

ModelType = TypeVar('ModelType', bound=models.Model)


class BaseService(Generic[ModelType]):
    """
    Base service class with common CRUD operations.
    """
    
    def __init__(self, model: Type[ModelType]):
        self.model = model
        self.repository = None  # Will be set by child classes
    
    def get_by_id(self, id: int) -> Optional[ModelType]:
        """
        Get a single instance by ID.
        """
        try:
            return self.model.objects.get(id=id)
        except self.model.DoesNotExist:
            return None
    
    def get_all(self, **kwargs) -> List[ModelType]:
        """
        Get all instances with optional filters.
        """
        return self.model.objects.filter(**kwargs)
    
    def create(self, **kwargs) -> ModelType:
        """
        Create a new instance.
        """
        instance = self.model(**kwargs)
        instance.full_clean()
        instance.save()
        return instance
    
    def update(self, instance: ModelType, **kwargs) -> ModelType:
        """
        Update an existing instance.
        """
        for key, value in kwargs.items():
            setattr(instance, key, value)
        instance.full_clean()
        instance.save()
        return instance
    
    def delete(self, instance: ModelType) -> bool:
        """
        Delete an instance.
        """
        instance.delete()
        return True
    
    def bulk_create(self, data_list: List[dict]) -> List[ModelType]:
        """
        Bulk create instances.
        """
        instances = [self.model(**data) for data in data_list]
        return self.model.objects.bulk_create(instances)
    
    def count(self, **kwargs) -> int:
        """
        Count instances with optional filters.
        """
        return self.model.objects.filter(**kwargs).count()
    
    def exists(self, **kwargs) -> bool:
        """
        Check if instance exists.
        """
        return self.model.objects.filter(**kwargs).exists()
