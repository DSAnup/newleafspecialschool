# newleaf/models.py
from django.db import models
from django.contrib.auth.models import User
from django.utils.text import slugify
from django.urls import reverse
from django.core.validators import FileExtensionValidator
from imagekit.models import ProcessedImageField # type: ignore
from imagekit.processors import ResizeToFill, ResizeToFit # type: ignore


# ──────────────────────────────────────────────
#  Branch (2 campuses)
# ──────────────────────────────────────────────
class Branch(models.Model):
    name          = models.CharField(max_length=120)
    slug          = models.SlugField(unique=True, blank=True)
    address       = models.TextField()
    phone         = models.CharField(max_length=40)
    email         = models.EmailField(blank=True)
    map_embed     = models.TextField(
                        blank=True,
                        help_text="Google Maps iframe src URL")
    image         = models.ImageField(upload_to="newleaf/branches/", blank=True)
    opening_hours = models.CharField(max_length=120, blank=True)
    is_main       = models.BooleanField(default=False)
    fb_link       = models.URLField(blank=True)
    order         = models.PositiveIntegerField(default=0)
    is_active     = models.BooleanField(default=True)
    created_by    = models.ForeignKey(User, on_delete=models.SET_NULL,
                                      null=True, blank=True,
                                      related_name="nl_branch_created")
    updated_by    = models.ForeignKey(User, on_delete=models.SET_NULL,
                                      null=True, blank=True,
                                      related_name="nl_branch_updated")
    created_at    = models.DateTimeField(auto_now_add=True)
    updated_at    = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["order", "name"]

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name

class GenericSettings(models.Model):
    class TemplateChoice(models.TextChoices):
        ONE = 'One', 'Home One (Default)'
        TWO = 'Two', 'Home Two'
        THREE = 'Three', 'Home Three'
        FOUR = 'Four', 'Home Four'

    template = models.CharField(
        max_length=10,
        choices=TemplateChoice.choices,
        default=TemplateChoice.ONE
    )
    logo = ProcessedImageField(upload_to='newleaf/settings/',
                                validators=[FileExtensionValidator(allowed_extensions=['jpg', 'jpeg', 'png'])],
                                processors=[ResizeToFill(406, 414)],
                                options={'quality': 70},  blank=True, null=True)
    hotline = models.CharField(max_length=40, blank=True)
    hotline_msg = models.CharField(max_length=80, blank=True)
    footer_title = models.CharField(max_length=200, blank=True)

    @property
    def whatsapp_number(self):
        digits = "".join(ch for ch in (self.hotline or "") if ch.isdigit())
        if not digits:
            return "8801840140920"
        if digits.startswith("0"):
            digits = "88" + digits
        return digits

    @property
    def whatsapp_link(self):
        from urllib.parse import quote
        msg = (self.hotline_msg or "Hello, I would like to know more about New Leaf Special School.").strip()
        return f"https://wa.me/{self.whatsapp_number}?text={quote(msg)}"
    meta_title = models.CharField(max_length=200, blank=True, help_text="Default SEO title for home page")
    meta_keywords = models.CharField(max_length=300, blank=True, help_text="Comma-separated SEO keywords")
    meta_description = models.TextField(blank=True, help_text="Default SEO meta description")
    modal_open = models.BooleanField(default=False)
    modal_image = ProcessedImageField(upload_to='newleaf/settings/',
                                validators=[FileExtensionValidator(allowed_extensions=['jpg', 'jpeg', 'png'])],
                                processors=[ResizeToFit(1200, 1200, upscale=False)],
                                options={'quality': 80},  blank=True, null=True)
    about_banner = ProcessedImageField(upload_to='newleaf/settings/',
                                validators=[FileExtensionValidator(allowed_extensions=['jpg', 'jpeg', 'png'])],
                                processors=[ResizeToFill(1920, 400)],
                                options={'quality': 70},  blank=True, null=True)
    team_banner = ProcessedImageField(upload_to='newleaf/settings/',
                                validators=[FileExtensionValidator(allowed_extensions=['jpg', 'jpeg', 'png'])],
                                processors=[ResizeToFill(1920, 400)],
                                options={'quality': 70},  blank=True, null=True)
    gallery_banner = ProcessedImageField(upload_to='newleaf/settings/',
                                validators=[FileExtensionValidator(allowed_extensions=['jpg', 'jpeg', 'png'])],
                                processors=[ResizeToFill(1920, 400)],
                                options={'quality': 70},  blank=True, null=True)
    contact_banner = ProcessedImageField(upload_to='newleaf/settings/',
                                validators=[FileExtensionValidator(allowed_extensions=['jpg', 'jpeg', 'png'])],
                                processors=[ResizeToFill(1920, 400)],
                                options={'quality': 70},  blank=True, null=True)


