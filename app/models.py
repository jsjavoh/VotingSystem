from django.contrib.auth.models import AbstractUser
from django.db import models

# Foydalanilmagan importni olib tashladim (choice ishlatilmagan)
STATUS_CHOICES = [
    (1, 'Faol'),
    (0, 'Nofaol'),  # "No faol" o'rniga "Nofaol" – izchillik uchun
]

USER_TYPES = (
    (1, 'Tizim administratori'),
    (2, 'Tashkilot administratori'),
    (3, 'Tashkilot rahbari'),
)

QUESTION_TYPE_CHOICES = [
    (1, 'Bitta javob tanlanadigan savol'),
    (2, 'Bir nechta javob tanlanadigan savol'),
    (3, 'Javob qoldiriladigan savol'),
]

FILLING_IS_REQUIRED_CHOICES = [
    (1, 'Majburiy'),
    (0, 'Majburiy emas'),
]

SUCCESS_CHOICES = [  # AccessLogs uchun alohida choices
    (1, 'Muvaffaqiyatli'),
    (0, 'Muvaffaqiyatsiz'),
]

TEMPORARY_CHOICES = [  # BlackList uchun
    (1, 'Vaqtinchalik'),
    (0, 'Doimiy'),
]


class Regions(models.Model):
    # Viloyatlar:
    name = models.CharField(max_length=250, verbose_name='Viloyat nomi (lotin alifbosida)')
    status = models.IntegerField(choices=STATUS_CHOICES, default=1, verbose_name='Holati')
    inserted_time = models.DateTimeField(auto_now_add=True, verbose_name="Qo'shilgan vaqti")
    inserted_user = models.ForeignKey('Users', on_delete=models.SET_NULL, null=True, blank=True, verbose_name='Foydalanuvchi ID raqami')

    class Meta:
        db_table = 'regions'
        verbose_name = 'Viloyat'
        verbose_name_plural = 'Viloyatlar'


    def __str__(self):
        return self.name or 'Noma\'lum viloyat'


class Districts(models.Model):
    # Tuman yoki shahar:
    name = models.CharField(max_length=250, verbose_name='Tuman nomi (lotin alifbosida)')
    region = models.ForeignKey(Regions, on_delete=models.CASCADE, verbose_name='Viloyat ID raqami')  # snake_case
    status = models.IntegerField(choices=STATUS_CHOICES, default=1, verbose_name='Holati')
    inserted_time = models.DateTimeField(auto_now_add=True, verbose_name="Qo'shilgan vaqti")
    inserted_user = models.ForeignKey('Users', on_delete=models.SET_NULL, null=True, blank=True, verbose_name='Foydalanuvchi ID raqami')

    class Meta:
        db_table = 'districts'
        verbose_name = 'Tuman'
        verbose_name_plural = 'Tumanlar'

    def __str__(self):
        return f"{self.name} ({self.region.name})"


class AccessLogs(models.Model):
    # Foydalanuvchilarning saytga kirish ma'lumotlari: IPAddressField ni GenericIPAddressField ga o'zgartirdim (Django 5+ da deprecated)
    # unique=True ni olib tashladim, chunki bir username ko'p marta kirishi mumkin
    username = models.CharField(max_length=250)
    remote_address = models.GenericIPAddressField(verbose_name='IP manzili')  # IPAddressField o'rniga
    user_agent = models.CharField(max_length=250, verbose_name='Brauzer ma\'lumotlari')
    success = models.IntegerField(choices=SUCCESS_CHOICES, default=0, verbose_name='Muvaffaqiyat holati')
    access_time = models.DateTimeField(auto_now_add=True, verbose_name="Kirish vaqti")

    class Meta:
        db_table = 'access_logs'
        verbose_name = 'Kirish jurnali'
        verbose_name_plural = 'Kirish jurnallari'

    def __str__(self):
        return f"{self.username} - {self.get_success_display()} kirish"


