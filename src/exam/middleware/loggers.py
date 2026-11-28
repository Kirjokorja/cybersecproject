import logging
import sys
import traceback
import re
import django
from django.conf import settings
from django.core.exceptions import ObjectDoesNotExist
from django.db.utils import OperationalError
from django.views.debug import ExceptionReporter, SafeExceptionReporterFilter
from django.utils.module_loading import import_string
from exam.models import Log, LogEvent

class EventLogger:

    def __init__(self,
                django_logger=logging.getLogger("django"),
                header_filter = "Cookie"
    ):
        self.header_filter = re.compile(header_filter, flags=re.I)
        self._logger = django_logger

    def _parse_request(self, request, level):
        request_text = ""
        request_text = request_text + "User: " + str(request.user) + "\n"
        request_text = request_text + "Scheme: " + request.scheme + "\n"
        request_text = request_text + "Method: " + str(request.method) + "\n"
        request_text = request_text + "Path: " + request.get_full_path()

        if level > 1:
            for h in request.headers:
                if self.header_filter.search(h):
                    continue
                request_text = request_text + "\n" + h + ": " + request.headers.get(h)
        else:
            request_text = request_text + "\n" + "Host: " + request.headers.get("Host")

        return request_text

    # FLAW 5: Security Logging and Monitoring Failures
    def log_event(self, request, event, msg="", actor=None):
        # event_obj = LogEvent.objects.get(event_name=event)
        # message = msg + "\n" + self._parse_request(request, event_obj.severity_level.level)
        # Log.objects.create(event_type=event_obj, message=message, actor=actor)
        self._logger.info(msg)

class ExceptionLogger:
    def __init__(self, get_response,
                 header_filter = "Cookie"
    ):
        self.get_response = get_response
        self.header_filter = re.compile(header_filter, flags=re.I)

    def __call__(self, request):
        response = self.get_response(request)
        return response

    def _parse_request(self, request):
        request_text = ""
        request_text = request_text + "User: " + str(request.user) + "\n"
        request_text = request_text + "Scheme: " + request.scheme + "\n"
        request_text = request_text + "Method: " + str(request.method) + "\n"
        request_text = request_text + "Path: " + str(request.get_full_path())
        for h in request.headers:
            if self.header_filter.search(h):
                continue
            request_text = request_text + "\n" + h + ": " + request.headers.get(h)

    def process_exception(self, request, exception):
        exc_type, exc_value, exc_tb = sys.exc_info()
        tb = traceback.TracebackException(exc_type, exc_value, exc_tb)
        event_objects = LogEvent.objects.filter(event_name=exc_type)
        if not event_objects:
            event_objects = LogEvent.objects.filter(event_name="GeneralException")
        msg = self._parse_request(request) + "\n\n" + "".join(tb.format())
        Log.objects.create(event_type=event_objects[0],
                                message=msg,
                                actor=request.user)

default_event_logger = EventLogger()
