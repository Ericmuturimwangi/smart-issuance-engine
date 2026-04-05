from django.urls import path
from issuances.views import IssueItemView, IssuanceHistoryView

app_name = "issuances"

urlpatterns = [
    path("issue-item/", IssueItemView.as_view(), name="issue-item"),
    path("issuance-history/", IssuanceHistoryView.as_view(), name="issuance-history"),
]