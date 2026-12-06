from django.db import models
from django.contrib.auth.models import AbstractUser
# FLAW 2: Cryptographic Failures
# import secured_fields

class User(AbstractUser):
    # FLAW 2: Cryptographic Failures
    # email = secured_fields.EncryptedCharField()
    login_attempts = models.IntegerField(default=0)
    lockout_time = models.DateTimeField(auto_now=True)

class Choice(models.Model):
    choice_text = models.CharField(max_length=200)

    def __str__(self):
        return str(self.choice_text)

class Question(models.Model):
    question_text = models.CharField(max_length=200)
    answer = models.OneToOneField(Choice, on_delete=models.PROTECT)
    choices = models.ManyToManyField(Choice, related_query_name="questions")

    def __str__(self):
        return str(self.question_text)

class Exam(models.Model):
    name = models.CharField(max_length=200, default="Exam")
    questions = models.ManyToManyField(Question)

    def __str__(self):
        return str(self.name)

class Result(models.Model):
    exam = models.ForeignKey(Exam, on_delete=models.CASCADE)
    participant = models.ForeignKey(User, on_delete=models.CASCADE)
    question = models.ForeignKey(Question, on_delete=models.CASCADE)
    answered = models.IntegerField(default=-1)

    def __str__(self):
        return f"""{str(self.participant.username)}
                {str(self.exam.name)}
                {str(self.question.question_text)}"""

class EventSeverity(models.Model):
    severity_name = models.CharField(unique=True)
    level = models.IntegerField(unique=True)

    def __str__(self):
        return str(self.severity_name)

class EventGroup(models.Model):
    group_name = models.CharField(unique=True)
    severity_level = models.ForeignKey(EventSeverity, on_delete=models.CASCADE)

    def __str__(self):
        return str(self.group_name)

class LogEvent(models.Model):
    event_group = models.ForeignKey(EventGroup, on_delete=models.CASCADE)
    event_name = models.CharField()
    severity_level = models.ForeignKey(EventSeverity, on_delete=models.CASCADE)

    def __str__(self):
        return str(self.event_group.group_name) + ": " + str(self.event_name)

class Log(models.Model):
    time = models.DateTimeField(auto_now=True)
    event_type = models.ForeignKey(LogEvent, null=True, on_delete=models.SET_NULL)
    # FLAW 2: Cryptographic Failures
    # message = secured_fields.EncryptedTextField()
    message = models.TextField()
    actor = models.ForeignKey(User, null=True, on_delete=models.SET_NULL)

    def __str__(self):
        if self.event_type:
            return str(self.time) + " " + str(self.event_type)
        return str(self.time) + " " + str(self.message)
