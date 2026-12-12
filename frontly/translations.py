"""Translations of Frontly V1's built-in public texts (Settings > Translations).

Read from the editor bundle (main.6940c693.js, component ``e2r``) and checked on the demo app:

- ``app.translations = {<key>: <text>}``, saved whole with ``POST /app_settings/ {translations}``.
- The keys are a fixed list of texts Frontly draws itself: search and filter labels, form validation messages,
  notifications, the detail view's buttons, calendar days, the user menu, the profile page, filter operators.
  The live app reads ``translations.<key>`` and falls back to the English default.
- Your own texts (page titles, block labels, buttons, the login header) are not here: they are written in the
  pages and settings themselves, in any language.
"""
from __future__ import annotations

from typing import Any

# key: (English default, category). Generated from the bundle; calendar months are listed in the editor but
# no runtime code reads them in this bundle version.
KEYS = {
    'min': ('Min', 'Filters'),
    'max': ('Max', 'Filters'),
    'between': ('Between', 'Filters'),
    'and': ('And', 'Filters'),
    'selection': ('Selection', 'Filters'),
    'selections': ('Selections', 'Filters'),
    'clear': ('Clear', 'Filters'),
    'selectText': ('Select', 'Filters'),
    'true': ('True', 'Filters'),
    'false': ('False', 'Filters'),
    'searchText': ('Search', 'Filters'),
    'filtersText': ('Filters', 'Filters'),
    'filterAny': ('Any', 'Filters'),
    'filterIs': ('In', 'Filters'),
    'uploadBrowse': ('Browse', 'Upload widget'),
    'uploadTitleSingle': ('Drag and Drop an asset here', 'Upload widget'),
    'uploadTitleMulti': ('Drag and Drop an asset here', 'Upload widget'),
    'uploadDropTitleSingle': ('Drop a file to upload', 'Upload widget'),
    'uploadDropTitleMulti': ('Drop files to upload', 'Upload widget'),
    'uploadUrlTitle': ('Public URL of file to upload:', 'Upload widget'),
    'uploadFiles': ('My Files', 'Upload widget'),
    'uploadWebAddress': ('Web Address', 'Upload widget'),
    'uploadCamera': ('Camera', 'Upload widget'),
    'uploadCameraCapture': ('Capture', 'Upload widget'),
    'uploadCameraCancel': ('Cancel', 'Upload widget'),
    'uploadCameraTakePicture': ('Take a picture and upload it', 'Upload widget'),
    'uploadCameraExplanation': ('Make sure that your camera is connected and that your browser allows camera capture. When ready, click Capture.', 'Upload widget'),
    'uploadCameraError': ('Failed to access camera', 'Upload widget'),
    'uploadCameraRetry': ('Retry Camera', 'Upload widget'),
    'recordCreated': ('Record Created', 'Form'),
    'noFile': ('No File', 'Form'),
    'selectFile': ('Select File', 'Form'),
    'confirmPassword': ('Confirm Password', 'Form'),
    'invalidEmail': ('Please enter a valid email', 'Login and sign-up'),
    'invalidPassword': ('Please enter a more secure password', 'Login and sign-up'),
    'validationChecked': ('This field must be checked.', 'Validation'),
    'validationRequired': ('This field is required.', 'Validation'),
    'validationInvalidNumber': ('Invalid number format.', 'Validation'),
    'validationInvalidEmail': ('Invalid email format.', 'Validation'),
    'valiationInvalidAlphabetical': ('Only letters and spaces are allowed.', 'Validation'),
    'validationMinOffsetNumber': ('Minimum value should be', 'Validation'),
    'validationMaxOffsetNumber': ('Maximum value should be', 'Validation'),
    'validationMinOffsetText': ('Minimum value should be', 'Validation'),
    'validationMaxOffsetText': ('Maximum value should be', 'Validation'),
    'noEventsText': ('No events on this date', 'Calendar'),
    'calendarSundayLetter': ('S', 'Calendar'),
    'calendarMondayLetter': ('M', 'Calendar'),
    'calendarTuesdayLetter': ('T', 'Calendar'),
    'calendarWednesdayLetter': ('W', 'Calendar'),
    'calendarThursdayLetter': ('T', 'Calendar'),
    'calendarFridayLetter': ('F', 'Calendar'),
    'calendarSaturdayLetter': ('S', 'Calendar'),
    'showAll': ('Show All', 'Detail view'),
    'resetYourPassword': ('Reset Your Password', 'Password reset'),
    'updatePassword': ('Update Password', 'Password reset'),
    'password': ('Password', 'Password reset'),
    'noResultsMatch': ('No results match this search', 'Other'),
    'logout': ('Logout', 'Other'),
    'loggedOut': ('Logged Out', 'Other'),
    'editProfile': ('Edit Profile', 'User profile'),
    'saveProfile': ('Save Profile', 'User profile'),
    'passwordDescription': ('Password Description', 'User profile'),
    'passwordTitle': ('Password Title', 'User profile'),
    'firstName': ('First Name', 'User profile'),
    'lastName': ('Last Name', 'User profile'),
    'email': ('Email', 'User profile'),
    'resetPassword': ('Reset Password', 'User profile'),
    'actions': ('Actions', 'Other'),
    'unsavedChangesWarningHeader': ('Close With Unsaved Changes?', 'Other'),
    'unsavedChangesWarning': ('There are unsaved changes. Are you sure you want to close?', 'Other'),
    'confirmationCancel': ('Cancel', 'Confirmation'),
    'confirmationConfirm': ('Confirm', 'Confirmation'),
    'detailViewSave': ('Save', 'Detail view'),
    'detailViewDelete': ('Delete', 'Detail view'),
    'detailViewDeleteConfirmationTitle': ('Delete Record', 'Detail view'),
    'detailViewDeleteConfirmationText': ('Are you sure you want to delete this record?', 'Detail view'),
    'savedNotification': ('Saved', 'Other'),
    'deletedNotification': ('Deleted', 'Other'),
    'calendarMonthJanuary': ('January', 'Calendar'),
    'calendarMonthFebruary': ('February', 'Calendar'),
    'calendarMonthMarch': ('March', 'Calendar'),
    'calendarMonthApril': ('April', 'Calendar'),
    'calendarMonthMay': ('May', 'Calendar'),
    'calendarMonthJune': ('June', 'Calendar'),
    'calendarMonthJuly': ('July', 'Calendar'),
    'calendarMonthAugust': ('August', 'Calendar'),
    'calendarMonthSeptember': ('September', 'Calendar'),
    'calendarMonthOctober': ('October', 'Calendar'),
    'calendarMonthNovember': ('November', 'Calendar'),
    'calendarMonthDecember': ('December', 'Calendar'),
    'equals': ('Equals', 'Operators'),
    'does_not_equal': ('Does Not Equal', 'Operators'),
    'greater_than': ('Greater Than', 'Operators'),
    'less_than': ('Less Than', 'Operators'),
    'contains': ('Contains', 'Operators'),
    'does_not_contain': ('Does Not Contain', 'Operators'),
    'in': ('In', 'Operators'),
    'not_in': ('Not In', 'Operators'),
    'is_true': ('Is True', 'Operators'),
    'is_false': ('Is False', 'Operators'),
    'length_greater_than': ('Length Greater Than', 'Operators'),
    'length_less_than': ('Length Less Than', 'Operators'),
    'date_equals': ('Date Equals', 'Operators'),
    'date_after': ('Date After', 'Operators'),
    'date_before': ('Date Before', 'Operators'),
    'date_in_range': ('Date In Range', 'Operators'),
    'exists': ('Exists', 'Operators'),
    'does_not_exist': ('Does Not Exist', 'Operators'),
    'array_contains': ('Array Contains', 'Operators'),
    'array_does_not_contain': ('Array Does Not Contain', 'Operators'),
    'array_contains_all': ('Array Contains All', 'Operators'),
    'array_contains_any': ('Array Contains Any', 'Operators'),
}


