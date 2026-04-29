from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import Lesson, Attendance, Homework, TeamMembership


@receiver(post_save, sender=Lesson)
def create_attendance_and_homework(sender, instance, created, **kwargs):
    if not created:
        return

    # Shu darsning o'quv oyiga tegishli guruhni olamiz
    group = instance.study_month.group

    # Guruhda faol jamoalardagi faol o'quvchilarni olamiz
    active_students = TeamMembership.objects.filter(
        team__group=group,
        is_active=True
    ).select_related('student').values_list('student', flat=True).distinct()

    # Har bir o'quvchiga 0 ball bilan davomat va vazifa yaratamiz
    attendances = []
    homeworks = []

    for student_id in active_students:
        if not Attendance.objects.filter(student_id=student_id, lesson=instance).exists():
            att = Attendance(
                student_id=student_id,
                lesson=instance,
                status='ABSENT',
                score=0,
            )
            attendances.append(att)

        if not Homework.objects.filter(student_id=student_id, lesson=instance).exists():
            homeworks.append(Homework(
                student_id=student_id,
                lesson=instance,
                score=0,
            ))

    Attendance.objects.bulk_create(attendances)
    Homework.objects.bulk_create(homeworks)