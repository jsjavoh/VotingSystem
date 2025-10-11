from django.urls import path
from .views import VoteView, OrganizationsAdminView, EmployeesByDepartmentView

urlpatterns = [
    path('organization/', OrganizationsAdminView.as_view(), name='organizationAdmin'),
    path('get-employees/', EmployeesByDepartmentView.as_view(), name='get_employees'),

    path('<str:organization_slug>/', VoteView.as_view(), name='vote'),


]
