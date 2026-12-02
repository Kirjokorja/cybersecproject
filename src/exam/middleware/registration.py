from django.core.exceptions import ValidationError
from django.utils.translation import gettext as _

class CharacterPasswordValidator:
    def __init__(self, min_amount=2, special_chars=r"[~\!@#\$%\^&\*\(\)_\+-<>\.\?{}\":;'\[\]]"):
        self.special_chars = special_chars
        self.min_amount = min_amount

    def _contains_min_chars(self, password):
        found = 0
        for char in password:
            if char in self.special_chars:
                found += 1
            if found == self.min_amount:
                return True
        return False

    def _contains_min_digits(self, password):
        found = 0
        for char in password:
            if char.isdigit():
                found += 1
            if found == self.min_amount:
                return True
        return False

    def _contains_min_alpha(self, password):
        found = 0
        for char in password:
            if char.isalpha():
                found += 1
            if found == self.min_amount:
                return True
        return False

    def validate(self, password, user=None):
        if not self._contains_min_digits(password):
            raise ValidationError(
                _('Password must contain digits.')
            )
        if not self._contains_min_alpha(password):
            raise ValidationError(
                _('Password must contain letters.')
            )
        if not self._contains_min_chars(password):
            raise ValidationError(
                _('Password must contain special characters.')
            )

    def get_help_text(self):
        return "Your password must contain letters, digits and special characters."
