"""
Base repository class for data access layer.
"""
from typing import TypeVar, Generic, Type, Optional, List, Dict, Any
from django.db import models
from django.core.paginator import Paginator
from django.db.models import Q, Count, Sum, Avg

ModelType = TypeVar('ModelType', bound=models.Model)


class BaseRepository(Generic[ModelType]):
    """
    Base repository with common data access operations.
    """
    
    def __init__(self, model: Type[ModelType]):
        self.model = model
    
    def get_by_id(self, id: int, select_related: List[str] = None) -> Optional[ModelType]:
        """
        Get a single instance by ID with optional related objects.
        """
        queryset = self.model.objects
        if select_related:
            queryset = queryset.select_related(*select_related)
        
        try:
            return queryset.get(id=id)
        except self.model.DoesNotExist:
            return None
    
    def get_by_field(self, field: str, value: Any) -> Optional[ModelType]:
        """
        Get a single instance by field value.
        """
        try:
            return self.model.objects.get(**{field: value})
        except self.model.DoesNotExist:
            return None
    
    def get_all(
        self,
        filters: Dict[str, Any] = None,
        exclude: Dict[str, Any] = None,
        select_related: List[str] = None,
        prefetch_related: List[str] = None,
        order_by: List[str] = None
    ) -> models.QuerySet:
        """
        Get all instances with optional filters and prefetching.
        """
        queryset = self.model.objects.all()
        
        if filters:
            queryset = queryset.filter(**filters)
        
        if exclude:
            queryset = queryset.exclude(**exclude)
        
        if select_related:
            queryset = queryset.select_related(*select_related)
        
        if prefetch_related:
            queryset = queryset.prefetch_related(*prefetch_related)
        
        if order_by:
            queryset = queryset.order_by(*order_by)
        
        return queryset
    
    def search(self, search_fields: List[str], query: str) -> models.QuerySet:
        """
        Search instances across multiple fields.
        """
        q_objects = Q()
        for field in search_fields:
            q_objects |= Q(**{f"{field}__icontains": query})
        return self.model.objects.filter(q_objects)
    
    def paginate(
        self,
        queryset: models.QuerySet,
        page: int = 1,
        per_page: int = 20
    ) -> Dict[str, Any]:
        """
        Paginate queryset.
        """
        paginator = Paginator(queryset, per_page)
        page_obj = paginator.get_page(page)
        
        return {
            'items': list(page_obj),
            'total': paginator.count,
            'pages': paginator.num_pages,
            'current_page': page,
            'has_next': page_obj.has_next(),
            'has_previous': page_obj.has_previous(),
        }
    
    def create(self, **kwargs) -> ModelType:
        """
        Create a new instance.
        """
        return self.model.objects.create(**kwargs)
    
    def bulk_create(self, data_list: List[Dict[str, Any]]) -> List[ModelType]:
        """
        Bulk create instances.
        """
        instances = [self.model(**data) for data in data_list]
        return self.model.objects.bulk_create(instances)
    
    def update(self, instance: ModelType, **kwargs) -> ModelType:
        """
        Update an existing instance.
        """
        for key, value in kwargs.items():
            setattr(instance, key, value)
        instance.save()
        return instance
    
    def bulk_update(
        self,
        instances: List[ModelType],
        fields: List[str]
    ) -> int:
        """
        Bulk update instances.
        """
        return self.model.objects.bulk_update(instances, fields)
    
    def delete(self, instance: ModelType) -> bool:
        """
        Delete an instance.
        """
        instance.delete()
        return True
    
    def bulk_delete(self, ids: List[int]) -> int:
        """
        Bulk delete instances by IDs.
        """
        return self.model.objects.filter(id__in=ids).delete()[0]
    
    def count(self, filters: Dict[str, Any] = None) -> int:
        """
        Count instances with optional filters.
        """
        queryset = self.model.objects
        if filters:
            queryset = queryset.filter(**filters)
        return queryset.count()
    
    def exists(self, filters: Dict[str, Any]) -> bool:
        """
        Check if instance exists.
        """
        return self.model.objects.filter(**filters).exists()
    
    def aggregate(
        self,
        aggregation: str,
        field: str,
        filters: Dict[str, Any] = None
    ) -> Any:
        """
        Perform aggregation on a field.
        """
        queryset = self.model.objects
        if filters:
            queryset = queryset.filter(**filters)
        
        agg_map = {
            'count': Count,
            'sum': Sum,
            'avg': Avg,
        }
        
        agg_func = agg_map.get(aggregation.lower())
        if not agg_func:
            raise ValueError(f"Unsupported aggregation: {aggregation}")
        
        return queryset.aggregate(**{f"{field}_{aggregation}": agg_func(field)})
