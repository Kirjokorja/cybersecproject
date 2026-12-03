import re
import sys

from django.template import TemplateDoesNotExist
from django.template.defaultfilters import pprint
from django.utils import timezone
from django.utils.encoding import force_str
from django.views import debug


class CustomSafeExceptionReporterFilter(debug.SafeExceptionReporterFilter):

    def __init__(self,
            header_filter = "API|AUTH|TOKEN|KEY|SECRET|PASS|SIGNATURE|COOKIE",
            method_filter = "API|AUTH|TOKEN|KEY|SECRET|PASS|SIGNATURE|HTTP_COOKIE",
            hidden_settings = "API|AUTH|TOKEN|KEY|SECRET|PASS|SIGNATURE|HTTP_COOKIE|SECURED"
        ):
        self.header_filter = re.compile(header_filter, flags=re.I)
        self.method_filter = re.compile(method_filter, flags=re.I)
        self.hidden_settings = re.compile(hidden_settings, flags=re.I)
        self.cleansed_substitute = "********************"

    def get_safe_request_headers(self, request):
        headers_dict = {}

        for h in request.headers:
            if self.header_filter.search(h):
                headers_dict[h] = self.cleansed_substitute
                continue
            headers_dict[h] = request.headers.get(h)

        return headers_dict

    def get_safe_method_params(self, request):
        method_dict = {}

        if request.method == "POST":
            method_dict = self.get_post_parameters(request)

        if request.method == "GET":
            method_dict = self.get_cleansed_multivaluedict(request, request.GET)

        return method_dict

    def parse_request(self, request, level):

        request_text = "Scheme: " + request.scheme + "\n"
        request_text = request_text + "Method: " + str(request.method) + "\n"
        request_text = request_text + "Path: " + str(request.get_full_path())

        safe_cookies = self.get_safe_cookies(request)
        for k in safe_cookies:
            request_text = request_text + "\n" + k + ": " + safe_cookies.get(k)

        if level > 1:
            safe_headers = self.get_safe_request_headers(request)
            for h in safe_headers:
                request_text = request_text + "\n" + h + ": " + safe_headers.get(h)

            request_text = request_text + "\n\n" + "Method params: " + "\n"

        safe_method_params = self.get_safe_method_params(request)
        for k in safe_method_params:
            request_text = request_text + "\n" + k + ": " + safe_method_params.get(k)

        return request_text

class CustomExceptionReporter(debug.ExceptionReporter):

    def __init__(self, request, exc_type, exc_value, tb, is_email=False):
        super().__init__(
            request=request,
            exc_type=exc_type,
            exc_value=exc_value,
            tb=tb,
            is_email=is_email
        )

    def get_traceback_data(self):
        """Return a dictionary containing traceback information."""
        if self.exc_type and issubclass(self.exc_type, TemplateDoesNotExist):
            self.template_does_not_exist = True
            self.postmortem = self.exc_value.chain or [self.exc_value]

        frames = self.get_traceback_frames()
        for i, frame in enumerate(frames):
            if "vars" in frame:
                frame_vars = []
                for k, v in frame["vars"]:
                    v = pprint(v)
                    # Trim large blobs of data
                    if len(v) > 4096:
                        v = "%s… <trimmed %d bytes string>" % (v[0:4096], len(v))
                    frame_vars.append((k, v))
                frame["vars"] = frame_vars
            frames[i] = frame

        unicode_hint = ""
        if self.exc_type and issubclass(self.exc_type, UnicodeError):
            start = getattr(self.exc_value, "start", None)
            end = getattr(self.exc_value, "end", None)
            if start is not None and end is not None:
                unicode_str = self.exc_value.args[1]
                unicode_hint = force_str(
                    unicode_str[max(start - 5, 0) : min(end + 5, len(unicode_str))],
                    "ascii",
                    errors="replace",
                )
        from django import get_version

        if self.request is None:
            user_str = None
        else:
            try:
                user_str = str(self.request.user)
            except Exception:
                # request.user may raise OperationalError if the database is
                # unavailable, for example.
                user_str = "[unable to retrieve the current user]"

        c = {
            "is_email": self.is_email,
            "unicode_hint": unicode_hint,
            "frames": frames,
            "request": self.request,
            # "request_meta": self.filter.get_safe_request_meta(self.request),
            "request_COOKIES_items": self.filter.get_safe_cookies(self.request).items(),
            "user_str": user_str,
            "filtered_POST_items": list(
                self.filter.get_post_parameters(self.request).items()
            ),
            # "settings": self.filter.get_safe_settings(),
            "sys_executable": sys.executable,
            # "sys_version_info": "%d.%d.%d" % sys.version_info[0:3],
            "server_time": timezone.now(),
            # "django_version_info": get_version(),
            # "sys_path": sys.path,
            "template_info": self.template_info,
            "template_does_not_exist": self.template_does_not_exist,
            "postmortem": self.postmortem,
        }
        if self.request is not None:
            c["request_GET_items"] = self.request.GET.items()
            # c["request_FILES_items"] = self.request.FILES.items()
            # c["request_insecure_uri"] = self._get_raw_insecure_uri()
            c["raising_view_name"] = debug.get_caller(self.request)

        # Check whether exception info is available
        if self.exc_type:
            c["exception_type"] = self.exc_type.__name__
        if self.exc_value:
            c["exception_value"] = getattr(
                self.exc_value, "raw_error_message", self.exc_value
            )
            if exc_notes := getattr(self.exc_value, "__notes__", None):
                c["exception_notes"] = "\n" + "\n".join(exc_notes)
        if frames:
            c["lastframe"] = frames[-1]
        return c
