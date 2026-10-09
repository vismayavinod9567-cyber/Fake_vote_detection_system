from django.urls import path
from.import views
urlpatterns = [
    path('', views.index, name='index'),
    path('vote/', views.vote, name='vote'),
    path('candidate/',views.candidate,name='candidate'),
    path('status',views.status,name='status'),
    path('login/', views.login_mobile_view, name='login_mobile'),
    path('verify-otp/', views.verify_otp_view, name='verify_otp'),
    path('logout/', views.logout_view, name='logout'),
   path("candidate/<int:id>/", views.candidate_detail, name="candidate_detail"),
   path("candidate_vote/", views.candidate_vote, name="candidate_vote"),
   # Face verification + voting
path("verify-face/", views.verify_face, name="verify_face"),
path("start-verify/", views.start_verify, name="start_verify"),
path("submit-vote/", views.submit_vote, name="submit_vote"),
path("vote_now/", views.candidate_select, name="vote_now"),
path("face-verify-process/", views.face_verify_process, name="face_verify_process"),

]
