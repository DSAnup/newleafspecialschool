# newleaf/admin_urls.py  — ADMIN LIST VIEWS (mounted inside /administrator/)
from django.urls import path
from newleaf import newleaf_admin as newleaf_admin_views

app_name = "newleaf_admin"

urlpatterns = [
    path("generic-settings/",    newleaf_admin_views.generic_settings,       name="generic_settings"),
    path("icon-assets/",         newleaf_admin_views.icon_assets,            name="icon_assets"),
    path("home-banner/",         newleaf_admin_views.home_one_banner_settings, name="home_one_banner_settings"),
    path("home-about/",          newleaf_admin_views.home_one_about_settings,  name="home_one_about_settings"),
    path("about-counter/",       newleaf_admin_views.about_counter_settings,    name="about_counter_settings"),
    path("about-stories/",       newleaf_admin_views.list_aboutstory,          name="list_aboutstory"),
    path("about-values/",        newleaf_admin_views.list_aboutvalues,         name="list_aboutvalues"),
    path("about-offers/",        newleaf_admin_views.list_aboutoffer,          name="list_aboutoffer"),
    path("team-milestones/",     newleaf_admin_views.list_teammilestone,       name="list_teammilestone"),
    path("team-qualified/",      newleaf_admin_views.list_teamqualified,       name="list_teamqualified"),
    path("gallery-categories/",  newleaf_admin_views.list_gallerycategory,     name="list_gallerycategory"),
    path("gallery-images/",      newleaf_admin_views.list_galleryimage,        name="list_galleryimage"),
    path("opening-hours/",       newleaf_admin_views.list_openinghour,         name="list_openinghour"),
    path("faqs/",                newleaf_admin_views.list_faq,                 name="list_faq"),
    path("enquiries/",           newleaf_admin_views.list_clientenquiry,       name="list_clientenquiry"),
    path("enquiries/<int:pk>/view/", newleaf_admin_views.view_clientenquiry, name="view_clientenquiry"),
    path("enquiries/<int:pk>/followup/", newleaf_admin_views.followup_clientenquiry, name="followup_clientenquiry"),
    path("enquiries/<int:pk>/history/", newleaf_admin_views.history_clientenquiry, name="history_clientenquiry"),
    path("contact-messages/",    newleaf_admin_views.list_contactmessage,    name="list_contactmessage"),
    path("contact-messages/<int:pk>/view/", newleaf_admin_views.view_contactmessage, name="view_contactmessage"),
    path("branches/",            newleaf_admin_views.list_branch,            name="list_branch"),
    path("program-stages/",      newleaf_admin_views.list_programstage,      name="list_programstage"),
    path("therapy-services/",    newleaf_admin_views.list_therapyservice,    name="list_therapyservice"),
    path("focus-areas/",         newleaf_admin_views.list_focusarea,         name="list_focusarea"),
    path("specialists/",         newleaf_admin_views.list_specialist,        name="list_specialist"),
    path("sessions/",            newleaf_admin_views.list_session,           name="list_session"),
    path("events/",              newleaf_admin_views.list_event,             name="list_event"),
    path("testimonials/",        newleaf_admin_views.list_testimonial,       name="list_testimonial"),
    path("home-templates/",      newleaf_admin_views.list_homepagetemplate,  name="list_homepagetemplate"),
]