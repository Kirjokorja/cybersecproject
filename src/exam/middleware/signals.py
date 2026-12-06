from django.dispatch import receiver
from django_mfa.events import (
    factor_added,
    mfa_verification_failed,
    mfa_verified,

)
from exam.middleware.loggers import default_event_logger as event_logger

@receiver(factor_added)
def log_mfa_factor_added(sender, user, authenticator, request, **kwargs):
    event_logger.log_event(
        request=request,
        event="mfa factor added",
        actor=user,
        msg=f"User {user.username} added {authenticator} authentication to account."
    )

@receiver(mfa_verified)
def log_mfa_verified(sender, request, user, **kwargs):
    event_logger.log_event(
        request=request,
        event="verification success",
        actor=user,
        msg=f"User {user.username} verification succeeded."
    )

@receiver(mfa_verification_failed)
def log_mfa_verification_failed(sender, request, user, **kwargs):
    event_logger.log_event(
        request=request,
        event="verification failed",
        msg=f"Username {user} verification failed."
    )
