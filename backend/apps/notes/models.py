from django.db import models
from apps.users.models import User
from apps.cases.models import ProofCase


class Note(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notes', verbose_name='用户')
    case = models.ForeignKey(ProofCase, on_delete=models.CASCADE, related_name='notes', verbose_name='关联案例')
    content = models.TextField('笔记内容')
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)

    class Meta:
        db_table = 'notes'
        verbose_name = '学习笔记'
        verbose_name_plural = verbose_name
        ordering = ['-updated_at']

    def __str__(self):
        return f'{self.user.username} - {self.case.title}'
