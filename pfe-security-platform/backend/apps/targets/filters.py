import django_filters
from .models import Target

class TargetFilter(django_filters.FilterSet):
    name = django_filters.CharFilter(lookup_expr='icontains')
    url = django_filters.CharFilter(lookup_expr='icontains')
    ip_address = django_filters.CharFilter(lookup_expr='icontains')
    target_type = django_filters.ChoiceFilter(choices=Target.TYPE_CHOICES)
    is_active = django_filters.BooleanFilter()
    tags = django_filters.CharFilter(lookup_expr='icontains')
    created_after = django_filters.DateTimeFilter(field_name='created_at', lookup_expr='gte')
    created_before = django_filters.DateTimeFilter(field_name='created_at', lookup_expr='lte')
    has_audit = django_filters.BooleanFilter(method='filter_has_audit')
    
    class Meta:
        model = Target
        fields = ['name', 'url', 'ip_address', 'target_type', 'is_active', 'tags']
    
    def filter_has_audit(self, queryset, name, value):
        if value:
            return queryset.filter(audits__isnull=False).distinct()
        return queryset.filter(audits__isnull=True).distinct()
