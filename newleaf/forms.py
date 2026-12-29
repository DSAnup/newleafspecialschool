# newleaf/forms.py
from django import forms
from administrator.mixins import CustomWidgetMixin
from newleaf.models import (
    Branch, ProgramStage, TherapyService, FocusArea,
    Specialist, Session, Event, Testimonial,
    ContactMessage, HomePageTemplate, GenericSettings,
    HomeOneBanner, HomeOneAboutSection,
    AboutCounter, AboutStory, AboutValues, AboutOffer,
    TeamMilestone, TeamQualified,
    GalleryCategory, GalleryImage,
    FAQ, ClientEnquiry, OpeningHour,
)


class BranchForm(CustomWidgetMixin, forms.ModelForm):
    class Meta:
        model  = Branch
        fields = [
            "name", "slug", "address", "phone", "email", 'fb_link',
            "map_embed", "image", "opening_hours",
            "is_main", "order", "is_active",
        ]
        widgets = {
            "address": forms.Textarea(attrs={"rows": 3}),
            "map_embed": forms.Textarea(attrs={"rows": 3}),
        }


class ProgramStageForm(CustomWidgetMixin, forms.ModelForm):
    class Meta:
        model  = ProgramStage
        fields = [
            "title", "age_range", "description", "icon",
            "variant", "order", "is_active",
        ]
        widgets = {"description": forms.Textarea(attrs={"rows": 3})}


class TherapyServiceForm(CustomWidgetMixin, forms.ModelForm):
    class Meta:
        model  = TherapyService
        fields = [
            "title", "slug", "description", "image",
            "feature_1", "feature_2", "variant", "order", "is_active",
        ]
        widgets = {"description": forms.Textarea(attrs={"rows": 3})}


class FocusAreaForm(CustomWidgetMixin, forms.ModelForm):
    class Meta:
        model  = FocusArea
        fields = ["title", "icon", "variant", "order", "is_active"]


class SpecialistForm(CustomWidgetMixin, forms.ModelForm):
    class Meta:
        model  = Specialist
        fields = [
            "name", "slug", "designation", "photo", "bio", "branch",
            "facebook", "instagram", "twitter", "linkedin",
            "order", "is_active",
        ]
        widgets = {"bio": forms.Textarea(attrs={"rows": 4})}


class SessionForm(CustomWidgetMixin, forms.ModelForm):
    class Meta:
        model  = Session
        fields = [
            "title", "slug", "image", "age_range", "duration",
            "price", "rating", "review_count",
            "specialist", "variant", "branch",
            "order", "is_featured", "is_active",
        ]


class EventForm(CustomWidgetMixin, forms.ModelForm):
    class Meta:
        model  = Event
        fields = [
            "title", "slug", "start_date", "time_text", "location",
            "description", "image", "branch",
            "variant", "order", "is_active",
        ]
        widgets = {
            "start_date": forms.DateInput(attrs={"type": "date"}),
            "description": forms.Textarea(attrs={"rows": 4}),
        }


class TestimonialForm(CustomWidgetMixin, forms.ModelForm):
    class Meta:
        model  = Testimonial
        fields = [
            "author", "designation", "message", "rating",
            "avatar", "branch", "order", "is_active",
        ]
        widgets = {"message": forms.Textarea(attrs={"rows": 4})}


