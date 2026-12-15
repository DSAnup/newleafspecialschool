# newleaf/form_mapping.py
from newleaf.forms import (
    BranchForm, ProgramStageForm, TherapyServiceForm, FocusAreaForm,
    SpecialistForm, SessionForm, EventForm, TestimonialForm,
    BlogPostForm, PartnerForm, ContactMessageForm, HomePageTemplateForm,
)

NEWLEAF_FORM_MAPPING = {
    "branch":         BranchForm,
    "programstage":   ProgramStageForm,
    "therapyservice": TherapyServiceForm,
    "focusarea":      FocusAreaForm,
    "specialist":     SpecialistForm,
    "session":        SessionForm,
    "event":          EventForm,
    "testimonial":    TestimonialForm,
    "blogpost":       BlogPostForm,
    "partner":        PartnerForm,
    "contactmessage": ContactMessageForm,
    "homepagetemplate": HomePageTemplateForm,
}