class HomeOneBanner(models.Model):
    title       = models.CharField(max_length=120)
    subtitle    = models.CharField(max_length=200, blank=True)
    image       = ProcessedImageField(upload_to='newleaf/banners/',
                                               validators=[FileExtensionValidator(allowed_extensions=['jpg', 'jpeg', 'png'])], 
                                               processors=[ResizeToFill(1344, 1600)],
                                               options={'quality': 70},  blank=True, null=True)
    link_url    = models.URLField(blank=True)
    order       = models.PositiveIntegerField(default=0)
    is_active   = models.BooleanField(default=True)

    class Meta:
        ordering = ["order", "id"]

    def __str__(self):
        return self.title

class HomeOneAboutSection(models.Model):
    title       = models.CharField(max_length=120)
    subtitle    = models.CharField(max_length=200, blank=True)
    our_mission = models.CharField(max_length=200, blank=True)
    our_vision  = models.CharField(max_length=200, blank=True)
    image = ProcessedImageField(upload_to='newleaf/about_section/',
                                               validators=[FileExtensionValidator(allowed_extensions=['jpg', 'jpeg', 'png'])], 
                                               processors=[ResizeToFill(1260, 1271)],
                                               options={'quality': 70},  blank=True, null=True)

    def __str__(self):
        return self.title
# ──────────────────────────────────────────────
#  Program / Stage (Early Intervention / Speech / Pre-Academic / Life Skills)
# ──────────────────────────────────────────────
class ProgramStage(models.Model):
    VARIANT_CHOICES = [
        ("",      "Default"),
        ("two",   "Style 2"),
        ("three", "Style 3"),
        ("four",  "Style 4"),
    ]
    title       = models.CharField(max_length=120)         # "Early Intervention"
    age_range   = models.CharField(max_length=60)          # "( Ages 2 - 4 )"
    description = models.TextField()
    icon        = models.CharField(max_length=200, blank=True,
                                   help_text="Static path e.g. newleaf/assets/images/icon/03.svg")
    variant     = models.CharField(max_length=10, choices=VARIANT_CHOICES,
                                   blank=True, default="")
    order       = models.PositiveIntegerField(default=0)
    is_active   = models.BooleanField(default=True)

    class Meta:
        ordering = ["order", "id"]

    def __str__(self):
        return self.title


# ──────────────────────────────────────────────
#  Therapy / Service Category (Speech, OT, Behaviour…)
# ──────────────────────────────────────────────
class TherapyService(models.Model):
    VARIANT_CHOICES = [
        ("",      "Default"),
        ("two",   "Style 2"),
        ("three", "Style 3"),
    ]
    title       = models.CharField(max_length=120)
    slug        = models.SlugField(unique=True, blank=True)
    description = models.TextField()
    image       = ProcessedImageField(upload_to='newleaf/services/',
                                        validators=[FileExtensionValidator(allowed_extensions=['jpg', 'jpeg', 'png'])],
                                        processors=[ResizeToFill(810, 636)],
                                        options={'quality': 70},  blank=True, null=True)
    feature_1   = models.CharField(max_length=80, blank=True)   # "Articulation"
    feature_2   = models.CharField(max_length=80, blank=True)   # "AAC Support"
    variant     = models.CharField(max_length=10, choices=VARIANT_CHOICES,
                                   blank=True, default="")
    order       = models.PositiveIntegerField(default=0)
    is_active   = models.BooleanField(default=True)

    class Meta:
        ordering = ["order", "id"]

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title


# ──────────────────────────────────────────────
#  Focus Area (Speech / Social / Sensory / Life Skills / Academics)
# ──────────────────────────────────────────────
class FocusArea(models.Model):
    VARIANT_CHOICES = [
        ("",      "Default"),
        ("two",   "Style 2"),
        ("three", "Style 3"),
        ("four",  "Style 4"),
        ("five",  "Style 5"),
    ]
    title   = models.CharField(max_length=80)
    icon    = models.CharField(max_length=200, blank=True)
    variant = models.CharField(max_length=10, choices=VARIANT_CHOICES,
                               blank=True, default="")
    order   = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["order", "id"]

    def __str__(self):
        return self.title


