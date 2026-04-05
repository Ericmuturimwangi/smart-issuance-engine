from django.urls import path

from items.views import (
    ItemListCreateView,
    ItemDetailView,
    RecipientListCreateView,
    RecipientDetailView,
)

urlpatterns = [
    path("", ItemListCreateView.as_view(), name="item-list-create"),
    path("<int:pk>/", ItemDetailView.as_view(), name="item-detail"),

    path("recipients/", RecipientListCreateView.as_view(), name="recipient-list-create"),
    path("recipients/<int:pk>/", RecipientDetailView.as_view(), name="recipient-detail"),
]