class BlackList(models.Model):
    # Bloklangan IP manzillar: IPAddressField ni GenericIPAddressField ga, commit → comment
    host_ip_address = models.GenericIPAddressField(verbose_name='Bloklangan IP manzil', unique=True)
    temporary = models.IntegerField(choices=TEMPORARY_CHOICES, default=0, verbose_name='Bloklash turi')
    comment = models.TextField(blank=True, verbose_name='Izoh')  # commit → comment (standart nom)
    inserted_time = models.DateTimeField(auto_now_add=True, verbose_name="Qo'shilgan vaqti")

    class Meta:
        db_table = 'blacklist'
        verbose_name = 'Bloklangan IP'
        verbose_name_plural = 'Bloklangan IP manzillar'

    def __str__(self):
        return f"{self.host_ip_address} - {self.get_temporary_display()} blok"


class Organizations(models.Model):

    name = models.CharField(max_length=250, verbose_name='Tashkilot nomi (lotin alifbosida)')
    url_in_system = models.URLField(max_length=250, verbose_name='Tizimdagi URL')
    region = models.ForeignKey(Regions, on_delete=models.CASCADE, verbose_name='Viloyat ID raqami')
    district = models.ForeignKey(Districts, on_delete=models.CASCADE, verbose_name='Tuman ID raqami')
    status = models.IntegerField(choices=STATUS_CHOICES, default=1, verbose_name='Holati')
    inserted_time = models.DateTimeField(auto_now_add=True, verbose_name="Qo'shilgan vaqti")
    inserted_user = models.ForeignKey('Users', on_delete=models.SET_NULL, null=True, blank=True, verbose_name='Foydalanuvchi ID raqami')  # String va null=True

    class Meta:
        db_table = 'organizations'
        verbose_name = 'Tashkilot'
        verbose_name_plural = 'Tashkilotlar'

    def __str__(self):
        return self.name or 'Noma\'lum tashkilot'


class Users(AbstractUser):
    fullname = models.CharField(max_length=100, verbose_name='F.I.Sh')
    email = models.EmailField(max_length=100, blank=True, null=True, verbose_name='Email')
    user_type = models.PositiveSmallIntegerField(choices=USER_TYPES, default=3, verbose_name='Foydalanuvchi turi')
    organization = models.ForeignKey(
        'Organizations',
        on_delete=models.CASCADE,
        verbose_name='Tashkilot ID raqami',
        null=True,  # O'zgartirish: Tizim admini uchun bo'sh bo'lishi mumkin
        blank=True,
        related_name='users'  # Qo'shimcha: reverse relation uchun
    )
    status = models.IntegerField(choices=STATUS_CHOICES, default=1, verbose_name='Holati')
    inserted_time = models.DateTimeField(auto_now_add=True, verbose_name="Qo'shilgan vaqti")
    inserted_user = models.ForeignKey('self', on_delete=models.SET_NULL, null=True, blank=True, verbose_name='Foydalanuvchi ID raqami')

    class Meta:
        db_table = 'users'
        verbose_name = 'Foydalanuvchi'
        verbose_name_plural = 'Foydalanuvchilar'

    def __str__(self):
        return f"{self.username} ({self.get_user_type_display()})"

    # Qo'shimcha: create_superuser ni override qilish (ixtiyoriy, lekin yaxshi)
    def save(self, *args, **kwargs):
        # Agar tizim admini bo'lsa va organization bo'sh bo'lsa, OK
        if self.user_type == 1 and not self.organization:
            self.organization = None
        super().save(*args, **kwargs)

class Departments(models.Model):

    name = models.CharField(max_length=250, verbose_name='Bo\'lim nomi (lotin alifbosida)')
    organization = models.ForeignKey(
        Organizations,
        on_delete=models.CASCADE,
        related_name='departments',
        verbose_name='Tashkilot ID raqami')
    status = models.IntegerField(choices=STATUS_CHOICES, default=1, verbose_name='Holati')
    inserted_time = models.DateTimeField(auto_now_add=True, verbose_name="Qo'shilgan vaqti")
    inserted_user = models.ForeignKey('Users', on_delete=models.SET_NULL, null=True, blank=True, verbose_name='Foydalanuvchi ID raqami')

    class Meta:
        db_table = 'departments'
        verbose_name = 'Bo\'lim'
        verbose_name_plural = 'Bo\'limlar'

    def __str__(self):
        return self.name or 'Noma\'lum bo\'lim'


