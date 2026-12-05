from django.urls import include, path
from exam.views import ExamView, RegisterUserView, LoginView
from . import views

app_name = "exam"

# FLAW 1: Broken Access Control
# extra_patterns = [
#     path("", ExamView.as_view(), name="exam"),
#     path("<int:exam_id>/", ExamView.as_view(), name="exam-num"),
#     path("<int:exam_id>/question/<int:question_id>/", views.question, name="question"),
#     path("<int:exam_id>/results/", views.results_view, name="results"),
# ]

exam_extra_patterns = [
    path("", ExamView.as_view(), name="exam"),
    path("<int:exam_id>/question/<int:question_id>/", views.question_view, name="question"),
    path("<int:exam_id>/results/<str:participant>/", views.results_view, name="results"),
]

login_extra_patterns = [
    path("", LoginView.as_view(), name="login"),
    # path("verify", views.verify_login, name="verify"),
]

urlpatterns = [
    path("login/", include(login_extra_patterns)),
    path("logout/", views.logout_view, name="logout"),
    path("", views.index, name="index"),
    path("register-user/", RegisterUserView.as_view(), name="register-user"),
    path("exam/", include(exam_extra_patterns)),
]
