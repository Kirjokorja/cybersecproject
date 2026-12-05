import sys
import traceback

from django.conf import settings
from django.core.mail import mail_admins
from django.contrib import messages
from django.shortcuts import redirect
from django.urls import reverse
from django.utils.deprecation import MiddlewareMixin
from exam.models import Log, LogEvent
from exam.middleware.reporters import CustomSafeExceptionReporterFilter

class EventLogger:

    def __init__(self,
        # FLAW 5: Security Logging and Monitoring Failures
        # report_filter = CustomSafeExceptionReporterFilter(header_filter = "API|AUTH|TOKEN|KEY|SECRET|PASS|SIGNATURE|COOKIE|HOST|Sec-Ch-Ua|User-Agent")
        report_filter = CustomSafeExceptionReporterFilter(header_filter = "API|AUTH|TOKEN|KEY|SECRET|PASS|SIGNATURE|COOKIE")
    ):
        self.filter = report_filter

    def log_event(self, request, event, msg="", actor=None):
        event_obj = LogEvent.objects.get(event_name=event)

        message = f"{msg}\nUser: {actor}\n"
        message += self.filter.parse_request(request, event_obj.severity_level.level)

        log_id = Log.objects.create(event_type=event_obj, message=message, actor=actor).pk

        if event_obj.severity_level.level > 1:
            message = (f"{event_obj.severity_level.severity_name}" +
                       f" level event occured. Check log event id {log_id} for details.")
            subject = "Event Needs Attention"
            mail_admins(subject=subject, message=message, using="admin")

class EventMiddleware(MiddlewareMixin):

    def process_request(self, request):
        print("in middleware test")
        print(request.get_full_path())
        if request.user:
            print(str(request.user.is_authenticated))
        print(str(bool(request.session.get("mfa", {}).get("verified"))))
        # event_obj = LogEvent.objects.get(event_name=event)

        # message = f"{msg}\nUser: {actor}\n"
        # message += self.filter.parse_request(request, event_obj.severity_level.level)

        # log_id = Log.objects.create(event_type=event_obj, message=message, actor=actor).pk

        # if event_obj.severity_level.level > 1:
        #     message = (f"{event_obj.severity_level.severity_name}" +
        #                 f" level event occured. Check log event id {log_id} for details.")
        #     subject = "Event Needs Attention"
        #     mail_admins(subject=subject, message=message, using="admin")

    # def log_event(self, request, event, msg="", actor=None):
    #     event_obj = LogEvent.objects.get(event_name=event)

    #     message = f"{msg}\nUser: {actor}\n"
    #     message += self.filter.parse_request(request, event_obj.severity_level.level)

    #     log_id = Log.objects.create(event_type=event_obj, message=message, actor=actor).pk

    #     if event_obj.severity_level.level > 1:
    #         message = (f"{event_obj.severity_level.severity_name}" +
    #                    f" level event occured. Check log event id {log_id} for details.")
    #         subject = "Event Needs Attention"
    #         mail_admins(subject=subject, message=message, using="admin")

class ExceptionLogger:

    def __init__(self,
        get_response,
        report_filter = CustomSafeExceptionReporterFilter()
    ):
        self.get_response = get_response
        self.filter = report_filter

    def __call__(self, request):
        return self.get_response(request)

    def process_exception(self, request, exception):
        exc_info = sys.exc_info()
        exc_type, exc_value, exc_tb = exc_info

        tb = traceback.TracebackException(exc_type, exc_value, exc_tb)
        event_objects = LogEvent.objects.filter(event_name=exc_type)

        if not event_objects:
            event_objects = LogEvent.objects.filter(event_name="GeneralException")
        event_obj = event_objects[0]

        actor = request.user
        message = f"User: {actor}\n"

        if actor.is_anonymous:
            actor = None

        parsed_request = self.filter.parse_request(request, event_obj.severity_level.level)
        message += f"{parsed_request}\n\n" + "".join(tb.format())

        log_id = Log.objects.create(event_type=event_obj,
                                message=message,
                                actor=actor).pk

        message = f"An error occured. Check log for event id {log_id}."
        subject = "An Error Occured"
        mail_admins(subject=subject, message=message, using="admin")

        user_message = ("An error occured. " +
                        f"Please, contact the site administration at {settings.ADMINS[0]}.")
        messages.info(request, user_message)
        return redirect(reverse("exam:index"))

default_event_logger = EventLogger()