# ──────────────────────────────────────────────
#  Teacher / Specialist
# ──────────────────────────────────────────────
class Specialist(models.Model):
    name        = models.CharField(max_length=120)
    slug        = models.SlugField(unique=True, blank=True)
    designation = models.CharField(max_length=120)      # "Lead Speech-Language Therapist"
    photo       = ProcessedImageField(upload_to='newleaf/specialists/',
                                        validators=[FileExtensionValidator(allowed_extensions=['jpg', 'jpeg', 'png'])],
                                        processors=[ResizeToFill(810, 820)],
                                        options={'quality': 70},  blank=True, null=True)
    bio         = models.TextField(blank=True)
    branch      = models.ForeignKey(Branch, on_delete=models.SET_NULL,
                                    null=True, blank=True,
                                    related_name="specialists")
    facebook    = models.URLField(blank=True)
    instagram   = models.URLField(blank=True)
    twitter     = models.URLField(blank=True)
    linkedin    = models.URLField(blank=True)
    order       = models.PositiveIntegerField(default=0)
    is_active   = models.BooleanField(default=True)

    class Meta:
        ordering = ["order", "name"]

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


# ──────────────────────────────────────────────
#  Session (Popular Therapy Sessions card)
# ──────────────────────────────────────────────
class Session(models.Model):
    VARIANT_CHOICES = [
        ("bg-one",   "Style 1"),
        ("bg-two",   "Style 2"),
        ("bg-three", "Style 3"),
        ("bg-four",  "Style 4"),
    ]
    title        = models.CharField(max_length=200)
    slug         = models.SlugField(unique=True, blank=True)
    image        = ProcessedImageField(upload_to='newleaf/sessions/',
                                        validators=[FileExtensionValidator(allowed_extensions=['jpg', 'jpeg', 'png'])],
                                        processors=[ResizeToFill(592, 400)],
                                        options={'quality': 70},  blank=True, null=True)
    age_range    = models.CharField(max_length=40)          # "Ages 3-8"
    duration     = models.CharField(max_length=40)          # "45 Min"
    price        = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    rating       = models.DecimalField(max_digits=3, decimal_places=1, default=5.0)
    review_count = models.PositiveIntegerField(default=0)
    specialist   = models.ForeignKey(Specialist, on_delete=models.SET_NULL,
                                     null=True, blank=True,
                                     related_name="sessions")
    variant      = models.CharField(max_length=10, choices=VARIANT_CHOICES,
                                    default="bg-one")
    branch       = models.ForeignKey(Branch, on_delete=models.SET_NULL,
                                     null=True, blank=True,
                                     related_name="sessions")
    order        = models.PositiveIntegerField(default=0)
    is_featured  = models.BooleanField(default=True)
    is_active    = models.BooleanField(default=True)

    class Meta:
        ordering = ["order", "id"]

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)[:50]
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title


# ──────────────────────────────────────────────
#  Event
# ──────────────────────────────────────────────
class Event(models.Model):
    VARIANT_CHOICES = [
        ("bg-one",   "Style 1"),
        ("bg-two",   "Style 2"),
        ("bg-three", "Style 3"),
        ("bg-four",  "Style 4"),
    ]
    title       = models.CharField(max_length=200)
    slug        = models.SlugField(unique=True, blank=True)
    start_date  = models.DateField()
    time_text   = models.CharField(max_length=80)   # "10:00 Am - 2:00 Pm"
    location    = models.CharField(max_length=250)
    description = models.TextField(blank=True)
    image       = ProcessedImageField(upload_to='newleaf/events/',
                                       validators=[FileExtensionValidator(allowed_extensions=['jpg', 'jpeg', 'png'])],
                                       processors=[ResizeToFill(810, 636)],
                                       options={'quality': 70},  blank=True, null=True)
    branch      = models.ForeignKey(Branch, on_delete=models.SET_NULL,
                                    null=True, blank=True,
                                    related_name="events")
    variant     = models.CharField(max_length=10, choices=VARIANT_CHOICES,
                                   default="bg-one")
    order       = models.PositiveIntegerField(default=0)
    is_active   = models.BooleanField(default=True)

    class Meta:
        ordering = ["start_date", "order"]

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)[:50]
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title