class Persons(models.Model):

    fullname = models.CharField(max_length=250, verbose_name='Xodim F.I.Sh (lotin alifbosida)')
    departmentID = models.ForeignKey("Departments", on_delete=models.CASCADE)
    position = models.CharField(max_length=100, verbose_name='Lavozimi')
    status = models.IntegerField(choices=STATUS_CHOICES, default=1, verbose_name='Holati')
    inserted_time = models.DateTimeField(auto_now_add=True, verbose_name="Qo'shilgan vaqti")
    inserted_user = models.ForeignKey('Users', on_delete=models.SET_NULL, null=True, blank=True, verbose_name='Foydalanuvchi ID raqami')

    class Meta:
        db_table = 'persons'
        verbose_name = 'Xodim'
        verbose_name_plural = 'Xodimlar'

    def __str__(self):
        return self.fullname or 'Noma\'lum xodim'


class Question(models.Model):

    question_text = models.CharField(max_length=250, verbose_name='Savol matni (lotin alifbosida)')
    question_type = models.IntegerField(choices=QUESTION_TYPE_CHOICES, default=1, verbose_name='Savol turi')
    status = models.IntegerField(choices=STATUS_CHOICES, default=1, verbose_name='Holati')
    inserted_time = models.DateTimeField(auto_now_add=True, verbose_name="Qo'shilgan vaqti")
    inserted_user = models.ForeignKey('Users', on_delete=models.SET_NULL, null=True, blank=True, verbose_name='Foydalanuvchi ID raqami')

    class Meta:
        db_table = 'questions'
        verbose_name = 'Savol'
        verbose_name_plural = 'Savollar'

    def __str__(self):
        return self.question_text or 'Noma\'lum savol'


class Answer(models.Model):
    answer_text = models.CharField(
        max_length=250,
        verbose_name='Javob matni (lotin alifbosida)',
        blank=True, null=True
    )
    question = models.ForeignKey(
        'Question',
        on_delete=models.CASCADE,
        verbose_name='Savol ID raqami'
    )
    text_response = models.TextField(  # 🟢 foydalanuvchi kiritgan matn
        blank=True,
        null=True,
        verbose_name="Foydalanuvchi javobi (matnli)"
    )
    sort_order = models.IntegerField(default=0, verbose_name='Saralash tartibi')
    status = models.IntegerField(choices=STATUS_CHOICES, default=1, verbose_name='Holati')
    inserted_time = models.DateTimeField(auto_now_add=True, verbose_name="Qo'shilgan vaqti")
    inserted_user = models.ForeignKey(
        Users,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name='Foydalanuvchi ID raqami'
    )

    class Meta:
        db_table = 'answers'
        verbose_name = 'Javob'
        verbose_name_plural = 'Javoblar'

    def __str__(self):
        return f"{self.answer_text or self.text_response} ({self.question.question_text})"


class Survey(models.Model):

    survey_name = models.CharField(max_length=500, verbose_name='So\'rovnoma sarlavhasi (lotin alifbosida)')
    description = models.CharField(max_length=500, verbose_name='Tavsif (lotin alifbosida)')
    organization = models.ForeignKey(Organizations, on_delete=models.CASCADE, verbose_name='Tashkilot ID raqami')
    status = models.IntegerField(choices=STATUS_CHOICES, default=1, verbose_name='Holati')
    inserted_time = models.DateTimeField(auto_now_add=True, verbose_name="Qo'shilgan vaqti")
    inserted_user = models.ForeignKey('Users', on_delete=models.SET_NULL, null=True, blank=True, verbose_name='Foydalanuvchi ID raqami')

    class Meta:
        db_table = 'surveys'
        verbose_name = 'So\'rovnoma'
        verbose_name_plural = 'So\'rovnomalar'

    def __str__(self):
        return self.survey_name or 'Noma\'lum so\'rovnoma'


