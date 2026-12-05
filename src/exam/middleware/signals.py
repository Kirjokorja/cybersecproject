from django.dispatch import receiver
from django_mfa import events, ratelimit, session
from django.contrib.auth.signals import user_logged_in, user_logged_out, user_login_failed
from django_mfa.events import (
    factor_added,
    factor_removed,
    mfa_exemption_changed,
    mfa_verification_failed,
    mfa_verified,
    recovery_code_used,
)
from exam.middleware.loggers import default_event_logger as event_logger

# @receiver(user_logged_in)
# def log_login(sender, request, user, **kwargs):
#     event_logger.log_event(
#         request=request,
#         event="login success",
#         actor=user, msg=f"User {user.username} logged in."
#     )

# @receiver(user_login_failed)
# def log_login_failed(sender, credentials, request, **kwargs):
#     print(sender)
#     print(credentials)
#     print(request)
#     msg = f"Username {credentials["username"]} attempted to login with invalid credentials."
#     event_logger.log_event(
#         request=request,
#         event="login failed",
#         msg=msg
#     )

# @receiver(user_logged_out)
# def log_logout(sender, request, user, **kwargs):
#     event_logger.log_event(
#         request=request,
#         event="logout",
#         actor=user,
#         msg=f"User {user} logged out."
#     )

@receiver(mfa_verified)
def log_mfa_verified(sender, request, user, **kwargs):
    event_logger.log_event(
        request=request,
        event="login success",
        actor=user,
        msg=f"User {user.username} verification succeeded."
    )

@receiver(mfa_verification_failed)
def log_mfa_verification_failed(sender, request, user, **kwargs):
    msg = f"Username {user} verification failed."
    event_logger.log_event(
        request=request,
        event="login failed",
        msg=msg
    )
