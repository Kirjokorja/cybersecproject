from copy import copy

from django.conf import settings
from django.core import mail
from django.utils.log import AdminEmailHandler

class CustomAdminEmailHandler(AdminEmailHandler):

    def __init__(self,
        include_html=False,
        email_backend=None,
        reporter_class=None,
        using=None
    ):
        super().__init__(
            include_html=include_html,
            email_backend=email_backend,
            reporter_class=reporter_class,
            using=using
        )

    def emit(self, record):
        if (
            not settings.ADMINS
            # Method not overridden.
            and self.send_mail.__func__ is AdminEmailHandler.send_mail
        ):
            return
        try:
            request = record.request
            subject = "%s (%s IP): %s" % (
                record.levelname,
                (
                    "internal"
                    if request.META.get("REMOTE_ADDR") in settings.INTERNAL_IPS
                    else "EXTERNAL"
                ),
                record.getMessage(),
            )
        except Exception:
            subject = "%s: %s" % (record.levelname, record.getMessage())
            request = None
        subject = self.format_subject(subject)

        # Since we add a nicely formatted traceback on our own, create a copy
        # of the log record without the exception data.
        no_exc_record = copy(record)
        no_exc_record.exc_info = None
        no_exc_record.exc_text = None

        if record.exc_info:
            exc_info = record.exc_info
        else:
            exc_info = (None, record.getMessage(), None)

        reporter = self.reporter_class(request, is_email=True, *exc_info)

        message = "%s\n\n%s" % (
            self.format(no_exc_record),
            reporter.get_traceback_text(),
        )
        html_message = reporter.get_traceback_html() if self.include_html else None
        self.send_mail(subject, message, html_message=html_message)
        # self.send_mail(subject, message)

    def send_mail(self, subject, message, *args, **kwargs):
        try:
            mail.mail_admins(subject, message, *args, using=self.using, **kwargs)
        except mail.MailerDoesNotExist:
            pass
