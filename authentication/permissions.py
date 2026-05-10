from django.shortcuts import redirect

def  allowed_permission_roles(roles):

    def decorator(fn):
        
        def wrapper(request,*args,**kwargs):

            is_admin_user = (
                'Admin' in roles and
                (request.user.is_staff or request.user.is_superuser)
            )
            
            if request.user and request.user.is_authenticated and (request.user.role in roles or is_admin_user):
                
                return fn(request,*args,**kwargs)
            
            return redirect('home')
        
        return wrapper
    
    return decorator
