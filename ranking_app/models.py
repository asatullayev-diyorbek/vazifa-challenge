from django.db import models
from django.utils import timezone
from django.core.validators import MinValueValidator, MaxValueValidator
from colorfield.fields import ColorField


# ─── STUDENT ──────────────────────────────────────────────────────────────────
class Student(models.Model):
    full_name = models.CharField("To'liq ismi", max_length=200)
    phone = models.CharField("Telefon", max_length=20, blank=True)
    username = models.CharField("Username", max_length=100, blank=True, null=True, unique=True)
    active = models.BooleanField("Faol", default=True)
    note = models.TextField("Izoh", blank=True)
    created_at = models.DateTimeField("Yaratilgan", auto_now_add=True)

    class Meta:
        verbose_name = "O'quvchi"
        verbose_name_plural = "O'quvchilar"
        ordering = ['full_name']

    def __str__(self):
        return self.full_name

    def get_current_team(self):
        membership = self.team_memberships.filter(is_active=True).first()
        return membership.team if membership else None

    def get_score_for_month(self, study_month):
        """O'quvchining oylik umumiy balini hisoblash"""
        from django.db.models import Avg, Sum

        attendance_avg = Attendance.objects.filter(
            student=self,
            lesson__study_month=study_month
        ).aggregate(avg=Avg('score'))['avg'] or 0

        homework_avg = Homework.objects.filter(
            student=self,
            lesson__study_month=study_month
        ).aggregate(avg=Avg('score'))['avg'] or 0

        extra = ExtraPoints.objects.filter(
            student=self,
            study_month=study_month
        ).aggregate(total=Sum('value'))['total'] or 0

        total = attendance_avg + homework_avg + extra
        return {
            'attendance_avg': round(attendance_avg, 2),
            'homework_avg': round(homework_avg, 2),
            'extra_points': round(extra, 2),
            'total': round(total, 2),
        }


# ─── GROUP ────────────────────────────────────────────────────────────────────
class Group(models.Model):
    name = models.CharField("Nomi", max_length=100)
    description = models.TextField("Tavsif", blank=True)
    is_active = models.BooleanField("Faol", default=True)
    created_at = models.DateTimeField("Yaratilgan", auto_now_add=True)

    class Meta:
        verbose_name = "Guruh"
        verbose_name_plural = "Guruhlar"
        ordering = ['name']

    def __str__(self):
        return self.name


# ─── TEAM ─────────────────────────────────────────────────────────────────────
class Team(models.Model):
    name = models.CharField("Jamoa nomi", max_length=100)
    group = models.ForeignKey(Group, on_delete=models.CASCADE, related_name='teams', verbose_name="Guruh")
    color = ColorField("Rang", default='#3B82F6')
    note = models.TextField("Izoh", blank=True)
    created_at = models.DateTimeField("Yaratilgan", auto_now_add=True)

    class Meta:
        verbose_name = "Jamoa"
        verbose_name_plural = "Jamoalar"
        ordering = ['group', 'name']

    def __str__(self):
        return f"{self.name} ({self.group})"

    def get_active_members(self):
        return Student.objects.filter(
            team_memberships__team=self,
            team_memberships__is_active=True
        )

    def get_score_for_month(self, study_month):
        """Jamoaning oylik o'rtacha balini hisoblash"""
        members = self.get_active_members()
        if not members.exists():
            return {'attendance_avg': 0, 'homework_avg': 0, 'extra_points': 0, 'total': 0, 'member_count': 0}

        totals = {'attendance_avg': 0, 'homework_avg': 0, 'extra_points': 0, 'total': 0}
        count = 0
        for student in members:
            score = student.get_score_for_month(study_month)
            for key in totals:
                totals[key] += score[key]
            count += 1

        return {k: round(v / count, 2) if count else 0 for k, v in totals.items()} | {'member_count': count}


# ─── TEAM MEMBERSHIP ─────────────────────────────────────────────────────────
class TeamMembership(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='team_memberships', verbose_name="O'quvchi")
    team = models.ForeignKey(Team, on_delete=models.CASCADE, related_name='memberships', verbose_name="Jamoa")
    start_date = models.DateField("Boshlanish sanasi", default=timezone.now)
    end_date = models.DateField("Tugash sanasi", null=True, blank=True)
    is_active = models.BooleanField("Faol", default=True)
    note = models.TextField("Izoh", blank=True)

    class Meta:
        verbose_name = "Jamoa a'zoligi"
        verbose_name_plural = "Jamoa a'zoliklari"
        ordering = ['-start_date']

    def __str__(self):
        status = "✅" if self.is_active else "❌"
        return f"{status} {self.student} → {self.team}"

    def save(self, *args, **kwargs):
        if self.is_active:
            # Eski faol a'zoliklarni yopish
            TeamMembership.objects.filter(
                student=self.student,
                is_active=True
            ).exclude(pk=self.pk).update(
                is_active=False,
                end_date=timezone.now().date()
            )
        super().save(*args, **kwargs)


