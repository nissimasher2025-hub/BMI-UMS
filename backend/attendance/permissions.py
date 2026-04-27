from rest_framework import permissions


class IsInstructorOrAdmin(permissions.BasePermission):
    """Permission for instructors and admins only."""
    
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        
        # Superuser can do everything
        if request.user.is_superuser or request.user.is_staff:
            return True
        
        # Check if user is faculty/instructor
        return hasattr(request.user, 'faculty_profile')
    
    def has_object_permission(self, request, view, obj):
        if request.user.is_superuser or request.user.is_staff:
            return True
        
        # Instructors can only modify their own sessions
        if hasattr(obj, 'instructor'):
            return obj.instructor == request.user
        
        return False


class IsStudentOrInstructorOrAdmin(permissions.BasePermission):
    """Permission for students (own data), instructors, and admins."""
    
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        
        return (
            request.user.is_superuser or 
            request.user.is_staff or
            hasattr(request.user, 'faculty_profile') or
            hasattr(request.user, 'student_profile')
        )
    
    def has_object_permission(self, request, view, obj):
        if request.user.is_superuser or request.user.is_staff:
            return True
        
        # Instructors can see their course attendance
        if hasattr(request.user, 'faculty_profile'):
            if hasattr(obj, 'session'):
                return obj.session.instructor == request.user
            return True
        
        # Students can only see their own records
        if hasattr(request.user, 'student_profile'):
            if hasattr(obj, 'student'):
                return obj.student == request.user.student_profile
        
        return False
