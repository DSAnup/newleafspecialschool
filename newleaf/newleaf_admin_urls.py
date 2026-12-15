# newleaf/admin_urls.py  — ADMIN LIST VIEWS (mounted inside /administrator/)
from django.urls import path
from newleaf import newleaf_admin as newleaf_admin_views

app_name = "newleaf_admin"

urlpatterns = [
    path("branches/",            newleaf_admin_views.list_branch,            name="list_branch"),
    path("program-stages/",      newleaf_admin_views.list_programstage,      name="list_programstage"),
    path("therapy-services/",    newleaf_admin_views.list_therapyservice,    name="list_therapyservice"),
    path("focus-areas/",         newleaf_admin_views.list_focusarea,         name="list_focusarea"),
    path("specialists/",         newleaf_admin_views.list_specialist,        name="list_specialist"),
    path("sessions/",            newleaf_admin_views.list_session,           name="list_session"),
    path("events/",              newleaf_admin_views.list_event,             name="list_event"),
    path("testimonials/",        newleaf_admin_views.list_testimonial,       name="list_testimonial"),
    path("blog-posts/",          newleaf_admin_views.list_blogpost,          name="list_blogpost"),
    path("partners/",            newleaf_admin_views.list_partner,           name="list_partner"),
    path("contact-messages/",    newleaf_admin_views.list_contactmessage,    name="list_contactmessage"),
    path("home-templates/",      newleaf_admin_views.list_homepagetemplate,  name="list_homepagetemplate"),
]