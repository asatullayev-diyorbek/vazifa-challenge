"""
python manage.py create_sample_data

Bu komanda test ma'lumotlarini yaratadi.
"""
from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import date, timedelta
import random

from ranking_app.models import (
    Student, Group, Team, TeamMembership,
    StudyMonth, Lesson, Attendance, Homework, ExtraPoints
)


class Command(BaseCommand):
    help = "Test ma'lumotlarini yaratish"

    def handle(self, *args, **options):
        self.stdout.write("🚀 Test ma'lumotlari yaratilmoqda...")

        # Guruh
        group, _ = Group.objects.get_or_create(
            name="G1 — Python Kursi",
            defaults={'description': 'Django va Python asoslari', 'is_active': True}
        )
        self.stdout.write(f"  ✅ Guruh: {group}")

        # Jamoalar
        teams_data = [
            ("Team Alpha", "#3B82F6"),
            ("Team Beta",  "#8B5CF6"),
            ("Team Gamma", "#10B981"),
            ("Team Delta", "#F59E0B"),
        ]
        teams = []
        for tname, tcolor in teams_data:
            team, _ = Team.objects.get_or_create(name=tname, group=group, defaults={'color': tcolor})
            teams.append(team)
        self.stdout.write(f"  ✅ {len(teams)} ta jamoa yaratildi")

        # O'quvchilar
        students_names = [
            "Alisher Karimov", "Barno Yusupova", "Davron Toshmatov",
            "Gulnora Hasanova", "Hamid Raximov", "Iroda Sobirova",
            "Jasur Mirzayev", "Kamola Nazarova", "Laziz Qodirov",
            "Malika Abdullayeva", "Nodir Botirov", "Oydin Saidova",
            "Parviz Ergashev", "Rano Xolmatova", "Sarvar Jurayev",
            "Umida Qosimova",
        ]
        students = []
        for name in students_names:
            s, _ = Student.objects.get_or_create(
                full_name=name,
                defaults={'phone': f"+998901{random.randint(100000,999999)}", 'active': True}
            )
            students.append(s)
        self.stdout.write(f"  ✅ {len(students)} ta o'quvchi yaratildi")

        # Jamoalarga biriktirish (4 kishi har bir jamoaga)
        for i, student in enumerate(students):
            team = teams[i % len(teams)]
            if not TeamMembership.objects.filter(student=student, is_active=True).exists():
                TeamMembership.objects.create(
                    student=student,
                    team=team,
                    start_date=date.today() - timedelta(days=30),
                    is_active=True
                )
        self.stdout.write("  ✅ Jamoalarga biriktirildi")

        # O'quv oyi
        study_month, _ = StudyMonth.objects.get_or_create(
            name="2026-Aprel",
            group=group,
            defaults={
                'start_date': date(2026, 4, 1),
                'end_date': date(2026, 4, 30),
                'lessons_count': 12,
                'is_active': True,
                'is_closed': False,
            }
        )
        self.stdout.write(f"  ✅ O'quv oyi: {study_month}")

        # Darslar
        lessons = []
        for i in range(1, 13):
            lesson_date = date(2026, 4, 1) + timedelta(days=(i - 1) * 2)
            lesson, _ = Lesson.objects.get_or_create(
                study_month=study_month,
                order=i,
                defaults={'date': lesson_date, 'topic': f"Mavzu {i}"}
            )
            lessons.append(lesson)
        self.stdout.write(f"  ✅ {len(lessons)} ta dars yaratildi")

        # Davomat va vazifalar
        statuses = ['ON_TIME', 'ON_TIME', 'ON_TIME', 'LATE', 'ABSENT']
        att_count = 0
        hw_count = 0

        for student in students:
            for lesson in lessons:
                # Davomat
                if not Attendance.objects.filter(student=student, lesson=lesson).exists():
                    status = random.choice(statuses)
                    late_min = random.randint(5, 30) if status == 'LATE' else 0
                    att = Attendance(student=student, lesson=lesson, status=status, late_minutes=late_min)
                    att.save()
                    att_count += 1

                # Vazifa
                if not Homework.objects.filter(student=student, lesson=lesson).exists():
                    Homework.objects.create(
                        student=student,
                        lesson=lesson,
                        score=random.randint(50, 100),
                    )
                    hw_count += 1

        self.stdout.write(f"  ✅ {att_count} davomat, {hw_count} vazifa yaratildi")

        # Qo'shimcha ballar
        for student in random.sample(students, 5):
            ExtraPoints.objects.get_or_create(
                student=student,
                study_month=study_month,
                type='bonus',
                defaults={'value': random.randint(5, 20), 'reason': 'Faollik uchun'}
            )

        self.stdout.write(self.style.SUCCESS("\n🎉 Test ma'lumotlari muvaffaqiyatli yaratildi!"))
        self.stdout.write(self.style.SUCCESS("👉 http://localhost:8000/ranking/ — natijalarni ko'ring"))
        self.stdout.write(self.style.SUCCESS("👉 http://localhost:8000/admin/ — admin panel"))
