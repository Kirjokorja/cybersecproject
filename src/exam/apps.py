from django.apps import AppConfig


class ExamConfig(AppConfig):
    name = "exam"

    def ready(self):
        import exam.middleware.signals