import logging
import sys
import traceback
import re
import django

from django.conf import settings
from django.core.exceptions import ObjectDoesNotExist
from django.core.mail import mail_admins
from django.contrib import messages
from django.contrib.auth.models import AnonymousUser
from django.db.utils import OperationalError
from django.shortcuts import redirect
from django.urls import reverse
from django.utils.module_loading import import_string
from django.views.debug import ExceptionReporter, SafeExceptionReporterFilter
from exam.models import Log, LogEvent
from exam.middleware.reporters import CustomExceptionReporter, CustomSafeExceptionReporterFilter
from exam.middleware.handlers import CustomAdminEmailHandler

class EventLogger:

    def __init__(self,
        django_logger = logging.getLogger("django"),
        # header_filter = "Cookie",
        report_filter = CustomSafeExceptionReporterFilter()
    ):
        # self.header_filter = re.compile(header_filter, flags=re.I)
        self._logger = django_logger
        self.filter = report_filter

    # FLAW 5: Security Logging and Monitoring Failures
    def log_event(self, request, event, msg="", actor=None):
        event_obj = LogEvent.objects.get(event_name=event)

        message = msg + "\n" + "User: " + str(actor) + "\n"
        message = message + self.filter.parse_request(request, event_obj.severity_level.level)
        # message = message + self.filter.parse_request(request, event_obj.severity_level.level)

        log_id = Log.objects.create(event_type=event_obj, message=message, actor=actor).pk

        if event_obj.severity_level.level > 1:
            message = (event_obj.severity_level.severity_name +
                    " level event occured. Check log event id " + str(log_id) + " for details.")
            subject = "Event Needs Attention"
            mail_admins(subject=subject, message=message, using="admin")
        # self._logger.info(msg)

class ExceptionLogger:

    def __init__(self,
        get_response,
        # header_filter = "Cookie",
        # method_filter = "auth|secret|pass|token",
        report_filter = CustomSafeExceptionReporterFilter()
    ):
        self.get_response = get_response
        # self.header_filter = re.compile(header_filter, flags=re.I)
        # self.method_filter = re.compile(method_filter, flags=re.I)
        self.filter = report_filter

    def __call__(self, request):
        response = self.get_response(request)
        return response

    def process_exception(self, request, exception):
        exc_info = sys.exc_info()
        exc_type, exc_value, exc_tb = exc_info

        tb = traceback.TracebackException(exc_type, exc_value, exc_tb)
        event_objects = LogEvent.objects.filter(event_name=exc_type)

        if not event_objects:
            event_objects = LogEvent.objects.filter(event_name="GeneralException")

        actor = request.user
        if actor.is_anonymous:
            actor = None

        event_obj = event_objects[0]
        message = "User: " + str(actor) + "\n"
        message = message + self.filter.parse_request(request, event_obj.severity_level.level) + "\n\n" + "".join(tb.format())
        # message = reporter.get_traceback_text()
        # msg = "User: " + str(request.user) + "\n"
        # msg = self._parse_request(request) + "\n\n" + "".join(tb.format())
        log_id = Log.objects.create(event_type=event_obj,
                                message=message,
                                actor=actor).pk

        message = f"An exception occured. Check log for event id {str(log_id)}."
        subject = "An Exception Occured"
        mail_admins(subject=subject, message=message, using="admin")

        user_message = f"An error occured. Please, contact the site administration at {settings.ADMINS[0]}."
        messages.info(request, user_message)
        return redirect(reverse("exam:index"))

default_event_logger = EventLogger()