class QuestionInSurvey(models.Model):

    survey = models.ForeignKey(Survey, on_delete=models.CASCADE, verbose_name='So\'rovnoma ID raqami')
    question = models.ForeignKey(Question, on_delete=models.CASCADE, verbose_name='Savol ID raqami')
    sort_order = models.IntegerField(default=0, verbose_name='Saralash tartibi')
    filling_is_required = models.IntegerField(choices=FILLING_IS_REQUIRED_CHOICES, default=0, verbose_name='To\'ldirish majburiy')
    inserted_time = models.DateTimeField(auto_now_add=True, verbose_name="Qo'shilgan vaqti")
    inserted_user = models.ForeignKey('Users', on_delete=models.SET_NULL, null=True, blank=True, verbose_name='Foydalanuvchi ID raqami')

    class Meta:
        db_table = 'questions_in_surveys'
        verbose_name = 'So\'rovnomadagi savol'
        verbose_name_plural = 'So\'rovnomadagi savollar'
        unique_together = ['survey', 'question']  # Bir so'rovda bitta savol

    def __str__(self):
        return f"{self.survey.survey_name} - {self.question.question_text[:50]}"


class SurveyParticipant(models.Model):
    survey = models.ForeignKey('Survey', on_delete=models.CASCADE, verbose_name="So'rovnoma ID raqami")
    department = models.ForeignKey('Departments', on_delete=models.CASCADE, verbose_name="Bo'lim ID raqami")
    person = models.ForeignKey('Persons', on_delete=models.CASCADE, verbose_name="Xodim ID raqami")
    fullname = models.CharField(max_length=100, blank=True, verbose_name='F.I.SH')
    phone = models.CharField(max_length=100, blank=True, verbose_name='Telefon')
    email = models.EmailField(max_length=100, blank=True, verbose_name='Email')
    remote_address = models.GenericIPAddressField(verbose_name='IP manzili')
    user_agent = models.CharField(max_length=250, verbose_name="Brauzer ma'lumotlari")
    inserted_time = models.DateTimeField(auto_now_add=True, verbose_name="Qo'shilgan vaqti")
    inserted_user = models.ForeignKey('Users', on_delete=models.SET_NULL, null=True, blank=True, verbose_name='Foydalanuvchi ID raqami')

    class Meta:
        db_table = 'survey_participants'
        verbose_name = 'Ishtirokchi'
        verbose_name_plural = 'Ishtirokchilar'
        unique_together = ['survey', 'person']

    def __str__(self):
        # Agar fullname bo‘sh bo‘lsa, foydali fallback beramiz
        if self.fullname:
            return self.fullname
        elif self.remote_address:
            return f"Noma'lum ishtirokchi [{self.remote_address}]"
        elif self.person and self.person.fullname:
            return f"Auto - {self.person.fullname}"
        return "Noma'lum ishtirokchi"

    def save(self, *args, **kwargs):
        # Bo‘sh joylarni to‘ldirib qo‘yish
        if not self.remote_address:
            self.remote_address = "0.0.0.0"
        if not self.user_agent:
            self.user_agent = "unknown"
        super().save(*args, **kwargs)


class ParticipantResponse(models.Model):
    participant = models.ForeignKey(SurveyParticipant, on_delete=models.CASCADE, verbose_name='Ishtirokchi ID raqami')
    question_in_survey = models.ForeignKey(QuestionInSurvey, on_delete=models.CASCADE, verbose_name='So\'rovnomadagi savol ID raqami')
    selected_answer = models.ForeignKey(  # Bitta javob uchun (radio)
        Answer,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name='Tanlangan javob ID raqami',
        related_name='single_responses'  # Yangi: Alohida related_name qo'shildi
    )
    selected_answers = models.ManyToManyField(  # Multiple javoblar uchun (checkbox)
        Answer,
        blank=True,
        verbose_name='Tanlangan javoblar ID raqamlari',
        related_name='multiple_responses'  # Yangi: Alohida related_name qo'shildi
    )
    filled_answer = models.CharField(max_length=250, blank=True, verbose_name='To\'ldirilgan javob')

    class Meta:
        db_table = 'participant_responses'
        verbose_name = 'Ishtirokchi javobi'
        verbose_name_plural = 'Ishtirokchilar javoblari'
        unique_together = ['participant', 'question_in_survey']

    def __str__(self):
        return f"{self.participant.fullname} - {self.question_in_survey.question.question_text[:50]}"