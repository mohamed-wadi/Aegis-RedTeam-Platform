from rest_framework import permissions

class IsAdmin(permissions.BasePermission):
    """Permission pour les administrateurs uniquement"""
    
    def has_permission(self, request, view):
        return request.user.is_authenticated and (
            request.user.is_superuser or 
            (hasattr(request.user, 'profile') and request.user.profile.role == 'admin')
        )


class IsAuditor(permissions.BasePermission):
    """Permission pour les auditeurs et admins"""
    
    def has_permission(self, request, view):
        return request.user.is_authenticated and (
            hasattr(request.user, 'profile') and request.user.profile.role in ['admin', 'auditor']
        )


class IsViewer(permissions.BasePermission):
    """Permission pour tous les utilisateurs connectés (lecture seule)"""
    
    def has_permission(self, request, view):
        return request.user.is_authenticated
    
    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        return hasattr(request.user, 'profile') and request.user.profile.role in ['admin', 'auditor']


class IsOwnerOrAdmin(permissions.BasePermission):
    """Permission pour le propriétaire ou un admin"""
    
    def has_object_permission(self, request, view, obj):
        if request.user.is_superuser:
            return True
        if hasattr(request.user, 'profile') and request.user.profile.role == 'admin':
            return True
        return (hasattr(obj, 'created_by') and obj.created_by == request.user) or (hasattr(obj, 'user') and obj.user == request.user)
