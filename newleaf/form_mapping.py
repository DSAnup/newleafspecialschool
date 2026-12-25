# newleaf/form_mapping.py
from newleaf.forms import (
    BranchForm, ProgramStageForm, TherapyServiceForm, FocusAreaForm,
    SpecialistForm, SessionForm, EventForm, TestimonialForm,
    ContactMessageForm, HomePageTemplateForm, GenericSettingsForm,
    HomeOneBannerForm, HomeOneAboutSectionForm,
    AboutCounterForm, AboutStoryForm, AboutValuesForm, AboutOfferForm,
    TeamMilestoneForm, TeamQualifiedForm,
    GalleryCategoryForm, GalleryImageForm,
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
    "contactmessage": ContactMessageForm,
    "homepagetemplate": HomePageTemplateForm,
    "genericsettings": GenericSettingsForm,
    "homeonebanner": HomeOneBannerForm,
    "homeoneaboutsection": HomeOneAboutSectionForm,
    "aboutcounter": AboutCounterForm,
    "aboutstory": AboutStoryForm,
    "aboutvalues": AboutValuesForm,
    "aboutoffer": AboutOfferForm,
    "teammilestone": TeamMilestoneForm,
    "teamqualified": TeamQualifiedForm,
    "gallerycategory": GalleryCategoryForm,
    "galleryimage": GalleryImageForm,
}