class ContactMessageForm(CustomWidgetMixin, forms.ModelForm):
    class Meta:
        model  = ContactMessage
        fields = ["full_name", "email", "phone", "subject",
                  "branch", "message"]
        widgets = {
            "message": forms.Textarea(attrs={"rows": 5}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["phone"].required = True
        self.fields["email"].required = False


class HomePageTemplateForm(CustomWidgetMixin, forms.ModelForm):
    class Meta:
        model  = HomePageTemplate
        fields = ["template", "title", "is_active"]

    def clean_is_active(self):
        is_active = self.cleaned_data.get("is_active")
        if is_active:
            qs = HomePageTemplate.objects.filter(is_active=True)
            if self.instance.pk:
                qs = qs.exclude(pk=self.instance.pk)
            qs.update(is_active=False)       # auto-deactivate others
        return is_active


class GenericSettingsForm(CustomWidgetMixin, forms.ModelForm):
    class Meta:
        model = GenericSettings
        fields = [
            'template', 'logo', 'footer_title', 'hotline', 'hotline_msg',
            'meta_title', 'meta_keywords', 'meta_description',
            'modal_open', 'modal_image',
            'about_banner', 'team_banner', 'gallery_banner', 'contact_banner',
        ]
        widgets = {
            'meta_description': forms.Textarea(attrs={'rows': 3}),
        }


class HomeOneBannerForm(CustomWidgetMixin, forms.ModelForm):
    class Meta:
        model = HomeOneBanner
        fields = ['title', 'subtitle', 'image', 'link_url', 'order', 'is_active']


class HomeOneAboutSectionForm(CustomWidgetMixin, forms.ModelForm):
    class Meta:
        model = HomeOneAboutSection
        fields = ['title', 'subtitle', 'our_mission', 'our_vision', 'image']


class AboutCounterForm(CustomWidgetMixin, forms.ModelForm):
    class Meta:
        model = AboutCounter
        fields = ['title', 'count', 'order', 'is_active']


class AboutStoryForm(CustomWidgetMixin, forms.ModelForm):
    class Meta:
        model = AboutStory
        fields = ['title', 'description', 'image', 'is_active']
        widgets = {'description': forms.Textarea(attrs={'rows': 4})}


class AboutValuesForm(CustomWidgetMixin, forms.ModelForm):
    class Meta:
        model = AboutValues
        fields = ['title', 'image', 'description', 'is_active']
        widgets = {'description': forms.Textarea(attrs={'rows': 4})}


class AboutOfferForm(CustomWidgetMixin, forms.ModelForm):
    class Meta:
        model = AboutOffer
        fields = ['title', 'image', 'description', 'is_active']
        widgets = {'description': forms.Textarea(attrs={'rows': 4})}


class TeamMilestoneForm(CustomWidgetMixin, forms.ModelForm):
    class Meta:
        model = TeamMilestone
        fields = ['title', 'subtitle', 'is_active']


class TeamQualifiedForm(CustomWidgetMixin, forms.ModelForm):
    class Meta:
        model = TeamQualified
        fields = ['title', 'subtitle', 'image', 'is_active']


class GalleryCategoryForm(CustomWidgetMixin, forms.ModelForm):
    class Meta:
        model = GalleryCategory
        fields = ['title', 'is_active']


class GalleryImageForm(CustomWidgetMixin, forms.ModelForm):
    class Meta:
        model = GalleryImage
        fields = ['title', 'subtitle', 'category', 'image', 'is_active']


class FAQForm(CustomWidgetMixin, forms.ModelForm):
    class Meta:
        model = FAQ
        fields = ['question', 'answer', 'order', 'is_active']
        widgets = {'answer': forms.Textarea(attrs={'rows': 4})}


class OpeningHourForm(CustomWidgetMixin, forms.ModelForm):
    class Meta:
        model = OpeningHour
        fields = ['day_label', 'time_text', 'note', 'order', 'is_active']


class ClientEnquiryForm(CustomWidgetMixin, forms.ModelForm):
    class Meta:
        model = ClientEnquiry
        fields = [
            'full_name', 'phone', 'email', 'source', 'branch',
            'interested_in', 'message', 'status', 'assigned_to',
            'next_follow_up', 'last_contacted_at', 'notes',
        ]
        widgets = {
            'message': forms.Textarea(attrs={'rows': 3}),
            'notes': forms.Textarea(attrs={'rows': 4}),
            'next_follow_up': forms.DateInput(attrs={'type': 'date'}),
            'last_contacted_at': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
        }