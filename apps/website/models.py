from django.db import models
from django.utils.translation import gettext_lazy as _
from django.contrib.auth import get_user_model

User = get_user_model()


class Page(models.Model):
    """CMS pages for the website."""
    title = models.CharField(_('title'), max_length=200)
    slug = models.SlugField(_('slug'), unique=True)
    content = models.TextField(_('content'))
    meta_title = models.CharField(_('meta title'), max_length=200, blank=True)
    meta_description = models.TextField(_('meta description'), blank=True)
    is_published = models.BooleanField(_('published'), default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'pages'
        verbose_name = _('Page')
        verbose_name_plural = _('Pages')
        ordering = ['-created_at']

    def __str__(self):
        return self.title


class ContactMessage(models.Model):
    """Contact form submissions."""
    name = models.CharField(_('name'), max_length=200)
    email = models.EmailField(_('email'))
    subject = models.CharField(_('subject'), max_length=200)
    message = models.TextField(_('message'))
    is_read = models.BooleanField(_('read'), default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'contact_messages'
        verbose_name = _('Contact Message')
        verbose_name_plural = _('Contact Messages')
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.name} - {self.subject}"


class Department(models.Model):
    """Hospital departments for website."""
    name = models.CharField(_('name'), max_length=200)
    slug = models.SlugField(_('slug'), unique=True)
    description = models.TextField(_('description'))
    icon = models.CharField(_('icon'), max_length=100, blank=True, help_text='Font Awesome icon class')
    image = models.ImageField(_('image'), upload_to='departments/', blank=True, null=True)
    is_active = models.BooleanField(_('active'), default=True)
    order = models.IntegerField(_('order'), default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'website_departments'
        verbose_name = _('Department')
        verbose_name_plural = _('Departments')
        ordering = ['order', 'name']

    def __str__(self):
        return self.name


class Doctor(models.Model):
    """Doctors profile for website."""
    GENDER_CHOICES = [
        ('male', 'Male'),
        ('female', 'Female'),
        ('other', 'Other'),
    ]

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='doctor_profile',
        null=True,
        blank=True
    )
    name = models.CharField(_('name'), max_length=200)
    slug = models.SlugField(_('slug'), unique=True)
    specialization = models.CharField(_('specialization'), max_length=200)
    department = models.ForeignKey(
        Department,
        on_delete=models.SET_NULL,
        related_name='doctors',
        null=True,
        blank=True
    )
    qualification = models.CharField(_('qualification'), max_length=200)
    experience_years = models.IntegerField(_('experience years'), default=0)
    gender = models.CharField(_('gender'), max_length=10, choices=GENDER_CHOICES, blank=True)
    image = models.ImageField(_('image'), upload_to='doctors/', blank=True, null=True)
    about = models.TextField(_('about'), blank=True)
    consultation_fee = models.DecimalField(_('consultation fee'), max_digits=10, decimal_places=2, default=0)
    available_days = models.CharField(_('available days'), max_length=200, blank=True)
    available_time = models.CharField(_('available time'), max_length=100, blank=True)
    rating = models.DecimalField(_('rating'), max_digits=3, decimal_places=2, default=0.0)
    total_reviews = models.IntegerField(_('total reviews'), default=0)
    is_featured = models.BooleanField(_('featured'), default=False)
    is_active = models.BooleanField(_('active'), default=True)
    linkedin_url = models.URLField(_('LinkedIn URL'), blank=True)
    twitter_url = models.URLField(_('Twitter URL'), blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'website_doctors'
        verbose_name = _('Doctor')
        verbose_name_plural = _('Doctors')
        ordering = ['-is_featured', 'name']

    def __str__(self):
        return f"Dr. {self.name}"


class Service(models.Model):
    """Hospital services for website."""
    name = models.CharField(_('name'), max_length=200)
    slug = models.SlugField(_('slug'), unique=True)
    description = models.TextField(_('description'))
    icon = models.CharField(_('icon'), max_length=100, blank=True, help_text='Font Awesome icon class')
    image = models.ImageField(_('image'), upload_to='services/', blank=True, null=True)
    department = models.ForeignKey(
        Department,
        on_delete=models.SET_NULL,
        related_name='services',
        null=True,
        blank=True
    )
    price = models.DecimalField(_('price'), max_digits=10, decimal_places=2, default=0)
    is_featured = models.BooleanField(_('featured'), default=False)
    is_active = models.BooleanField(_('active'), default=True)
    order = models.IntegerField(_('order'), default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'services'
        verbose_name = _('Service')
        verbose_name_plural = _('Services')
        ordering = ['order', 'name']

    def __str__(self):
        return self.name


class BlogPost(models.Model):
    """Blog posts for website."""
    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('published', 'Published'),
        ('archived', 'Archived'),
    ]

    title = models.CharField(_('title'), max_length=200)
    slug = models.SlugField(_('slug'), unique=True)
    excerpt = models.TextField(_('excerpt'), max_length=500, blank=True)
    content = models.TextField(_('content'))
    featured_image = models.ImageField(_('featured image'), upload_to='blog/', blank=True, null=True)
    author = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        related_name='blog_posts',
        null=True,
        blank=True
    )
    category = models.CharField(_('category'), max_length=100, blank=True)
    status = models.CharField(_('status'), max_length=20, choices=STATUS_CHOICES, default='draft')
    is_featured = models.BooleanField(_('featured'), default=False)
    meta_title = models.CharField(_('meta title'), max_length=200, blank=True)
    meta_description = models.TextField(_('meta description'), blank=True)
    views = models.IntegerField(_('views'), default=0)
    published_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'blog_posts'
        verbose_name = _('Blog Post')
        verbose_name_plural = _('Blog Posts')
        ordering = ['-published_at', '-created_at']

    def __str__(self):
        return self.title


class Testimonial(models.Model):
    """Patient testimonials for website."""
    patient_name = models.CharField(_('patient name'), max_length=200)
    patient_image = models.ImageField(_('patient image'), upload_to='testimonials/', blank=True, null=True)
    role = models.CharField(_('role'), max_length=200, blank=True)
    content = models.TextField(_('content'))
    rating = models.IntegerField(_('rating'), default=5)
    is_featured = models.BooleanField(_('featured'), default=False)
    is_active = models.BooleanField(_('active'), default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'testimonials'
        verbose_name = _('Testimonial')
        verbose_name_plural = _('Testimonials')
        ordering = ['-is_featured', '-created_at']

    def __str__(self):
        return f"{self.patient_name} - {self.rating} stars"


class FAQ(models.Model):
    """Frequently asked questions."""
    question = models.CharField(_('question'), max_length=500)
    answer = models.TextField(_('answer'))
    category = models.CharField(_('category'), max_length=100, blank=True)
    order = models.IntegerField(_('order'), default=0)
    is_active = models.BooleanField(_('active'), default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'faqs'
        verbose_name = _('FAQ')
        verbose_name_plural = _('FAQs')
        ordering = ['order', 'question']

    def __str__(self):
        return self.question


class SiteSettings(models.Model):
    """Global site settings."""
    site_name = models.CharField(_('site name'), max_length=200, default='MedCare Hospital')
    site_tagline = models.CharField(_('site tagline'), max_length=500, blank=True)
    logo = models.ImageField(_('logo'), upload_to='site/', blank=True, null=True)
    favicon = models.ImageField(_('favicon'), upload_to='site/', blank=True, null=True)
    
    # Contact Information
    address = models.TextField(_('address'), blank=True)
    phone = models.CharField(_('phone'), max_length=50, blank=True)
    email = models.EmailField(_('email'), blank=True)
    emergency_phone = models.CharField(_('emergency phone'), max_length=50, blank=True)
    
    # Social Media
    facebook_url = models.URLField(_('Facebook URL'), blank=True)
    twitter_url = models.URLField(_('Twitter URL'), blank=True)
    instagram_url = models.URLField(_('Instagram URL'), blank=True)
    linkedin_url = models.URLField(_('LinkedIn URL'), blank=True)
    youtube_url = models.URLField(_('YouTube URL'), blank=True)
    
    # SEO
    meta_keywords = models.TextField(_('meta keywords'), blank=True)
    meta_description = models.TextField(_('meta description'), blank=True)
    
    # Working Hours
    working_hours = models.TextField(_('working hours'), blank=True)
    
    # Google Maps
    google_maps_embed = models.TextField(_('Google Maps embed code'), blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'site_settings'
        verbose_name = _('Site Settings')
        verbose_name_plural = _('Site Settings')

    def __str__(self):
        return self.site_name
