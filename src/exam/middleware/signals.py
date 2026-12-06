from django.dispatch import receiver
from django_mfa.events import (
    mfa_verification_failed,
    mfa_verified,

)
from exam.middleware.loggers import default_event_logger as event_logger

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
