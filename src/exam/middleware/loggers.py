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

class EventLogger:

    def __init__(self,
                django_logger=logging.getLogger("django"),
                header_filter = "Cookie"
    ):
        self.header_filter = re.compile(header_filter, flags=re.I)
        self._logger = django_logger

    def _parse_request(self, request, level):
        request_text = "User: " + str(request.user) + "\n"
        request_text = request_text + "Scheme: " + request.scheme + "\n"
        request_text = request_text + "Method: " + str(request.method) + "\n"
        request_text = request_text + "Path: " + request.get_full_path()

        if level > 2:
            for h in request.headers:
                if self.header_filter.search(h):
                    request_text = request_text + "\n" + h + ": ******"
                    continue
                request_text = request_text + "\n" + h + ": " + request.headers.get(h)
        if level == 2:
            request_text = request_text + "\n" + "Host: " + request.headers.get("Host")

        return request_text

    # FLAW 5: Security Logging and Monitoring Failures
    def log_event(self, request, event, msg="", actor=None):
        event_obj = LogEvent.objects.get(event_name=event)
        message = msg + "\n" + self._parse_request(request, event_obj.severity_level.level)

        log_id = Log.objects.create(event_type=event_obj, message=message, actor=actor).pk

        if event_obj.severity_level.level > 1:
            message = (event_obj.severity_level.severity_name +
                       " level event occured. Check log event id " + str(log_id) + " for details.")
            subject = "Event Needs Attention"
            mail_admins(subject=subject, message=message, using="admin")
        # self._logger.info(msg)

class ExceptionLogger:
    def __init__(self, get_response,
                 header_filter = "Cookie",
                 method_filter = "auth|secret|pass|token"
    ):
        self.get_response = get_response
        self.header_filter = re.compile(header_filter, flags=re.I)
        self.method_filter = re.compile(method_filter, flags=re.I)

    def __call__(self, request):
        response = self.get_response(request)
        return response

    def _parse_request(self, request):
        request_text = "User: " + str(request.user) + "\n"
        request_text = request_text + "Scheme: " + request.scheme + "\n"
        request_text = request_text + "Method: " + str(request.method) + "\n"
        request_text = request_text + "Path: " + str(request.get_full_path())

        for h in request.headers:
            if self.header_filter.search(h):
                request_text = request_text + "\n" + h + ": ******"
                continue
            request_text = request_text + "\n" + h + ": " + request.headers.get(h)

        request_text = request_text + "\n\n" + "Method params" + "\n"

        if request.method == "POST":
            for k in request.POST:
                if self.method_filter.search(k):
                    request_text = request_text + "\n" + k + ": ******"
                    continue
                request_text = request_text + "\n" + k + ": " + request.POST.get(k)

        if request.method == "GET":
            for k in request.GET:
                if self.method_filter.search(k):
                    request_text = request_text + "\n" + k + ": ******"
                    continue
                request_text = request_text + "\n" + k + ": " + request.GET.get(k)

        return request_text

    def process_exception(self, request, exception):
        exc_type, exc_value, exc_tb = sys.exc_info()
        tb = traceback.TracebackException(exc_type, exc_value, exc_tb)
        event_objects = LogEvent.objects.filter(event_name=exc_type)

        if not event_objects:
            event_objects = LogEvent.objects.filter(event_name="GeneralException")

        actor = request.user
        if actor.is_anonymous:
            actor = None

        event_obj = event_objects[0]
        msg = self._parse_request(request) + "\n\n" + "".join(tb.format())
        log_id = Log.objects.create(event_type=event_obj,
                                message=msg,
                                actor=actor).pk

        if event_obj.severity_level.level > 1:
            message = f"An exception occured. Check log for event id {str(log_id)}."
            subject = "An Exception Occured"
            mail_admins(subject=subject, message=message, using="admin")

        user_message = f"An error occured. Contact the site administration at {settings.ADMINS}."
        messages.info(request, user_message)
        return redirect(reverse("exam:index"))

default_event_logger = EventLogger()