def known_keys(category: str | None = None) -> list[dict]:
    return [{"key": k, "default": t, "category": c} for k, (t, c) in KEYS.items()
            if category is None or c.lower() == category.lower()]


class TranslationsMixin:
    """Methods mixed into ``frontly.client.Frontly``."""

    def list_translations(self, app_id: int, category: str | None = None, only_set: bool = False) -> dict:
        """Every built-in text with its English default and the app's translation (if any)."""
        cur = ((self.config(app_id).get("app") or {}).get("translations") or {})
        rows = [{**k, "translation": cur.get(k["key"], "")} for k in known_keys(category)]
        if only_set:
            rows = [r for r in rows if r["translation"]]
        unknown = {k: v for k, v in cur.items() if k not in KEYS}
        return {"translations": rows, "set": sum(1 for v in cur.values() if v), "unknown_keys": unknown,
                "categories": sorted({c for _, c in KEYS.values()})}

    def set_translations(self, app_id: int, translations: dict[str, Any], replace: bool = False,
                         dry_run: bool = False) -> dict:
        """Merge {key: text} into the app's translations (replace=True: the given dict becomes the whole set).
        An empty text removes the key (the English default comes back). Unknown keys are refused."""
        from .client import FrontlyError
        bad = [k for k in translations if k not in KEYS]
        if bad:
            raise FrontlyError(f"unknown translation keys {bad}: see list_translations for the keys")
        cur = dict((self.config(app_id, fresh=True).get("app") or {}).get("translations") or {})
        new = {} if replace else dict(cur)
        for k, v in translations.items():
            if v is None or str(v) == "":
                new.pop(k, None)
            else:
                new[k] = str(v)
        changes = {k: {"from": cur.get(k, ""), "to": new.get(k, "")} for k in set(cur) | set(new)
                   if cur.get(k) != new.get(k)}
        if dry_run or not changes:
            return {"dry_run": dry_run, "changes": changes}
        self.update_app_settings(app_id, {"translations": new})
        return {"saved": True, "changes": changes}