# ──────────────────────────────────────────────
#  Testimonial
# ──────────────────────────────────────────────
class Testimonial(models.Model):
    author      = models.CharField(max_length=120)
    designation = models.CharField(max_length=160)
    message     = models.TextField()
    rating      = models.PositiveSmallIntegerField(default=5)
    avatar      = ProcessedImageField(upload_to='newleaf/testimonials/',
                                       validators=[FileExtensionValidator(allowed_extensions=['jpg', 'jpeg', 'png'])],
                                       processors=[ResizeToFill(810, 636)],
                                       options={'quality': 70},  blank=True, null=True)
    branch      = models.ForeignKey(Branch, on_delete=models.SET_NULL,
                                    null=True, blank=True,
                                    related_name="testimonials")
    order       = models.PositiveIntegerField(default=0)
    is_active   = models.BooleanField(default=True)

    class Meta:
        ordering = ["order", "id"]

    def __str__(self):
        return self.author

class AboutCounter(models.Model):
    title       = models.CharField(max_length=120)
    count       = models.PositiveIntegerField(default=0)
    order       = models.PositiveIntegerField(default=0)
    is_active   = models.BooleanField(default=True)

    class Meta:
        ordering = ["order", "id"]

    def __str__(self):
        return self.title

class AboutStory(models.Model):
    title       = models.CharField(max_length=120)
    description = models.TextField()
    image = ProcessedImageField(upload_to='newleaf/about_story/',
                                               validators=[FileExtensionValidator(allowed_extensions=['jpg', 'jpeg', 'png'])], 
                                               processors=[ResizeToFill(810, 636)],
                                               options={'quality': 70},  blank=True, null=True)
    is_active   = models.BooleanField(default=True)

    def __str__(self):
        return self.title

class AboutValues(models.Model):
    title       = models.CharField(max_length=120)
    image = ProcessedImageField(upload_to='newleaf/about_values/',
                                validators=[FileExtensionValidator(allowed_extensions=['jpg', 'jpeg', 'png'])],
                                processors=[ResizeToFill(60, 60)],
                                options={'quality': 70},  blank=True, null=True)
    description = models.TextField()
    is_active   = models.BooleanField(default=True)

    def __str__(self):
        return self.title

class AboutOffer(models.Model):
    title       = models.CharField(max_length=120)
    image = ProcessedImageField(upload_to='newleaf/about_offer/',
                                               validators=[FileExtensionValidator(allowed_extensions=['jpg', 'jpeg', 'png'])], 
                                               processors=[ResizeToFill(94, 96)],
                                               options={'quality': 70},  blank=True, null=True)
    description = models.TextField()
    is_active   = models.BooleanField(default=True)

    def __str__(self):
        return self.title
    
class TeamMilestone(models.Model):
    title       = models.CharField(max_length=120)
    subtitle    = models.CharField(max_length=200, blank=True)
    is_active   = models.BooleanField(default=True)

    def __str__(self):
        return self.title

class TeamQualified(models.Model):
    title       = models.CharField(max_length=120)
    subtitle    = models.CharField(max_length=200, blank=True)
    image = ProcessedImageField(upload_to='newleaf/team_qualified/',
                                validators=[FileExtensionValidator(allowed_extensions=['jpg', 'jpeg', 'png'])],
                                processors=[ResizeToFill(60, 60)],
                                options={'quality': 70},  blank=True, null=True)
    is_active   = models.BooleanField(default=True)

    def __str__(self):
        return self.title


class GalleryCategory(models.Model):
    title       = models.CharField(max_length=120)
    is_active   = models.BooleanField(default=True)

    def __str__(self):
        return self.title

class GalleryImage(models.Model):
    title       = models.CharField(max_length=120)
    subtitle    = models.CharField(max_length=200, blank=True)
    category    = models.ForeignKey(GalleryCategory, on_delete=models.SET_NULL,
                                    null=True, blank=True,
                                    related_name="images")
    image = ProcessedImageField(upload_to='newleaf/gallery/',
                                validators=[FileExtensionValidator(allowed_extensions=['jpg', 'jpeg', 'png'])],
                                processors=[ResizeToFill(810, 636)],
                                options={'quality': 70},  blank=True, null=True)
    is_active   = models.BooleanField(default=True)

    def __str__(self):
        return self.title