# ─── STUDY MONTH ─────────────────────────────────────────────────────────────
class StudyMonth(models.Model):
    name = models.CharField("Nomi", max_length=50, help_text="Masalan: 2026-Aprel")
    group = models.ForeignKey(Group, on_delete=models.CASCADE, related_name='study_months', verbose_name="Guruh")
    start_date = models.DateField("Boshlanish")
    end_date = models.DateField("Tugash")
    lessons_count = models.PositiveIntegerField("Darslar soni", default=12)
    is_active = models.BooleanField("Faol", default=True)
    is_closed = models.BooleanField("Yopilgan", default=False)
    note = models.TextField("Izoh", blank=True)

    class Meta:
        verbose_name = "O'quv oyi"
        verbose_name_plural = "O'quv oylari"
        ordering = ['-start_date']

    def __str__(self):
        return f"{self.name} — {self.group}"


# ─── LESSON ───────────────────────────────────────────────────────────────────
class Lesson(models.Model):
    study_month = models.ForeignKey(StudyMonth, on_delete=models.CASCADE, related_name='lessons', verbose_name="O'quv oyi")
    date = models.DateField("Sana")
    order = models.PositiveIntegerField("Tartib raqami", validators=[MinValueValidator(1), MaxValueValidator(30)])
    topic = models.CharField("Mavzu", max_length=200, blank=True)
    note = models.TextField("Izoh", blank=True)

    class Meta:
        verbose_name = "Dars"
        verbose_name_plural = "Darslar"
        ordering = ['study_month', 'order']
        unique_together = ['study_month', 'order']

    def __str__(self):
        return f"Dars {self.order} — {self.study_month.name} ({self.date})"


# ─── ATTENDANCE ───────────────────────────────────────────────────────────────
class Attendance(models.Model):
    STATUS_CHOICES = [
        ('ON_TIME', '✅ Vaqtida'),
        ('LATE', '⏰ Kech'),
        ('ABSENT', '❌ Kelmadi'),
    ]

    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='attendances', verbose_name="O'quvchi")
    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE, related_name='attendances', verbose_name="Dars")
    status = models.CharField("Holat", max_length=10, choices=STATUS_CHOICES, default='ON_TIME')
    late_minutes = models.PositiveIntegerField("Kech daqiqalar", default=0)
    score = models.FloatField("Ball", default=0)
    bonus = models.FloatField("Bonus", default=0)
    penalty = models.FloatField("Jarima", default=0)
    comment = models.TextField("Izoh", blank=True)
    created_at = models.DateTimeField("Yaratilgan", auto_now_add=True)

    class Meta:
        verbose_name = "Davomat"
        verbose_name_plural = "Davomat"
        unique_together = ['student', 'lesson']
        ordering = ['-lesson__date']

    def __str__(self):
        return f"{self.student} — {self.lesson} — {self.get_status_display()}"

    def calculate_score(self):
        """Davomat ballini hisoblash"""
        if self.status == 'ON_TIME':
            base = 100
        elif self.status == 'LATE':
            base = max(0, 100 - 20 - self.late_minutes)
        else:  # ABSENT
            base = 0
        return base + self.bonus - self.penalty

    def save(self, *args, **kwargs):
        self.score = self.calculate_score()
        super().save(*args, **kwargs)


# ─── HOMEWORK ─────────────────────────────────────────────────────────────────
class Homework(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='homeworks', verbose_name="O'quvchi")
    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE, related_name='homeworks', verbose_name="Dars")
    score = models.FloatField(
        "Ball",
        default=0,
        validators=[MinValueValidator(0), MaxValueValidator(100)]
    )
    bonus = models.FloatField("Bonus", default=0)
    penalty = models.FloatField("Jarima", default=0)
    comment = models.TextField("Izoh", blank=True)
    file = models.FileField("Fayl", upload_to='homeworks/', null=True, blank=True)
    created_at = models.DateTimeField("Yaratilgan", auto_now_add=True)

    class Meta:
        verbose_name = "Uyga vazifa"
        verbose_name_plural = "Uyga vazifalar"
        unique_together = ['student', 'lesson']
        ordering = ['-lesson__date']

    def __str__(self):
        return f"{self.student} — {self.lesson} — {self.score}"

    @property
    def final_score(self):
        return max(0, min(100, self.score + self.bonus - self.penalty))


# ─── EXTRA POINTS ─────────────────────────────────────────────────────────────
class ExtraPoints(models.Model):
    TYPE_CHOICES = [
        ('bonus', '⭐ Bonus'),
        ('penalty', '⚠️ Jarima'),
    ]

    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='extra_points', verbose_name="O'quvchi")
    study_month = models.ForeignKey(StudyMonth, on_delete=models.CASCADE, related_name='extra_points', verbose_name="O'quv oyi")
    type = models.CharField("Turi", max_length=10, choices=TYPE_CHOICES)
    value = models.FloatField("Qiymat", help_text="Bonus uchun musbat, jarima uchun manfiy son kiriting")
    reason = models.CharField("Sabab", max_length=300)
    created_at = models.DateTimeField("Yaratilgan", auto_now_add=True)

    class Meta:
        verbose_name = "Qo'shimcha ball"
        verbose_name_plural = "Qo'shimcha ballar"
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.student} — {self.get_type_display()} {self.value} ({self.study_month})"
