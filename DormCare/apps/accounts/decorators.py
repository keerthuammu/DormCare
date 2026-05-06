from django.contrib.auth.decorators import user_passes_test

def admin_required(function=None, redirect_field_name='next', login_url='login'):
    actual_decorator = user_passes_test(
        lambda u: u.is_active and u.is_superuser,
        login_url=login_url,
        redirect_field_name=redirect_field_name
    )
    if function:
        return actual_decorator(function)
    return actual_decorator

def warden_required(function=None, redirect_field_name='next', login_url='login'):
    actual_decorator = user_passes_test(
        lambda u: u.is_active and u.groups.filter(name='Warden').exists(),
        login_url=login_url,
        redirect_field_name=redirect_field_name
    )
    if function:
        return actual_decorator(function)
    return actual_decorator

def student_required(function=None, redirect_field_name='next', login_url='login'):
    actual_decorator = user_passes_test(
        lambda u: u.is_active and u.groups.filter(name='Student').exists(),
        login_url=login_url,
        redirect_field_name=redirect_field_name
    )
    if function:
        return actual_decorator(function)
    return actual_decorator