class FAQ(models.Model):
    question    = models.CharField(max_length=200)
    answer      = models.TextField()
    order       = models.PositiveIntegerField(default=0)
    is_active   = models.BooleanField(default=True)

    class Meta:
        ordering = ["order", "id"]

    def __str__(self):
        return self.question


# ──────────────────────────────────────────────
#  Contact Submission (from contact page form)
# ──────────────────────────────────────────────
class ContactMessage(models.Model):
    full_name  = models.CharField(max_length=150)
    email      = models.EmailField(blank=True)
    phone      = models.CharField(max_length=40)
    subject    = models.CharField(max_length=150, blank=True)
    branch     = models.ForeignKey(Branch, on_delete=models.SET_NULL,
                                   null=True, blank=True,
                                   related_name="messages")
    message    = models.TextField()
    is_read    = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.full_name} <{self.email}>"


class ClientEnquiry(models.Model):
    class Source(models.TextChoices):
        FACEBOOK = 'facebook', 'Facebook'
        WHATSAPP = 'whatsapp', 'WhatsApp'
        PHONE = 'phone', 'Phone Call'
        WEBSITE = 'website', 'Website'
        REFERRAL = 'referral', 'Referral'
        WALK_IN = 'walk_in', 'Walk-in'
        OTHER = 'other', 'Other'

    class Status(models.TextChoices):
        NEW = 'new', 'New'
        CONTACTED = 'contacted', 'Contacted'
        FOLLOW_UP = 'follow_up', 'Follow Up'
        CONVERTED = 'converted', 'Converted'
        CLOSED = 'closed', 'Closed'

    full_name = models.CharField(max_length=150)
    phone = models.CharField(max_length=40)
    email = models.EmailField(blank=True)
    source = models.CharField(max_length=20, choices=Source.choices, default=Source.PHONE)
    branch = models.ForeignKey(Branch, on_delete=models.SET_NULL,
                               null=True, blank=True, related_name='enquiries')
    interested_in = models.CharField(max_length=200, blank=True, help_text="Service/program interested in")
    message = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.NEW)
    next_follow_up = models.DateField(null=True, blank=True)
    last_contacted_at = models.DateTimeField(null=True, blank=True)
    assigned_to = models.ForeignKey(User, on_delete=models.SET_NULL,
                                    null=True, blank=True, related_name='assigned_enquiries')
    notes = models.TextField(blank=True, help_text="Call center notes / follow-up details")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.full_name} ({self.phone})"


class OpeningHour(models.Model):
    day_label = models.CharField(max_length=60, help_text="e.g. Sun - Thu / Saturday / Friday")
    time_text = models.CharField(max_length=120, help_text="e.g. 8:00 AM - 4:00 PM / Closed")
    note = models.CharField(max_length=120, blank=True)
    order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["order", "id"]

    def __str__(self):
        return f"{self.day_label}: {self.time_text}"


class ClientEnquiryFollowUp(models.Model):
    enquiry = models.ForeignKey(ClientEnquiry, on_delete=models.CASCADE, related_name='followups')
    status = models.CharField(max_length=20, choices=ClientEnquiry.Status.choices, default=ClientEnquiry.Status.CONTACTED)
    note = models.TextField(blank=True)
    next_follow_up = models.DateField(null=True, blank=True)
    contacted_at = models.DateTimeField(null=True, blank=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='enquiry_followups')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Follow up: {self.enquiry.full_name} ({self.status})"


# ──────────────────────────────────────────────
#  Site Page (for the "which home template" system)
# ──────────────────────────────────────────────
class HomePageTemplate(models.Model):
    """
    Owner selects which home variant is served at `/`.
    Only one row should have is_active=True.
    """
    TEMPLATE_CHOICES = [
        ("newleaf/pages/home_one.html",   "Home 01 (Default)"),
        ("newleaf/pages/home_two.html",   "Home 02"),
        ("newleaf/pages/home_three.html", "Home 03"),
        ("newleaf/pages/home_four.html",  "Home 04"),
    ]
    template = models.CharField(max_length=80, choices=TEMPLATE_CHOICES,
                                unique=True)
    title    = models.CharField(max_length=80)
    is_active = models.BooleanField(default=False)

    class Meta:
        ordering = ["id"]

    def __str__(self):
        return self.get_template_display()