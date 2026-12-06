from django.urls import path

from . import views

urlpatterns = [
    path("", views.cruscotto, name="cruscotto"),
    path("scadenziario/", views.scadenziario, name="scadenziario"),
    path("profilo-fiscale/", views.profilo, name="profilo_fiscale"),
    path("versamenti/", views.versamenti, name="versamenti"),
    path("versamenti/<int:pk>/", views.versamenti, name="versamento_modifica"),
    path("versamenti/<int:pk>/elimina/", views.versamento_elimina, name="versamento_elimina"),
    path("versamenti/<int:pk>/<str:quale>/", views.versamento_allegato, name="versamento_allegato"),
    path("versamenti/<int:pk>/<str:quale>/rimuovi/", views.versamento_rimuovi_allegato, name="versamento_rimuovi_allegato"),
    path("fattura/<int:fattura_pk>/incasso/", views.incasso_nuovo, name="incasso_nuovo"),
    path("incasso/<int:pk>/elimina/", views.incasso_elimina, name="incasso_elimina"),
]
